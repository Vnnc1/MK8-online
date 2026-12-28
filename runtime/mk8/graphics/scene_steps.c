// MK8 (toolchain/scene_steps.py): the 3D scene changes size in steps, not a little every frame.
// MK8 4.0.1 has its own dynamic resolution. Its load controller (f_700071583c) compares the frame's GPU time with 90%
// of 16.7 ms and, every frame, moves a scale by 0.002 per point of difference, between 0.75 and 1; f_70006f7f2c
// multiplies the scene's size by it. On the console another size is another view of the same memory. Here every size
// needs new images for every target of the scene, so a GPU near the target made them again all the time: player
// reports show 1,600 to 7,800 targets replaced per minute, against 20 to 40 where the scale rests at either end.
//
// The controller still decides whether the scene is scaled at all, and its measurement, target and pace are the ones
// used here. The scale moves in twentieths (whole pixels at 1080p), 0.75 to 1:
//   down  once the same 0.002 per point add up to one step, straight to the size that would have met the target. As in
//         the controller 2 points over the target do not count, and one slow frame is not a step.
//   up    once a larger size would have met the target for a second, straight to that size. A step up that does not
//         last makes the next one wait longer.
//
// The load leaves out what a PC does around it: the picture is enlarged to the window afterwards, and the processor and
// the GPU partly take turns. Frames came late at 84% on an Intel UHD, which slows the whole game down, and the
// controller saw no reason to act. So there is a second one, within the same range:
//   late  frames longer than 16.7 ms add up to 10 ms, the GPU works on the scene for most of them and the game waits for
//         it. The load they had, less the time missing, is the target from there on. It grows back to 90% while frames are
//         on time. Frames that are late because of the processor or the display change nothing, and neither do a single
//         slow frame and the 30 fps of three and four players.
//
// MK8_SCENE_STEPS=0: the controller's value as it is. MK8_SCENE_SCALE=<f>: always this scale (measurements).
// MK8_TRACE_SCENE=1: the GPU load, the frame time, the controller's value and the scale in use, every 120 frames.
#include "kernel.h"
#include "platform.h"

#include <math.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdlib.h>
#include <string.h>

#define STEPS 20          // per 1.0
#define LOWEST 15         // the controller's own minimum, 0.75
#define TARGET 90.0f      // % of 16.7 ms, the controller's
#define GAIN 0.002f       // scale per point and frame, the controller's
#define DEAD 2.0f
#define SETTLE 5          // frames until a measurement of the new size is back
#define WAIT_MIN 60       // frames with room for a larger size before going up
#define WAIT_MAX 960
#define SHORT_LIVED 300   // a step up undone within these frames came too early
#define SETTLED 1800      // after these frames it was right: the next one waits WAIT_MIN again
#define FRAME 16.67f      // ms
#define LATE 0.3f         // ms over it: still on time, and what every frame on time takes off the sum
#define BEHIND 10.0f      // ms late in all: time to act
#define WAITED 1.5f       // ms per frame waiting for the GPU: less is not worth a smaller scene
#define REASON 0.5f       // share of a late frame the GPU worked on the scene: with less, something else made it late
#define STALL 100.0f      // ms: loading, not the GPU's pace
#define RELAX 0.01f       // points per frame the target grows back; slower after steps up that did not last

// The controller's record of one frame phase (split screen can alternate two)
#define VIEW_LOAD 0x0     // float: GPU time of the last measured frame, % of 16.7 ms
#define VIEW_FRAME 0x578  // int, 0 to 255: history index, moves once per frame

typedef struct {
    uint64_t view;
    uint32_t frame;
    int level, settle, held, wait, since_up;
    float push;             // the controller's moves down, added up
    float recent, average;  // the load over about 4 and 32 frames
    float limit;            // the load to stay under: TARGET, or less since frames came late
    float behind;           // ms the frames since the last one on time are late, each of them for 80% of BEHIND at most
    float late, waited;     // of the same frames: ms late in full, ms waiting for the GPU
    int counted;            // how many they are
    uint64_t at, waits;     // when the last frame was, and all waiting until then, ns
    // trace
    int frames, changes, moves;
    float load, ms, wait_ms, low, high, last;
} SceneStep;

static SceneStep views[4];
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
extern _Atomic uint64_t mk8_gpu_wait_ns __attribute__((weak));  // nvn/vulkan/exec.c vk_wait_seq, never reset

static void trace(SceneStep *s, float scale, float load, float ms, float waited) {
    static int on = -1;
    if (on < 0) on = getenv("MK8_TRACE_SCENE") != NULL;
    if (!on) return;
    if (!s->frames) s->low = s->high = scale, s->load = s->ms = s->wait_ms = 0;
    s->load += load;
    s->ms += ms;
    s->wait_ms += waited;
    s->low = fminf(s->low, scale);
    s->high = fmaxf(s->high, scale);
    s->moves += scale != s->last;
    s->last = scale;
    if (++s->frames < 120) return;
    LOG("[mk8:scene] load %.0f%% of %.0f%%, frame %.1f ms (%.1f waiting for the GPU), controller %.3f-%.3f (%d moves), "
        "scene %.2f (%d changes), next step up after %d frames\n", s->load / s->frames, s->limit, s->ms / s->frames,
        s->wait_ms / s->frames, s->low, s->high, s->moves, s->level / (float)STEPS, s->changes, s->wait);
    s->frames = s->changes = s->moves = 0;
}

