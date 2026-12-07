"""Evaluate occlusion-conditional rendering on the GPU instead of stalling the CPU for the result.

NVN's SetRenderEnableConditional compares two SAMPLES_PASSED reports (toolchain/occlusion.py). The executor resolved
the comparison on the CPU: when either report was still pending it submitted the recording and waited for the GPU to
finish everything recorded so far. In 5-8 player races that happens about once per view, eight times a frame; Windows
report 1796560808 spent 21.2 ms of each 83.5 ms racing frame in these "conditional samples" waits, with the GPU busy
only 21.9 ms per frame.

When both reports are pending in the same submission slot with exactly one occlusion query between them (the shape
NVN's report/draw-box/report pattern produces), the samples counted between the two reports are that query's result.
It is copied into a small predicate buffer and the following draws are recorded under VK_EXT_conditional_rendering:
mode 0 ("render if equal") renders when the count is zero, mode 1 when it is not. That is the same decision the CPU
path makes, taken by the GPU without waiting. The CPU still receives the exact report values when the submission
retires. Every other case (reports already resolved, in different submissions, separated by a counter reset or by
more than one query) keeps the existing exact CPU path. Clears under a GPU predicate fall back to the CPU decision
first, because the executor's clears also do CPU-side bookkeeping.

Off by default: in Windows eight-player reports 1796645186 (off) and 1796646898 (on) the conditional waits per frame
did not drop, while the draws per frame rose about 6%. MK8_OCCL_GPU=1 enables it, and game.log then counts why each
pending condition still waited, to find the report shapes this does not cover.
"""

