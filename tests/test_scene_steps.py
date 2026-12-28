"""The scene keeps a few sizes while the game's own load controller moves its scale every frame.

The native part runs the real helper against a model of the controller (0.002 per point away from 90% load, a dead
zone of 2 points, 0.75 to 1) and of GPUs whose load follows the pixels drawn, next to what the game would do. A second
model makes frames late: because of the GPU, of the processor or of the display."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'toolchain'))
from host import prepare_host_sources  # noqa: E402
from native import DEFAULT_COMPILER, cflags, compiler_env  # noqa: E402
import scene_steps  # noqa: E402

KERNEL = r'''
#pragma once
#include <stdint.h>
#include <stdio.h>
#define LD32(p) (*(uint32_t *)(uintptr_t)(p))
#define LOG(...) printf(__VA_ARGS__)
'''

PLATFORM = r'''
#pragma once
#include <stdint.h>
uint64_t plat_now_ns(void);
'''

HARNESS = r'''
#define _USE_MATH_DEFINES
#include <assert.h>
#include <math.h>
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
uint32_t mk8_scene_step(uint64_t view, uint32_t bits);
_Atomic uint64_t mk8_gpu_wait_ns;
static uint64_t clock_ns = 1;
uint64_t plat_now_ns(void) { return clock_ns; }

// How the PC's frames go: the processor works, then waits for a share of the GPU's work on the scene and for the
// enlarging after it; the display takes a frame every `period` at most. Without a processor time all are on time.
static double processor, waits = 1, period = 16.67;
static double pass_time(int n, double load) {
    double gpu = waits * (load / 100 * 16.67 + 3), ms = 16.67;
    if (processor) ms = fmax(period, processor + sin(n * .7) + gpu), mk8_gpu_wait_ns += (uint64_t)(gpu * 1e6);
    clock_ns += (uint64_t)(ms * 1e6);
    return ms;
}

static _Alignas(8) uint8_t memory[3][0x580];
#define VIEW(i) ((uint64_t)(uintptr_t)memory[i])
static float applied(int i, float raw) {
    uint32_t bits;
    memcpy(&bits, &raw, 4);
    bits = mk8_scene_step(VIEW(i), bits);
    memcpy(&raw, &bits, 4);
    return raw;
}
static void next_frame(int i, float load) {
    memcpy(memory[i], &load, 4);
    uint32_t *frame = (uint32_t *)(memory[i] + 0x578);
    *frame = *frame >= 0xff ? 0 : *frame + 1;  // (the game's index wraps)
}

static float now[3];
typedef struct { int changes, moves; double mean, own, over, ms; float last; } Result;
typedef double Load(int frame, double pixels);  // % of a frame, for a scene of this share of the full size's pixels
static Result play(int i, float *raw, Load *gpu, int frames) {
    static double own[3][3], shown[3][3];  // (a frame's time comes back three frames later)
    Result r = {0};
    if (!now[i]) now[i] = applied(i, *raw);
    for (int n = 0; n < frames; n++) {
        double load = shown[i][n % 3], theirs = own[i][n % 3];
        shown[i][n % 3] = gpu(n, now[i] * now[i]);
        own[i][n % 3] = gpu(n, *raw * *raw);
        next_frame(i, (float)load);
        r.ms += pass_time(n, shown[i][n % 3]) / frames;
        // the controller by itself: what the game would have drawn
        float old = *raw;
        if (fabs(90 - theirs) >= 2) *raw = fminf(1, fmaxf(.75f, *raw + (float)((90 - theirs) * .002)));
        r.moves += *raw != old;
        float before = now[i];
        now[i] = applied(i, *raw);
        assert(now[i] >= .75f && now[i] <= 1.f && fabsf(now[i] * 20 - roundf(now[i] * 20)) < 1e-4f);
        for (int layer = 0; layer < 3; layer++) assert(applied(i, *raw) == now[i]);  // every layer of the frame agrees
        r.changes += now[i] != before;
        r.mean += now[i] / frames;
        r.own += *raw / frames;
        r.over += (load > 100) / (double)frames;
    }
    r.last = now[i];
    return r;
}
static void say(const char *name, Result r) {
    printf("%s: %d changes for %d of the controller, mean scale %.3f for its %.3f, over budget %.1f%%, %.1f ms per frame\n",
           name, r.changes, r.moves, r.mean, r.own, r.over * 100, r.ms);
}

static double strong(int n, double pixels) { (void)n; return 20 + 40 * pixels; }
static double weak(int n, double pixels) { (void)n; return 60 + 120 * pixels; }
static double middle(int n, double pixels) { (void)n; return 20 + 95 * pixels; }
static double hitches(int n, double pixels) { return n % 60 ? 20 + 55 * pixels : 250; }
static double lap(int n, double pixels) {  // the view changes: 40 seconds from the light part to the heavy one and back
    return 25 + (70 + 30 * sin(n * 2 * M_PI / 2400) + 8 * sin(n * .9)) * pixels;
}

static double under(int n, double pixels) { return 40 + 44 * pixels + 2 * sin(n * .9); }     // the controller is content
static double light(int n, double pixels) { return 20 + 60 * pixels + 2 * sin(n * .9); }
static double empty(int n, double pixels) { (void)n; return 8 + 16 * pixels; }
static double slow(int n, double pixels) { (void)n; return 100 + 160 * pixels; }
static void restart(int i, float raw) {  // the controller was off for a while
    for (int n = 0; n < 40; n++) next_frame(i, 60);
    now[i] = applied(i, raw);
}

int main(int argc, char **argv) {
    if (argc > 1) {  // the switches: argv[1] is the expected answer to 0.8123
        float want = (float)atof(argv[1]);
        assert(applied(0, .8123f) == want);
        next_frame(0, 90);
        assert(applied(0, .8123f) == want);
        return 0;
    }
    float raw = 1;
    Result r = play(0, &raw, strong, 3600);       // full size, always
    assert(r.changes == 0 && r.last == 1.f);
    r = play(0, &raw, hitches, 3600);             // a slow frame every second is not a reason to draw less
    assert(r.changes == 0 && r.last == 1.f);

    raw = 1;
    r = play(1, &raw, weak, 3600);                // down to the game's minimum at once, and it stays there
    assert(r.changes <= 2 && r.last == .75f && r.mean < .76);
    r = play(1, &raw, strong, 60 * 3);            // the heavy part is over: full size again
    assert(r.changes <= 2 && r.last == 1.f);

    raw = 1;                                      // 90% falls between two sizes: one of them, for good
    r = play(2, &raw, middle, 60 * 120);
    say("between two sizes", r);
    assert(r.changes <= 3 && r.over < .01 && r.mean > r.own - .06);
    r = play(2, &raw, middle, 60 * 120);
    assert(r.changes == 0);

    r = play(2, &raw, lap, 60 * 240);             // six laps
    say("laps", r);
    assert(r.moves > 5000 && r.changes < 100 && r.mean > r.own - .06 && r.over < .1);

    // Late although the load is under 90%, because the game waits for the GPU
    processor = 8, raw = 1;
    restart(2, raw);
    r = play(2, &raw, under, 60 * 60);
    say("late, waiting for the GPU", r);
    assert(r.last == .75f && r.changes <= 3 && r.own > .99);
    r = play(2, &raw, empty, 60 * 20);             // the heavy part is over: full size again, frames on time
    say("then a light part", r);
    assert(r.last == 1.f && r.ms < 16.9);
    processor = 30, raw = 1;                      // very late for a moment: full size again within half a minute
    restart(2, raw);
    play(2, &raw, slow, 30);
    processor = 8;
    r = play(2, &raw, empty, 60 * 30);
    say("after a slow moment", r);
    assert(r.last == 1.f && r.changes <= 3);
    processor = 2.5, raw = 1;                     // a little late at full size: near the size that is on time
    restart(2, raw);
    r = play(2, &raw, light, 60 * 60 * 4);
    say("a little late", r);
    assert(r.changes < 30 && r.mean > .82 && r.mean < .95 && r.ms < 17.1);
    // Late for another reason: nothing to gain, nothing changes
    processor = 22, waits = .05, raw = 1;
    restart(2, raw);
    r = play(2, &raw, under, 60 * 60);
    say("a slow processor", r);
    assert(r.changes == 0 && r.last == 1.f);
    processor = 3, waits = .05, period = 20;
    r = play(2, &raw, under, 60 * 60);
    say("a 50 Hz display", r);
    assert(r.changes == 0 && r.last == 1.f);
    processor = 6, waits = 1, period = 33.33;      // 30 fps by design, three and four players
    r = play(2, &raw, under, 60 * 60);
    say("30 fps", r);
    assert(r.changes == 0 && r.last == 1.f);
    processor = 3, waits = 1, period = 16.67;      // it waits, and the frames are on time
    r = play(2, &raw, strong, 60 * 60);
    assert(r.changes == 0 && r.last == 1.f);
    for (int n = 0; n < 20; n++) {                // one frame of 80 ms every second is not a reason to draw less
        r = play(2, &raw, strong, 59);
        assert(r.changes == 0 && r.last == 1.f);
        processor = 70;
        play(2, &raw, strong, 1);
        processor = 3;
    }
    processor = 0;

    // The controller was off (a menu, another scene): its value is where the scene starts again.
    applied(1, 1.f);
    for (int n = 0; n < 40; n++) next_frame(1, 60);
    assert(applied(1, .8f) == .8f);
    assert(applied(0, 0.f) == 0.f && applied(0, 1.5f) == 1.5f);  // not a scale of the controller: left alone
    return 0;
}
'''


class SceneStepTests(unittest.TestCase):
    def test_patch_passes_the_loaded_scale_through_the_helper(self):
        text = ('void f_other(Cpu *c) {\n' + scene_steps.LOAD + '}\n' + scene_steps.ENTRY + '    before;\n'
                + scene_steps.LOAD + scene_steps.USE + '    after;\n}\n')
        patched = scene_steps.patch(text)
        self.assertEqual(patched.count(scene_steps.HOOK), 1)
        self.assertIn(scene_steps.LOAD + scene_steps.HOOK + scene_steps.USE, patched)
        self.assertLess(patched.index(scene_steps.DECLARATION), patched.index(scene_steps.ENTRY))
        self.assertEqual(patched.replace(scene_steps.HOOK, '').replace(scene_steps.DECLARATION, ''), text)
        for broken in (patched, text.replace(scene_steps.USE, ''), text.replace('f_70006f7f2c', 'f_other2'),
                       text.replace('    before;\n', scene_steps.LOAD + scene_steps.USE)):
            with self.assertRaises(ValueError):
                scene_steps.patch(broken)

    def test_the_renderer_adds_up_its_waits(self):
        with tempfile.TemporaryDirectory() as folder:
            runtime = prepare_host_sources(ROOT/'upstream/smm2recomp/recomp', Path(folder)/'host')
            executor = (runtime/'nvn/vulkan/exec.c').read_text(encoding='utf-8')
            self.assertEqual(executor.count(scene_steps.WAIT_NEW), 1)
            self.assertEqual(executor.count(scene_steps.WAITED_NEW), 1)
            with self.assertRaises(ValueError):
                (runtime/'nvn/vulkan/exec.c').write_text('int x;\n', encoding='utf-8')
                scene_steps.prepare(runtime)

    def test_only_the_verified_unit_is_touched(self):
        with tempfile.TemporaryDirectory() as folder:
            main = Path(folder)/'main'
            main.mkdir()
            for name in ('main_159.c', scene_steps.UNIT):
                (main/name).write_text('int x;\n', encoding='utf-8')
            self.assertEqual(scene_steps.patch_unit(main/'main_159.c', Path(folder)/'out'), main/'main_159.c')
            with self.assertRaises(ValueError):
                scene_steps.patch_unit(main/scene_steps.UNIT, Path(folder)/'out')

    @unittest.skipUnless(DEFAULT_COMPILER.is_file(), 'Native compiler required')
    def test_sizes_settle_and_layers_of_a_frame_agree(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            (out/'kernel.h').write_text(KERNEL, encoding='utf-8')
            (out/'platform.h').write_text(PLATFORM, encoding='utf-8')
            (out/'harness.c').write_text(HARNESS, encoding='utf-8')
            exe = out/'steps.exe'
            subprocess.run([*map(str, cflags()), '-O1', '-UNDEBUG', '-I'+str(out), str(out/'harness.c'),
                            str(ROOT/'runtime/mk8/graphics/scene_steps.c'), '-o', str(exe), '-lm'],
                           env=compiler_env(), check=True)
            clean = {key: value for key, value in os.environ.items() if not key.startswith('MK8_')}
            for options, args in (({}, []), ({'MK8_TRACE_SCENE': '1'}, []), ({}, ['0.85']),
                                  ({'MK8_SCENE_STEPS': '0'}, ['0.8123']), ({'MK8_SCENE_SCALE': '0.75'}, ['0.75'])):
                with self.subTest(options=options, args=args):
                    done = subprocess.run([str(exe), *args], env={**clean, **options}, capture_output=True, text=True,
                                          timeout=60)
                    self.assertEqual(done.returncode, 0, done.stdout[-2000:] + done.stderr[-2000:])
                    if os.environ.get('MK8_TEST_VERBOSE'):
                        print(done.stdout.strip())
                    if 'MK8_TRACE_SCENE' in options:
                        self.assertIn('[mk8:scene] load ', done.stdout)


if __name__ == '__main__':
    unittest.main()
