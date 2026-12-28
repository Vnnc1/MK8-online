"""FSR 1 in one pass: it is wired into the present draw, compiles, and enlarges as it says.

The shader itself runs on the CPU here: GLSL's vector types and functions are a few lines of Clang vectors."""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'toolchain'))
import fsr1_lite  # noqa: E402
from host import prepare_host_sources  # noqa: E402
from native import (DEFAULT_COMPILER, TOOLS, cflags, compiler_env, dep_include, has_native_package,  # noqa: E402
                    shaderc_link)

GLSL = r'''
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
typedef float vec2 __attribute__((ext_vector_type(2)));
typedef float vec3 __attribute__((ext_vector_type(3)));
typedef float vec4 __attribute__((ext_vector_type(4)));
#define F static inline __attribute__((overloadable))
F vec2 make2(float a, float b) { return (vec2){a, b}; }
F vec4 make4(vec3 v, float w) { return (vec4){v.x, v.y, v.z, w}; }
F float max(float a, float b) { return a > b ? a : b; }
F float min(float a, float b) { return a < b ? a : b; }
F vec3 max(vec3 a, vec3 b) { return (vec3){max(a.x, b.x), max(a.y, b.y), max(a.z, b.z)}; }
F vec3 min(vec3 a, vec3 b) { return (vec3){min(a.x, b.x), min(a.y, b.y), min(a.z, b.z)}; }
F vec3 max(vec3 a, float b) { return max(a, (vec3){b, b, b}); }
F vec3 min(vec3 a, float b) { return min(a, (vec3){b, b, b}); }
F float clamp(float v, float a, float b) { return min(max(v, a), b); }
F vec3 clamp(vec3 v, vec3 a, vec3 b) { return min(max(v, a), b); }
F vec3 mix(vec3 a, vec3 b, float k) { return a * (1 - k) + b * k; }
F float dot(vec2 a, vec2 b) { return a.x * b.x + a.y * b.y; }
F vec2 absolute(vec2 a) { return (vec2){fabsf(a.x), fabsf(a.y)}; }
F float inversesqrt(float v) { return 1 / sqrtf(v); }
enum { W = 48, H = 32, SCALE = 4 };
static float image[H][W][3];
static vec2 uv;
static struct { vec4 texel; } pc = {{1.f / W, 1.f / H, 0, 0}};
static int reads;
static vec3 texel(int x, int y) {
    x = x < 0 ? 0 : x >= W ? W - 1 : x, y = y < 0 ? 0 : y >= H ? H - 1 : y;
    return (vec3){image[y][x][0], image[y][x][1], image[y][x][2]};
}
static vec3 sample(vec2 p) {  // bilinear, clamped to the edge
    float x = p.x * W - .5f, y = p.y * H - .5f;
    int ix = (int)floorf(x), iy = (int)floorf(y);
    reads++;
    return mix(mix(texel(ix, iy), texel(ix + 1, iy), x - ix), mix(texel(ix, iy + 1), texel(ix + 1, iy + 1), x - ix), y - iy);
}
#define textureLod(t, p, lod) make4(sample(p), 1)
#define rgb xyz
#define abs absolute
#define vec2(...) make2(__VA_ARGS__)
/*SHADER*/
#undef vec2
typedef float Image(float x, float y);  // in source pixels
static void draw(Image *f) {
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) for (int c = 0; c < 3; c++) image[y][x][c] = f(x + .5f, y + .5f);
}
static float value(int x, int y, int lite) {  // of the enlarged image
    uv = make2((x + .5f) / (W * SCALE), (y + .5f) / (H * SCALE));
    if (!lite) return sample(uv).x;
    reads = 0;
    vec3 o = enlarge();
    assert(o.x == o.y && o.y == o.z);
    return o.x;
}
typedef struct { float low, high, slope; int reads; } Range;
static Range range(Image *f, int lite) {
    Range r = {9, -9, 0, 0};
    draw(f);
    for (int y = 0; y < H * SCALE; y++) for (int x = 0; x < W * SCALE; x++) {
        float v = value(x, y, lite);
        r.low = min(r.low, v), r.high = max(r.high, v), r.reads = reads > r.reads ? reads : r.reads;
        if (x) r.slope = max(r.slope, fabsf(v - value(x - 1, y, lite)));
    }
    printf("%s: %.4f to %.4f, steepest %.3f, %d reads\n", lite ? "one pass" : "bilinear", r.low, r.high, r.slope, r.reads);
    return r;
}
// An edge x = a * y + b between .2 and .8 (turned: y = a * x + b): how far its position in each row (column) is from
// that line, in source pixels.
static float a, b;
static int turned;
static float edge(float x, float y) { return (turned ? y < a * x + b : x < a * y + b) ? .2f : .8f; }
static float stairs(int lite) {
    double sum = 0;
    int n = 0, across = turned ? H : W, along = turned ? W : H;
    draw(edge);
    for (int j = 0; j < along * SCALE; j++) {
        float line = a * (j + .5f) / SCALE + b, bright = 0;
        if (line < 6 || line > across - 6) continue;
        for (int i = 0; i < across * SCALE; i++) bright += ((turned ? value(j, i, lite) : value(i, j, lite)) - .2f) / .6f / SCALE;
        float off = (across - bright - line) / sqrtf(1 + a * a);
        sum += off * off, n++;
    }
    printf("%s, slope %.2f%s: %.3f pixels off the line\n", lite ? "one pass" : "bilinear", a, turned ? " turned" : "", sqrt(sum / n));
    return sqrt(sum / n);
}
static float level;
static float flat(float x, float y) { return level; }
static float strong(float x, float y) { return x < 24 ? .2f : .8f; }
static float faint(float x, float y) { return x < 24 ? .4f : .6f; }
static float ramp(float x, float y) { return .1f + .8f * x / W; }
static float black_white(float x, float y) { return x + y < 40 ? 0 : 1; }
int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    for (int i = 0; i <= 10; i++) {  // an even area stays as it is, black and white included
        level = i / 10.f;
        Range r = range(flat, 1);
        assert(fabsf(r.low - level) < 2e-5f && fabsf(r.high - level) < 2e-5f && r.reads == 5);
    }
    Range sharp = range(strong, 1), soft = range(strong, 0);  // sharper than bilinear, with a halo of 4% at most
    assert(sharp.slope > soft.slope && sharp.low >= .16f - 1e-5f && sharp.high <= .84f + 1e-5f && sharp.reads <= 7);
    sharp = range(faint, 1), soft = range(faint, 0);
    assert(sharp.slope > soft.slope * 1.3f && sharp.low >= .36f - 1e-5f && sharp.high <= .64f + 1e-5f);
    static const float slopes[] = {.15f, .3f, .4f, -.6f, .8f};
    for (int i = 0; i < 10; i++) {  // the stair steps of an edge are smaller than bilinear's (at 45 degrees neither has any)
        turned = i >= 5;
        a = slopes[i % 5], b = turned ? 16 - a * 24 : 24 - a * 16;
        assert(stairs(1) < stairs(0) * .9f);
    }
    Range even = range(ramp, 1);
    assert(even.slope < .8f / W / SCALE * 1.5f);
    Range full = range(black_white, 1);
    assert(full.low >= 0 && full.high <= 1);
    return 0;
}
'''