STATE = r'''
// MK8 (toolchain/conditional_gpu.py): occlusion-conditional rendering decided by the GPU when both reports are
// pending in one submission slot with exactly one query between them. Renderer thread only.
#define MK8_CR_CAP 4096  // predicate words per submission slot
extern bool mk8_cond_render;  // device.c: VK_EXT_conditional_rendering enabled
VkCommandBuffer vk_cmd(void);
void vk_end_pass(void);
static int mk8_cr_state = -1;  // -1 unknown, 0 off, 1 on
static PFN_vkCmdBeginConditionalRenderingEXT mk8_cr_pbegin;
static PFN_vkCmdEndConditionalRenderingEXT mk8_cr_pend;
static VkBuffer mk8_cr_buf[SUBS];
static VmaAllocation mk8_cr_mem[SUBS];
static uint32_t mk8_cr_used[SUBS];
static bool mk8_cr_live;         // the current render enable is a GPU predicate
static bool mk8_cr_inv;          // NVN mode 0: render when no samples passed
static VkBuffer mk8_cr_src;      // predicate word for the current submission
static uint32_t mk8_cr_off;
static const uint64_t *mk8_cr_q; // the guest report pair, for a CPU fallback
static uint64_t mk8_cr_gpu, mk8_cr_cpu_wait, mk8_cr_clear_wait, mk8_cr_carried;
// Why a pending condition still waited: one operand pending, operands in different slots, a counter reset between
// them, not exactly one query between them, no predicate room.
static uint64_t mk8_cr_why[5];
static void mk8_cr_stats(const char *why) {
    LOG("[mk8] occlusion conditions (%s): %llu on the GPU, %llu waited [one pending %llu, two slots %llu, reset %llu, "
        "query count %llu, no room %llu], %llu waited before a clear, %llu carried across submissions\n", why,
        (unsigned long long)mk8_cr_gpu, (unsigned long long)mk8_cr_cpu_wait, (unsigned long long)mk8_cr_why[0],
        (unsigned long long)mk8_cr_why[1], (unsigned long long)mk8_cr_why[2], (unsigned long long)mk8_cr_why[3],
        (unsigned long long)mk8_cr_why[4], (unsigned long long)mk8_cr_clear_wait, (unsigned long long)mk8_cr_carried);
}
static bool mk8_cr_enabled(void) {
    if (mk8_cr_state >= 0) return mk8_cr_state;
    const char *mode = getenv("MK8_OCCL_GPU");
    // Opt-in: eight-player report 1796646898 waited as often with it, while recording the draws the CPU used to skip.
    bool want = mode && *mode && strcmp(mode, "0") != 0;
    if (want && mk8_cond_render) {
        mk8_cr_pbegin = (PFN_vkCmdBeginConditionalRenderingEXT)vkGetDeviceProcAddr(g_vk.dev, "vkCmdBeginConditionalRenderingEXT");
        mk8_cr_pend = (PFN_vkCmdEndConditionalRenderingEXT)vkGetDeviceProcAddr(g_vk.dev, "vkCmdEndConditionalRenderingEXT");
    }
    mk8_cr_state = want && mk8_cond_render && mk8_cr_pbegin && mk8_cr_pend;
    LOG("[mk8] occlusion conditions on the GPU: %s\n", mk8_cr_state ? "on" : want ? "unavailable (no VK_EXT_conditional_rendering)" : "off");
    return mk8_cr_state;
}
static bool mk8_cr_slot_buffer(int slot) {
    if (mk8_cr_buf[slot]) return true;
    VkBufferCreateInfo bi = {.sType = VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO, .size = MK8_CR_CAP * 4,
                             .usage = VK_BUFFER_USAGE_TRANSFER_DST_BIT | VK_BUFFER_USAGE_TRANSFER_SRC_BIT |
                                      VK_BUFFER_USAGE_CONDITIONAL_RENDERING_BIT_EXT};
    VmaAllocationCreateInfo ai = {.usage = VMA_MEMORY_USAGE_AUTO_PREFER_DEVICE};
    if (vmaCreateBuffer(g_vk.vma, &bi, &ai, &mk8_cr_buf[slot], &mk8_cr_mem[slot], NULL) != VK_SUCCESS) {
        mk8_cr_buf[slot] = VK_NULL_HANDLE;
        return false;
    }
    return true;
}
static void mk8_cr_barrier(VkCommandBuffer cb, VkPipelineStageFlags2 dst_stage, VkAccessFlags2 dst_access) {
    VkMemoryBarrier2 mb = {.sType = VK_STRUCTURE_TYPE_MEMORY_BARRIER_2, .srcStageMask = VK_PIPELINE_STAGE_2_TRANSFER_BIT,
                           .srcAccessMask = VK_ACCESS_2_TRANSFER_WRITE_BIT, .dstStageMask = dst_stage, .dstAccessMask = dst_access};
    VkDependencyInfo di = {.sType = VK_STRUCTURE_TYPE_DEPENDENCY_INFO, .memoryBarrierCount = 1, .pMemoryBarriers = &mb};
    vkCmdPipelineBarrier2(cb, &di);
}
// A new submission slot begins (outside any render pass) while a GPU predicate is current: carry its word into this
// slot's buffer, so the predicate never refers to a slot that the ring may reuse.
static void mk8_cr_slot_begin(VkCommandBuffer cb, int slot) {
    mk8_cr_used[slot] = 0;
    if (!mk8_cr_live) return;
    if (!mk8_cr_slot_buffer(slot)) { mk8_cr_live = false; return; }  // (draws then render: never hides wrongly visible work)
    mk8_cr_barrier(cb, VK_PIPELINE_STAGE_2_TRANSFER_BIT, VK_ACCESS_2_TRANSFER_READ_BIT);
    VkBufferCopy region = {.srcOffset = mk8_cr_off, .dstOffset = 0, .size = 4};
    vkCmdCopyBuffer(cb, mk8_cr_src, mk8_cr_buf[slot], 1, &region);
    mk8_cr_barrier(cb, VK_PIPELINE_STAGE_2_CONDITIONAL_RENDERING_BIT_EXT, VK_ACCESS_2_CONDITIONAL_RENDERING_READ_BIT_EXT);
    mk8_cr_src = mk8_cr_buf[slot];
    mk8_cr_off = 0;
    mk8_cr_used[slot] = 1;
    mk8_cr_carried++;
}
// SetRenderEnableConditional: true when the GPU decides (draws are then recorded under the predicate).
static bool mk8_cr_try(const uint64_t *q, uint64_t mode) {
    mk8_cr_live = false;
    if (!q || !mk8_cr_enabled()) return false;
    const uint64_t *b = q + 2;
    int sa = -1, sb = -1;
    uint32_t ka = 0, kb = 0;
    uint64_t qa = 0, qb = 0;
    VkQueryPool pool = VK_NULL_HANDLE;
    uint32_t query = 0, between = 0;
    bool eligible = false, reset = false;
    pthread_mutex_lock(&cq_lock);
    for (int i = 0; i < SUBS; i++) {  // the latest pending report for each operand (as the GPU would see it)
        const Mk8Oq *o = &mk8_oq[i];
        for (uint32_t k = 0; k < o->nrep; k++) {
            if (o->rep_out[k] == q && (sa < 0 || o->seq >= qa)) { sa = i; ka = k; qa = o->seq; }
            if (o->rep_out[k] == b && (sb < 0 || o->seq >= qb)) { sb = i; kb = k; qb = o->seq; }
        }
    }
    if (sa >= 0 && sa == sb && ka != kb) {
        const Mk8Oq *o = &mk8_oq[sa];
        uint32_t lo = ka < kb ? ka : kb, hi = ka < kb ? kb : ka;
        for (uint32_t k = lo + 1; k <= hi; k++) if (!o->rep_out[k]) reset = true;
        query = o->rep_after[lo];
        between = o->rep_after[hi] - query;
        // Exactly one query between the reports, and already ended by the later report.
        eligible = !reset && o->pool && o->rep_after[hi] == query + 1 && query < o->n;
        pool = o->pool;
    }
    bool pending = sa >= 0 || sb >= 0;
    pthread_mutex_unlock(&cq_lock);
    if (!pending) return false;  // both values final in guest memory: the CPU decides without waiting
    if (!eligible) {
        int why = (sa < 0 || sb < 0) ? 0 : sa != sb ? 1 : reset ? 2 : 3;
        mk8_cr_why[why]++;
        if (++mk8_cr_cpu_wait <= 8)
            LOG("[mk8] occlusion condition waits (%s): operands %p/%p in slots %d/%d (reports %u/%u, seq %llu/%llu), "
                "%u queries between\n", why == 0 ? "one pending" : why == 1 ? "two slots" : why == 2 ? "reset" : "query count",
                (const void *)q, (const void *)b, sa, sb, ka, kb, (unsigned long long)qa, (unsigned long long)qb, between);
        if (mk8_cr_cpu_wait % 2000 == 0) mk8_cr_stats("periodic");
        return false;
    }
    vk_end_pass();  // (query copies are outside render passes; reports already end them)
    VkCommandBuffer cb = vk_cmd();
    int slot = cur_sub;
    if (!mk8_cr_slot_buffer(slot) || mk8_cr_used[slot] >= MK8_CR_CAP) { mk8_cr_cpu_wait++; mk8_cr_why[4]++; return false; }
    uint32_t off = mk8_cr_used[slot]++ * 4;
    vkCmdCopyQueryPoolResults(cb, pool, query, 1, mk8_cr_buf[slot], off, 4, VK_QUERY_RESULT_WAIT_BIT);
    mk8_cr_barrier(cb, VK_PIPELINE_STAGE_2_CONDITIONAL_RENDERING_BIT_EXT, VK_ACCESS_2_CONDITIONAL_RENDERING_READ_BIT_EXT);
    mk8_cr_live = true;
    mk8_cr_inv = mode == 0;
    mk8_cr_src = mk8_cr_buf[slot];
    mk8_cr_off = off;
    mk8_cr_q = q;
    if (!mk8_cr_gpu++ || mk8_cr_gpu % 20000 == 0) mk8_cr_stats("periodic");
    return true;
}
// Inside the draw's render pass, around its draw calls.
static bool mk8_cr_draw_begin(VkCommandBuffer cb) {
    if (!mk8_cr_live) return false;
    VkConditionalRenderingBeginInfoEXT bi = {.sType = VK_STRUCTURE_TYPE_CONDITIONAL_RENDERING_BEGIN_INFO_EXT,
                                             .buffer = mk8_cr_src, .offset = mk8_cr_off,
                                             .flags = mk8_cr_inv ? VK_CONDITIONAL_RENDERING_INVERTED_BIT_EXT : 0};
    mk8_cr_pbegin(cb, &bi);
    return true;
}
// Before a clear: the clear paths keep CPU bookkeeping, so take the exact CPU decision (waiting as before).
static bool mk8_cr_cpu_render_off(bool render_off) {
    if (!mk8_cr_live) return render_off;
    mk8_cr_live = false;
    mk8_cr_clear_wait++;
    mk8_oq_wait_pair(mk8_cr_q);
    bool eq = mk8_cr_q[0] == mk8_cr_q[2];
    return mk8_cr_inv ? !eq : eq;  // (mode 0 renders when equal)
}
'''

