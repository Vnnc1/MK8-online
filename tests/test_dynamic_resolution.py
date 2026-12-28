"""Dynamic resolution goes by GPU time, in small steps, and does not hunt.

The native part runs the real rule against a model of a PC: GPU time = a fixed part + a part that follows the pixels,
read three frames late, and frames that wait for the slower of the GPU, the CPU and a 60 Hz display."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'toolchain'))
import dynamic_resolution  # noqa: E402
from host import prepare_host_sources  # noqa: E402
from native import DEFAULT_COMPILER, cflags, compiler_env  # noqa: E402

HARNESS = r'''
#include <assert.h>
#include <math.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
double mk8_dynamic_resolution(double now, double gpu, const char *level, double *sx, double *sy);

static double full_w = 1, full_h = 1, now = 1, shown[3];
static bool blind;
typedef struct { double fixed, pixels, cpu; } Load;  // ms: the GPU's fixed part, a 1920x1080 image, the CPU's frame
typedef struct { int changes; double seconds, late, lines, lowest, first; } Run;

// One frame of `load` in `level`; returns its length in ms.
static double frame(const char *level, Load load, Run *r) {
    static double before;
    static int n;
    double sx = full_w, sy = full_h;
    double share = mk8_dynamic_resolution(now, blind ? -1 : shown[n % 3], level, &sx, &sy);
    assert(share == sy / full_h && share <= 1 && sx <= full_w && sy <= full_h && sx >= .2 && sy >= .2);
    assert(sx == full_w || fabs(sx * 10 - round(sx * 10)) < 1e-9);  // tenths: MK8's targets keep whole pixels
    assert(sy == full_h || fabs(sy * 10 - round(sy * 10)) < 1e-9);
    assert(sy >= full_h * .5 - .0501 || sy == .2);
    double gpu = load.fixed + load.pixels * sx * sy;
    shown[n++ % 3] = gpu;
    double ms = fmax(1000 / 60., fmax(gpu, load.cpu)) + (n % 7 == 0) * .3 - .02;
    now += ms / 1000;
    if (r->seconds && sy != before) r->changes++;
    before = sy;
    r->seconds += ms / 1000;
    r->late += ms > 17.4 ? ms / 1000 : 0;
    r->lines = sy * 1080;
    r->lowest = r->lowest ? fmin(r->lowest, r->lines) : r->lines;
    r->first = r->first ? r->first : r->lines;
    return ms;
}
static Run play(const char *level, Load load, double seconds) {
    Run r = {0};
    while (r.seconds < seconds) frame(level, load, &r);
    printf("%4.0f s: %d changes, %4.1f s late, %.0f lines at first, %.0f at the end, %.0f at least\n", r.seconds, r.changes,
           r.late, r.first, r.lines, r.lowest);
    return r;
}

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IONBF, 0);
    const char *what = argc > 1 ? argv[1] : "";
    const Load idle = {1, 1, 0}, menu = {2, 4, 0};
    if (!strcmp(what, "strong")) {
        Run r = play("Gu_City", (Load){1, 4, 0}, 600);
        assert(!r.changes && r.lines == 1080);
        r = play("Gu_City", (Load){1, 4, 22}, 120);  // a slow CPU: a smaller image would not help
        assert(!r.changes && r.lines == 1080);
    } else if (!strcmp(what, "weak")) {
        // 30 ms at 1080 lines: one change, then the size that holds 60 FPS, for good
        Run r = play("Gu_City", (Load){3, 27, 0}, 600);
        assert(r.changes <= 3 && r.late < 1.5 && r.lines >= 648);
    } else if (!strcmp(what, "hopeless")) {
        Run r = play("Gu_City", (Load){20, 40, 0}, 300);
        assert(r.changes <= 2 && r.lines == 540);
    } else if (!strcmp(what, "laps")) {
        // 8 heavy seconds in laps of 40 s, for ten minutes: some size serves both parts
        int changes = 0;
        double late = 0;
        for (int lap = 0; lap < 15; lap++) {
            Run light = play("Gu_City", (Load){3, 15, 0}, 32), heavy = play("Gu_City", (Load){4, 22, 0}, 8);
            changes += light.changes + heavy.changes;
            late += light.late + heavy.late;
            assert(light.lowest >= 648 && heavy.lowest >= 648);
        }
        printf("laps: %d changes, %.1f s late\n", changes, late);
        assert(changes <= 12 && late < 12);
    } else if (!strcmp(what, "places")) {
        Run r = play("", menu, 10), race;
        r = play("Gu_Menu", menu, 10);
        assert(!r.changes && r.lines == 1080);
        play("Gu_City", idle, 6);  // loading
        race = play("Gu_City", (Load){3, 27, 0}, 60);
        assert(race.changes == 1 && race.lines < 1080);
        r = play("Gu_Menu", menu, 20);
        assert(!r.changes && r.first == 1080);  // the menu is sharp at once
        r = play("Dwii_WariosMine", idle, 10);
        assert(!r.changes && r.first == race.lines);  // the next race starts where the last one ended
        r = play("Dwii_WariosMine", (Load){3, 27, 0}, 60);
        assert(!r.changes && r.late == 0);
        r = play("Gu_Cake", (Load){1, 9, 0}, 60);  // a light course after it: back to the full size, a step at a time
        assert(r.lines == 1080 && r.changes >= 2 && r.changes <= 5 && r.late == 0);
    } else if (!strcmp(what, "races")) {
        // Six races just too heavy for the next size: the first ones find out, the later ones hardly ask again
        int changes = 0;
        double late = 0;
        static const char *const courses[] = {"Gu_City", "Gu_Cake", "Gu_DossunIseki"};
        for (int race = 0; race < 6; race++) {
            if (race == 3) play("Gu_Menu", menu, 10);
            Run r = play(courses[race % 3], (Load){3, 23, 0}, 120);
            changes += race ? r.changes : 0;
            late += race ? r.late : 0;
        }
        printf("later races: %d changes, %.1f s late\n", changes, late);
        assert(changes <= 12 && late < 10);
        Run r = play("Gu_BowserCastle", (Load){1, 9, 0}, 60);  // and a light one is at full size soon
        assert(r.lines == 1080 && r.late == 0);
    } else if (!strcmp(what, "moments")) {
        // Half a second a little late, now and then: not worth another size
        play("Gu_City", (Load){3, 23, 0}, 15);
        int changes = 0;
        for (int i = 0; i < 6; i++)
            changes += play("Gu_City", (Load){3, 23, 18.2}, .45).changes + play("Gu_City", (Load){3, 23, 0}, 2.5).changes;
        assert(!changes);
        // Very late: at once
        assert(play("Gu_City", (Load){3, 40, 0}, 1.4).changes == 1);
    } else if (!strcmp(what, "blind")) {
        blind = true;
        Run r = play("Gu_City", (Load){3, 27, 0}, 600);
        assert(r.changes <= 24 && r.late < 25 && r.lowest >= 540);
        r = play("Gu_Cake", (Load){1, 4, 0}, 60);
        assert(r.lines == 1080);
    } else if (!strcmp(what, "windows")) {
        static const double sizes[][2] = {{.6, .6}, {.8, .8}, {1.2, 1.2}, {2, 2}, {1.4, 1}, {.2, .2}, {8.4, 4.6}};
        for (int i = 0; i < 7; i++) {
            full_w = sizes[i][0], full_h = sizes[i][1];
            double image = full_w * full_h;
            Run r = play("Gu_City", (Load){3, 27 / image, 0}, 40);
            assert(i == 5 ? !r.changes : r.lines < full_h * 1080);
            r = play("Gu_City", (Load){1, 3 / image, 0}, 120);
            assert(fabs(r.lines - full_h * 1080) < 1e-6);
        }
    } else return 2;
    return 0;
}
'''


class DynamicResolutionTests(unittest.TestCase):
    def test_the_prepared_runtime_asks_the_rule_with_a_gpu_time(self):
        with tempfile.TemporaryDirectory() as folder:
            runtime = prepare_host_sources(ROOT/'upstream/smm2recomp/recomp', Path(folder)/'host')
            texts = {name: (runtime/'nvn'/name).read_text(encoding='utf-8')
                     for name in ('output_scale.c', 'vulkan/device.c', 'vulkan/exec.c')}
            with self.assertRaises(ValueError):
                dynamic_resolution.prepare(runtime)
        self.assertNotIn('dyn_update', texts['output_scale.c'])
        self.assertIn(dynamic_resolution.RESULT_NEW, texts['output_scale.c'])
        self.assertIn(dynamic_resolution.CALL_NEW, texts['vulkan/device.c'])
        for new in (dynamic_resolution.SLOT_NEW, dynamic_resolution.READ_NEW, dynamic_resolution.WRITE_NEW):
            self.assertIn(new, texts['vulkan/exec.c'])

    @unittest.skipUnless(DEFAULT_COMPILER.is_file(), 'Native compiler required')
    def test_sizes_settle(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            (out/'kernel.h').write_text('#pragma once\n#include <stdio.h>\n#define LOG(...) printf(__VA_ARGS__)\n',
                                        encoding='utf-8')
            (out/'harness.c').write_text(HARNESS, encoding='utf-8')
            exe = out/'dynamic.exe'
            subprocess.run([*map(str, cflags()), '-O1', '-UNDEBUG', '-I'+str(out), str(out/'harness.c'),
                            str(ROOT/'runtime/mk8/graphics/dynamic_resolution.c'), '-o', str(exe), '-lm'],
                           env=compiler_env(), check=True)
            clean = {key: value for key, value in os.environ.items() if not key.startswith('MK8_')}
            for what in ('strong', 'weak', 'hopeless', 'laps', 'places', 'races', 'moments', 'blind', 'windows'):
                with self.subTest(what=what):
                    done = subprocess.run([str(exe), what], env=clean, capture_output=True, text=True, timeout=60)
                    if os.environ.get('MK8_TEST_VERBOSE'):
                        print(f'== {what}\n{done.stdout}')
                    self.assertEqual(done.returncode, 0, done.stdout[-3000:] + done.stderr[-2000:])


if __name__ == '__main__':
    unittest.main()
