// MK8 (toolchain/dynamic_resolution.py): the "Dynamic" internal resolution. nvn/output_scale.c asks once per frame.
//
// The image is drawn at Match display's size times a factor from 1 to 0.5, each axis rounded to a tenth of the Switch's
// 1920x1080, where MK8's render targets keep whole pixels. Every size change makes all of those targets again, so the
// sizes are few and a change has to be worth it. Twice a second:
//   down  when the median frame is late twice in a row, or very late once, and the GPU had enough work to be the
//         reason: straight to the size whose pixels should fit into the frame.
//   up    one size, once the GPU time measured at this size leaves room for the larger one. A GPU that is not pressed
//         lowers its clock and looks busier than it is, so after a longer wait one size is tried anyway. A step up that
//         does not last is undone, and the waits before that size double.
// The menu and the courses keep a factor each: a race starts at the size the last one ended with, not at the menu's,
// and the menu is sharp again at once. The switch happens behind the loading screen. The size that was too much in one
// race is remembered in the next one, with half the wait.
//
// Without a GPU time (gpu < 0) the frame time stands in for it and larger sizes are only tried.
// MK8_TRACE_DYNRES=1: every decision's numbers.
#include "kernel.h"

#include <math.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#define FULL 20           // factor 1, in twentieths
#define LOWEST 10
#define WINDOW 30         // frames per decision
#define LATE 17.4         // ms, median frame: slower than 60 FPS
#define SLOW 19.5         // ms: too slow to wait for a second look
#define BUDGET 16.0       // ms of GPU work that cannot fit a 60 FPS frame, whatever the median says
#define REASON 0.5        // share of a late frame the GPU worked: with less, something else made it late
#define FIT 14.5          // ms the smaller size is chosen for
#define ROOM 13.0         // ms the larger size may be expected to take
#define PLENTY 8.0        // ms: so little that it does not matter whether that size was too much before
#define SCENE 3.0         // ms of GPU work: less is a loading screen, which says nothing about a race
#define REST 1.5          // s between two changes
#define ROOM_WAIT 4.0     // s at one size before there can be room for the next
#define TRY_WAIT 20.0     // s of frames on time before a size is tried without room
#define TRY_WAIT_BLIND 5.0
#define TRY 20.0          // ms the size tried may be expected to take: a higher clock does not make up for more
#define SHORT_LIVED 60.0  // s, about a lap: a step up undone within them came too early
#define PATIENCE_MAX 16

static double full_x, full_y;  // Match display's scale of 1920x1080
static int factor = FULL;
static double frames[WINDOW], gpu_sum;
static int nframes, ngpu;
static double last, changed, calm_since = -1, scene_since = -1, peak;
static int lates;                          // decisions in a row with late frames
static bool measured;                      // with a GPU time
static double raised = -1;                 // when the last step up was made, until it proves right or wrong
static int before, failed, patience = 1;   // the factor before it; the one that was too much, and its waits
static int place;                          // 0 the menu, 1 a course
static struct { int factor, failed, patience; } kept[2];  // of each place, when it was left
static const char *course;

static double tenth(double full, int f) {  // the nearest tenth, a tie to the lower one, never above Match display
    return fmax(0.2, fmin(full, ceil(full * f / FULL * 10 - 0.5 - 1e-6) / 10));
}

static double pixels(int f) { return tenth(full_x, f) * tenth(full_y, f); }

static int neighbour(int f, int step) {  // the next factor with another size, f itself at the end
    double x = tenth(full_x, f), y = tenth(full_y, f);
    for (int n = f + step; n >= LOWEST && n <= FULL; n += step)
        if (tenth(full_x, n) != x || tenth(full_y, n) != y) return n;
    return f;
}

static double median(void) {
    double s[WINDOW];
    for (int i = 0; i < WINDOW; i++) {
        int j = i;
        for (; j > 0 && s[j - 1] > frames[i]; j--) s[j] = s[j - 1];
        s[j] = frames[i];
    }
    return (s[WINDOW / 2 - 1] + s[WINDOW / 2]) / 2;
}

static void restart(void) { nframes = ngpu = 0, gpu_sum = 0; }

static void use(int next, double now) {
    peak *= pixels(next) / pixels(factor);
    factor = next;
    changed = now;
    calm_since = scene_since = -1;
}

static void forget(void) {  // what this size and the larger ones were like
    patience = 1;
    failed = lates = 0;
    peak = 0;
    raised = calm_since = scene_since = -1;
    restart();
}