# exec.c anchors (after toolchain/occlusion.py and the later executor preparations).
STATE_ANCHOR = 'static Sub *sub(void) {\n'
SLOT_OLD = '            mk8_oq_carry = false;\n        }\n'
SLOT_NEW = '            mk8_oq_carry = false;\n            mk8_cr_slot_begin(s->main, cur_sub);  // MK8 (toolchain/conditional_gpu.py)\n        }\n'
COND_OLD = ('                mk8_oq_wait_pair(q);\n'
            '                bool eq = q ? q[0] == q[2] : true;\n'
            '                st.render_off = r->x[0] == 0 ? !eq : eq;\n')
COND_NEW = ('                if (mk8_cr_try(q, r->x[0])) st.render_off = false;  // decided by the GPU (conditional_gpu.py)\n'
            '                else {\n'
            '                mk8_oq_wait_pair(q);\n'
            '                bool eq = q ? q[0] == q[2] : true;\n'
            '                st.render_off = r->x[0] == 0 ? !eq : eq;\n'
            '                }\n')
PLAIN_OLD = '                st.render_off = !r->x[0];\n'
PLAIN_NEW = '                mk8_cr_live = false;\n                st.render_off = !r->x[0];\n'
DEFAULTS_OLD = '    memset(&st, 0, sizeof st);\n    st.pipe_revision = pipe_revision;\n'
DEFAULTS_NEW = DEFAULTS_OLD + '    mk8_cr_live = false;\n'
CLEAR_COLOR_OLD = '        case CMD_CLEAR_COLOR: {\n'
CLEAR_COLOR_NEW = CLEAR_COLOR_OLD + '            st.render_off = mk8_cr_cpu_render_off(st.render_off);\n'
CLEAR_DEPTH_OLD = '        case CMD_CLEAR_DEPTH_STENCIL:\n            if (st.render_off) break;\n'
CLEAR_DEPTH_NEW = ('        case CMD_CLEAR_DEPTH_STENCIL:\n'
                   '            st.render_off = mk8_cr_cpu_render_off(st.render_off);\n'
                   '            if (st.render_off) break;\n')