COMPILE = r'''
#include <assert.h>
#include <shaderc/shaderc.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
enum { STAGE_VERTEX, STAGE_FRAGMENT, STAGE_COMPUTE };
static const char *framegen_glsl(const char *name) { return NULL; }
const char smaa_hlsl_src[] = "";
/*SOURCE*/
int main(int argc, char **argv) {
    for (int i = 1; i < argc; i++) {
        int stage = -1;
        const char *src = builtin_src(argv[i], &stage);
        assert(src && stage == STAGE_FRAGMENT);
        shaderc_compiler_t compiler = shaderc_compiler_initialize();
        shaderc_compilation_result_t r = shaderc_compile_into_spv(compiler, src, strlen(src), shaderc_fragment_shader, argv[i], "main", NULL);
        if (shaderc_result_get_compilation_status(r) != shaderc_compilation_status_success) {
            fprintf(stderr, "%s\n", shaderc_result_get_error_message(r));
            return 1;
        }
        const unsigned *p = (const unsigned *)shaderc_result_get_bytes(r);
        size_t end = shaderc_result_get_length(r) / 4;
        printf("%s:", argv[i]);
        for (size_t k = 5; k < end; k += p[k] >> 16)
            if ((p[k] & 0xffff) == 72 && p[k + 3] == 35) printf(" %u", p[k + 4]);  // OpMemberDecorate Offset
        printf("\n");
        shaderc_result_release(r);
        shaderc_compiler_release(compiler);
    }
    return 0;
}
'''


