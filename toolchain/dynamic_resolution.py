"""Dynamic resolution by GPU time, in small steps (runtime only; runtime/mk8/graphics/dynamic_resolution.c).

The upstream rule lowers a factor of Match display's size by 5 or 10% while frames run long and, without a GPU time on
Vulkan, tries a larger one every few seconds. Rounded to a multiple of 0.2 the sizes were far apart: 864, 648 and 432
lines on a 1600x900 screen, 648, 432 and 216 at 1280x720. On a Radeon 820M (#464) the image went back and forth
between them 24 times in four minutes, losing frames at every try, and slow PCs fell to 384x216 (#302, #340).

dynamic_resolution.c replaces the rule and moves in tenths. The GPU time comes from the two timestamps per submission
that LARECOMP_VK_PROF already writes, kept on while Dynamic is chosen; the game's own frame timer uses the same kind
of query. Submissions overlap on the GPU, so only the time since the previous one ended counts. MK8_DYNRES_GPU=0 goes
without it (for a driver whose timer is wrong). LARECOMP_SCALE and the other resolutions do not get here.
"""

START = '// Dynamic resolution: a factor on the Match display scale, 0.5 .. 1 in 0.05 steps.\n'
END = 'double output_scale_dynamic_factor(void) { return g_dyn; }\n'
STATE = '''// MK8 (toolchain/dynamic_resolution.py): the rule is in runtime/mk8/graphics/dynamic_resolution.c
__attribute__((weak)) double mk8_dynamic_resolution(double now, double gpu_ms, const char *level, double *sx, double *sy);
__attribute__((weak)) const char *game_level_name(void);
static double g_dyn = 1.0;  // share of Match display's height, for the menu
''' + END
FACTOR = '        if (mode == RES_DYNAMIC) { dyn_update(now, gpu_ms); h *= g_dyn; }\n        else if (mode == RES_Q75)'
FACTOR_NEW = '        if (mode == RES_Q75)'
RESULT = '    o->sx = sx; o->sy = sy; o->shape = shape;\n'
RESULT_NEW = '''    if (forced <= 0 && mode == RES_DYNAMIC && mk8_dynamic_resolution)  // MK8 (toolchain/dynamic_resolution.py)
        g_dyn = mk8_dynamic_resolution(now, gpu_ms, game_level_name ? game_level_name() : "", &sx, &sy);
''' + RESULT

CALL = '''        // no GPU timer here (-1): dynamic resolution goes by the frame time
        OutScale os;
        output_scale(dw, dh, widescreen_allowed(), SDL_GetTicksNS() / 1e9, -1, &os);
'''
CALL_NEW = '''        // GPU time for dynamic resolution, -1 without one (MK8: toolchain/dynamic_resolution.py)
        extern double mk8_gpu_busy_ms(void) __attribute__((weak));
        OutScale os;
        output_scale(dw, dh, widescreen_allowed(), SDL_GetTicksNS() / 1e9, mk8_gpu_busy_ms ? mk8_gpu_busy_ms() : -1, &os);
'''

SLOT = 'static Sub *sub(void) {\n'
SLOT_NEW = '''// MK8 (toolchain/dynamic_resolution.py): the GPU's busy time, from the profiler's timestamps around each submission
static _Atomic uint64_t mk8_busy_ticks;  // of the submissions read since output_scale() last asked
static _Atomic bool mk8_busy_seen;
static bool mk8_busy_timer(void) {
    static int state = -1;
    if (g_settings.res_mode != RES_DYNAMIC || !state) return false;
    if (state < 0) {
        const char *e = getenv("MK8_DYNRES_GPU");
        state = !(e && !strcmp(e, "0")) && g_vk.props.limits.timestampComputeAndGraphics;
        VkQueryPoolCreateInfo qi = {.sType = VK_STRUCTURE_TYPE_QUERY_POOL_CREATE_INFO, .queryType = VK_QUERY_TYPE_TIMESTAMP, .queryCount = SUBS * 2};
        if (state && !prof_qp && vkCreateQueryPool(g_vk.dev, &qi, NULL, &prof_qp) != VK_SUCCESS) prof_qp = VK_NULL_HANDLE, state = 0;
    }
    return state;
}
static void mk8_busy_add(uint64_t begin, uint64_t end) {  // (in submission order)
    static uint64_t before;  // a submission can start while the one before it still runs: that time counts once
    if (begin < before && before - begin < 1ull << 30) begin = before;  // (farther apart: the counter started over)
    if (end > begin) atomic_fetch_add(&mk8_busy_ticks, end - begin), before = end;
    mk8_busy_seen = true;
}
double mk8_gpu_busy_ms(void) {
    uint64_t ticks = atomic_exchange(&mk8_busy_ticks, 0);
    return mk8_busy_seen && mk8_busy_timer() ? (double)ticks * g_vk.props.limits.timestampPeriod / 1e6 : -1;
}
''' + SLOT
READ = '                prof_gpu += (uint64_t)((double)(t[1] - t[0]) * g_vk.props.limits.timestampPeriod);\n'
READ_NEW = READ.replace('prof_gpu +=', 'mk8_busy_add(t[0], t[1]), prof_gpu +=')
WRITE = '        if (prof && prof_qp) {\n            vkCmdResetQueryPool('
WRITE_NEW = '        if (mk8_busy_timer() || (prof && prof_qp)) {\n            vkCmdResetQueryPool('


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Dynamic resolution boundary changed: {old.strip()[:80]}')
    return text.replace(old, new)


def prepare_scale(runtime):
    """nvn/output_scale.c asks the MK8 rule."""
    path = runtime/'nvn/output_scale.c'
    text = path.read_text(encoding='utf-8')
    for anchor in (START, END):
        if text.count(anchor) != 1:
            raise ValueError('Dynamic resolution boundary changed')
    text = text[:text.index(START)] + STATE + text[text.index(END) + len(END):]
    path.write_text(replace(replace(text, FACTOR, FACTOR_NEW), RESULT, RESULT_NEW), encoding='utf-8')


def prepare(runtime):
    prepare_scale(runtime)
    for name, edits in (('nvn/vulkan/device.c', ((CALL, CALL_NEW),)),
                        ('nvn/vulkan/exec.c', ((SLOT, SLOT_NEW), (READ, READ_NEW), (WRITE, WRITE_NEW)))):
        path = runtime/name
        text = path.read_text(encoding='utf-8')
        for old, new in edits:
            text = replace(text, old, new)
        path.write_text(text, encoding='utf-8')