LOOP_OLD = '    for (int ri = 0; ri < nruns; ri++) {\n'
LOOP_NEW = '    const bool mk8_cr_on = mk8_cr_draw_begin(cb);  // MK8 (toolchain/conditional_gpu.py)\n' + LOOP_OLD
LOOP_END_OLD = '        if (run_n[ri] && (use_index ? icount : count)) mk8_blur_sequence = pending_blur;\n    }\n'
LOOP_END_NEW = LOOP_END_OLD + '    if (mk8_cr_on) mk8_cr_pend(cb);\n'

# device.c anchors
DEV_GLOBAL_OLD = 'VkG g_vk;\n'
DEV_GLOBAL_NEW = 'VkG g_vk;\nbool mk8_cond_render;  // MK8 (toolchain/conditional_gpu.py)\n'
DEV_EXT_ARRAY_OLD = '    const char *ext[20];\n    uint32_t n_ext = 0;\n    ext[n_ext++] = VK_KHR_SWAPCHAIN_EXTENSION_NAME;\n'
DEV_EXT_ARRAY_NEW = DEV_EXT_ARRAY_OLD.replace('ext[20]', 'ext[24]')
DEV_HAS_OLD = '    if (mk8_ed3) ext[n_ext++] = VK_EXT_EXTENDED_DYNAMIC_STATE_3_EXTENSION_NAME;\n'
DEV_HAS_NEW = DEV_HAS_OLD + ('    const char *mk8_cr_mode = getenv("MK8_OCCL_GPU");  // MK8 (toolchain/conditional_gpu.py)\n'
                             '    bool mk8_cr_ext = !(mk8_cr_mode && strcmp(mk8_cr_mode, "0") == 0) &&\n'
                             '                      has_ext(ep, ne, VK_EXT_CONDITIONAL_RENDERING_EXTENSION_NAME);\n')