static void move(double now) {  // to the menu, to a course, from one course to another
    int next = course && *course && strcmp(course, "Gu_Menu"), waits;
    kept[place].factor = factor;
    kept[place].failed = failed;
    kept[place].patience = patience;
    forget();
    waits = kept[next].patience / 2;
    if (measured && waits > 1) failed = kept[next].failed, patience = waits;
    place = next;
    next = kept[place].factor;
    if (!next || next == factor) return;
    LOG("[dynres] %s: %.0fx%.0f again\n", place ? course : "menu", 1920 * tenth(full_x, next), 1080 * tenth(full_y, next));
    use(next, now);
}

static void decide(double now) {
    double frame = median(), mean = 0, gpu = ngpu ? gpu_sum / ngpu : -1;
    for (int i = 0; i < WINDOW; i++) mean += frames[i] / WINDOW;
    restart();
    static int trace = -1;
    if (trace < 0) trace = getenv("MK8_TRACE_DYNRES") != NULL;
    if (trace) LOG("[mk8:dynres] t=%.1f %.1f lines: frame %.1f ms (mean %.1f), gpu %.1f ms, peak %.1f ms, patience %d\n", now,
                   1080 * tenth(full_y, factor), frame, mean, gpu, peak, patience);
    const bool timed = gpu >= 0;
    const double work = timed ? gpu : frame;
    measured = timed;
    // (a display that repeats some frames keeps the median at 16.7 ms: the GPU time tells)
    const bool late = frame > LATE || (gpu > BUDGET && mean > LATE);
    lates = late ? lates + 1 : 0;
    if (now < changed + REST) return;  // (some of these frames had the size before, and new images to make)
    peak = fmax(work, peak * .98);
    if (late) calm_since = -1;
    else if (calm_since < 0) calm_since = now;
    if (gpu < SCENE) scene_since = -1;
    else if (scene_since < 0) scene_since = now;

    int next = factor;
    if (late && work > frame * REASON) {
        if (lates < 2 && frame < SLOW) return;
        next = neighbour(factor, -1);
        for (int n; work * pixels(next) / pixels(factor) > FIT && (n = neighbour(next, -1)) != next;) next = n;
        if (raised >= 0 && now < raised + SHORT_LIVED) {
            if (work * pixels(before) / pixels(factor) < BUDGET) next = before;
            failed = factor;
            patience = patience * 2 > PATIENCE_MAX ? PATIENCE_MAX : patience * 2;
        }
        raised = -1;
    } else if (factor < FULL) {
        if (raised >= 0 && now >= raised + SHORT_LIVED) {
            if (factor >= failed) failed = 0, patience = 1;
            raised = -1;
        }
        const int up = neighbour(factor, 1);
        const double expected = peak * pixels(up) / pixels(factor);
        const int waits = failed && up >= failed && !(timed && expected < PLENTY) ? patience : 1;
        const bool room = scene_since >= 0 && now >= scene_since + ROOM_WAIT * waits &&
                          expected < (late ? frame * REASON * .9 : ROOM);
        const bool probe = calm_since >= 0 && (!timed || expected < TRY) &&
                           now >= calm_since + (timed ? TRY_WAIT : TRY_WAIT_BLIND) * waits;
        if ((room || probe) && up != factor) before = factor, next = up, raised = now;
    }
    if (next == factor) return;
    LOG("[dynres] %.0fx%.0f -> %.0fx%.0f (frame %.1f ms, gpu %.1f ms)\n", 1920 * tenth(full_x, factor),
        1080 * tenth(full_y, factor), 1920 * tenth(full_x, next), 1080 * tenth(full_y, next), frame, gpu);
    use(next, now);
}

// sx, sy: Match display's scale in, this frame's out. Returns the share of Match display's height.
double mk8_dynamic_resolution(double now, double gpu, const char *level, double *sx, double *sy) {
    double dt = last > 0 ? (now - last) * 1000 : 16.7;
    last = now;
    if (*sx != full_x || *sy != full_y) {  // the window changed size
        full_x = *sx;
        full_y = *sy;
        kept[0].patience = kept[1].patience = 0;
        forget();
    }
    if (level != course) {
        course = level;
        move(now);
    } else if (dt <= 250) {  // (longer: loading, a stall, not the GPU's pace)
        frames[nframes++] = dt;
        if (gpu >= 0) gpu_sum += gpu, ngpu++;
        if (nframes == WINDOW) decide(now);
    }
    *sx = tenth(full_x, factor);
    *sy = tenth(full_y, factor);
    return *sy / full_y;
}