def build(folder, name, code, *extra):
    source, exe = folder/f'{name}.c', folder/f'{name}.exe'
    source.write_text(code, encoding='utf-8')
    done = subprocess.run([*map(str, cflags()), '-O1', '-w', '-UNDEBUG', str(source), *map(str, extra), '-o', str(exe), '-lm'],
                          env=compiler_env(), capture_output=True, text=True)
    if done.returncode:
        raise AssertionError(done.stderr[-4000:])
    return exe


class Fsr1LiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as folder:
            runtime = prepare_host_sources(ROOT/'upstream/smm2recomp/recomp', Path(folder)/'host')
            cls.shaders = (runtime/'nvn/vulkan/shaders.c').read_text(encoding='utf-8')
            cls.executor = (runtime/'nvn/vulkan/exec.c').read_text(encoding='utf-8')
            try:
                fsr1_lite.prepare(runtime)
            except ValueError:
                cls.repeated = False
            else:
                cls.repeated = True

    def test_the_present_draw_can_enlarge(self):
        self.assertFalse(self.repeated)
        for _, new in fsr1_lite.EDITS:
            self.assertIn(new, self.executor)
        # the image goes to the window as it is only without SMAA and without FSR 3/4 or DLSS
        start = self.executor.index(fsr1_lite.NATIVE_NEW)
        self.assertLess(start, self.executor.index(fsr1_lite.TEMPORAL_NEW, start))
        self.assertLess(start, self.executor.index(fsr1_lite.PASSES_NEW, start))

    @unittest.skipUnless(DEFAULT_COMPILER.is_file(), 'Native compiler required')
    def test_edges_are_smooth_and_sharp_without_halos(self):
        shader = re.sub(r'(?<![\w.])(\d+\.\d+(?:e-?\d+)?|\d+e-?\d+)', r'\1f', fsr1_lite.FILTER)
        with tempfile.TemporaryDirectory() as folder:
            exe = build(Path(folder), 'filter', GLSL.replace('/*SHADER*/', shader))
            done = subprocess.run([str(exe)], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    @unittest.skipUnless(DEFAULT_COMPILER.is_file() and has_native_package('shaderc', 'include/shaderc/shaderc.h'),
                         'Native shader tools required')
    def test_both_shaders_compile_with_the_push_constants_of_the_draw(self):
        start = self.shaders.index('static const char *builtin_src(')
        source = self.shaders[start:self.shaders.index('\n}\n', start) + 3]
        names = ['present.frag', 'mk8_fsr1_lite.frag', 'mk8_fsr1_lite_filter.frag']
        with tempfile.TemporaryDirectory() as folder:
            exe = build(Path(folder), 'compile', COMPILE.replace('/*SOURCE*/', source), '-I'+str(dep_include()),
                        *shaderc_link())
            env = compiler_env()
            env['PATH'] = os.pathsep.join([str(TOOLS/'deps/packages/ucrt64/bin'), os.environ.get('PATH', '')])
            done = subprocess.run([str(exe), *names], env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.split('\n')[1:3], [f'{name}: 32 48 64 80' for name in names[1:]])


if __name__ == '__main__':
    unittest.main()