DEV_FEAT_OLD = '    VkPhysicalDeviceComputeShaderDerivativesFeaturesKHR fsr_deriv_feat = {\n'
DEV_FEAT_NEW = '''    VkPhysicalDeviceConditionalRenderingFeaturesEXT mk8_cr_feat = {
        .sType = VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_CONDITIONAL_RENDERING_FEATURES_EXT};
    if (mk8_cr_ext) {  // MK8 (toolchain/conditional_gpu.py): occlusion conditions evaluated by the GPU
        VkPhysicalDeviceFeatures2 mk8_cr_query = {.sType = VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FEATURES_2, .pNext = &mk8_cr_feat};
        vkGetPhysicalDeviceFeatures2(g_vk.phys, &mk8_cr_query);
        if (mk8_cr_feat.conditionalRendering && n_ext < sizeof ext / sizeof ext[0]) {
            mk8_cr_feat.inheritedConditionalRendering = VK_FALSE;
            mk8_cr_feat.pNext = f.pNext;
            f.pNext = &mk8_cr_feat;
            ext[n_ext++] = VK_EXT_CONDITIONAL_RENDERING_EXTENSION_NAME;
            mk8_cond_render = true;
        }
    }
''' + DEV_FEAT_OLD


def replace(text, old, new, name):
    if text.count(old) != 1:
        raise ValueError(f'Conditional rendering boundary changed: {name}')
    return text.replace(old, new)


def prepare(runtime):
    path = runtime/'nvn/vulkan/exec.c'
    text = path.read_text(encoding='utf-8')
    if 'mk8_cr_try' in text:
        raise ValueError('Conditional rendering already prepared')
    text = replace(text, STATE_ANCHOR, STATE + STATE_ANCHOR, 'state')
    text = replace(text, SLOT_OLD, SLOT_NEW, 'slot begin')
    text = replace(text, COND_OLD, COND_NEW, 'conditional render enable')
    text = replace(text, PLAIN_OLD, PLAIN_NEW, 'plain render enable')
    text = replace(text, DEFAULTS_OLD, DEFAULTS_NEW, 'state defaults')
    text = replace(text, CLEAR_COLOR_OLD, CLEAR_COLOR_NEW, 'colour clear')
    text = replace(text, CLEAR_DEPTH_OLD, CLEAR_DEPTH_NEW, 'depth clear')
    text = replace(text, LOOP_OLD, LOOP_NEW, 'draw loop')
    text = replace(text, LOOP_END_OLD, LOOP_END_NEW, 'draw loop end')
    path.write_text(text, encoding='utf-8')
    device = runtime/'nvn/vulkan/device.c'
    setup = device.read_text(encoding='utf-8')
    setup = replace(setup, DEV_GLOBAL_OLD, DEV_GLOBAL_NEW, 'device global')
    setup = replace(setup, DEV_EXT_ARRAY_OLD, DEV_EXT_ARRAY_NEW, 'extension array')
    setup = replace(setup, DEV_HAS_OLD, DEV_HAS_NEW, 'extension probe')
    setup = replace(setup, DEV_FEAT_OLD, DEV_FEAT_NEW, 'feature chain')
    device.write_text(setup, encoding='utf-8')