static void on_time(SceneStep *s) {
    s->behind = s->late = s->waited = 0;
    s->counted = 0;
}

static void change(SceneStep *s, int level) {
    // (until the new size is measured, the averages say what its pixels should cost)
    float pixels = (float)(level * level) / (float)(s->level * s->level);
    s->recent *= pixels;
    s->average *= pixels;
    on_time(s);
    s->level = level;
    s->settle = SETTLE;
    s->push = 0;
    s->held = 0;
    s->changes++;
}

// The largest size whose pixels would meet the target, from the load of the present one. A part of every frame does not
// follow the pixels: going up this errs on the safe side.
static int fitting(const SceneStep *s, float load) {
    int level = (int)(s->level * sqrtf(s->limit / fmaxf(load, 1)) + 1e-3f);
    return level < LOWEST ? LOWEST : level > STEPS ? STEPS : level;
}

static void step(SceneStep *s, float load, float ms, float waited) {
    if (s->since_up < SETTLED && ++s->since_up == SETTLED) s->wait = WAIT_MIN;
    if (s->settle > 0) {
        s->settle--;
        return;
    }
    load = fminf(load, 3 * TARGET);  // (a stall, a loading frame)
    s->recent += (load - s->recent) / 4;
    s->average += (load - s->average) / 32;
    float over = load - TARGET;
    if (fabsf(over) >= DEAD) s->push = fmaxf(0, s->push + fmaxf(-.02f, fminf(.02f, over * GAIN)));
    if (ms < STALL) {
        s->behind += fminf(ms - FRAME - LATE, .8f * BEHIND);
        s->late += ms - FRAME;
        s->waited += waited;
        s->counted++;
    }
    if (s->behind <= 0) {
        on_time(s);
        s->limit = fminf(TARGET, s->limit + RELAX * WAIT_MIN / s->wait);
    } else if (s->behind > BEHIND) {
        float missing = s->late / s->counted, waiting = s->waited / s->counted;
        if (s->level > LOWEST && waiting > WAITED && s->recent * FRAME / 100 > (FRAME + missing) * REASON) {
            // (no lower than what the smallest scene needs: it would only take longer to grow back)
            float smallest = s->recent * (LOWEST * LOWEST) / (float)(s->level * s->level);
            s->limit = fminf(s->limit, fmaxf(smallest, s->recent - fminf(missing, waiting) / FRAME * 100));
            s->push = 1;
        }
        on_time(s);
    }
    if (s->push >= 1.f / STEPS && s->level > LOWEST) {
        int level = fitting(s, s->recent);
        if (s->since_up < SHORT_LIVED) s->wait = s->wait * 2 > WAIT_MAX ? WAIT_MAX : s->wait * 2;
        s->since_up = SETTLED;
        change(s, level < s->level ? level : s->level - 1);
        return;
    }
    int level = fitting(s, s->average);
    if (level <= s->level) {
        s->held = 0;
    } else if (++s->held >= s->wait) {
        change(s, level);
        s->since_up = 0;
    }
}

// The scale to draw with, given the controller's (both as float bits); f_70006f7f2c asks only while the controller is
// on. Several layers ask in one frame and must get the same answer: the decision moves only with the controller's
// own frame index.
uint32_t mk8_scene_step(uint64_t view, uint32_t bits) {
    static int mode = -1;
    static uint32_t fixed;
    if (mode < 0) {
        const char *steps = getenv("MK8_SCENE_STEPS"), *scale = getenv("MK8_SCENE_SCALE");
        float value = scale ? (float)atof(scale) : 0;
        if (value > 0 && value <= 1) memcpy(&fixed, &value, 4);
        mode = fixed ? 2 : !(steps && !strcmp(steps, "0"));
    }
    float scale, load;
    memcpy(&scale, &bits, 4);
    if (!(scale > 0 && scale <= 1)) return bits;
    pthread_mutex_lock(&lock);
    SceneStep *s = views;
    while (s < views + 3 && s->view && s->view != view) s++;
    uint32_t frame = LD32(view + VIEW_FRAME), measured = LD32(view + VIEW_LOAD);
    memcpy(&load, &measured, 4);
    if (!(load >= 0 && load < 1e6f)) load = 0;
    uint64_t now = plat_now_ns(), waits = &mk8_gpu_wait_ns ? atomic_load_explicit(&mk8_gpu_wait_ns, memory_order_relaxed) : 0;
    if (s->view != view || ((frame - s->frame) & 0xff) > 8) {  // new, or the controller was off: start from its value
        int level = (int)ceilf(scale * STEPS - 1e-3f);
        *s = (SceneStep){.view = view, .frame = frame, .level = level < LOWEST ? LOWEST : level, .settle = SETTLE,
                         .wait = WAIT_MIN, .since_up = SETTLED, .recent = TARGET, .average = TARGET, .limit = TARGET,
                         .at = now, .waits = waits};
    } else if (s->frame != frame) {
        s->frame = frame;
        float ms = (float)(now - s->at) / 1e6f, waited = (float)(waits - s->waits) / 1e6f;
        s->at = now;
        s->waits = waits;
        step(s, load, ms, waited);
        trace(s, scale, load, ms, waited);
    }
    float result = s->level / (float)STEPS;
    pthread_mutex_unlock(&lock);
    if (mode == 0) return bits;
    if (mode == 2) return fixed;
    memcpy(&bits, &result, 4);
    return bits;
}
