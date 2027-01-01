"""Guest fences and presentation waits in the pinned Vulkan runtime.

nvnSyncWait waited only for work already submitted when its fence belonged to a submission another thread was
still recording, so the game saw the fence signalled and rewrote memory the GPU had yet to read (MK8 4.0.1 boots
56-59: green/yellow blocks and blown-out frames that LARECOMP_SYNC_SUBMIT / LARECOMP_SYNC_FLUSH removed).
"""

STATE = '''
// MK8: which thread is recording the open submission (exec.c records on the thread that submits)
static pthread_cond_t mk8_seq_cond = PTHREAD_COND_INITIALIZER;
static pthread_t mk8_seq_recorder;
static bool mk8_seq_recording;
'''

WAIT = '''void renderer_wait_seq(uint64_t seq) {
    if (!seq) return;
    // A fence in a submission still being recorded is satisfied once that submission is submitted and done:
    // another thread's open submission is waited for here; this thread's own is submitted first.
    pthread_mutex_lock(&seq_lock);
    uint64_t t0 = plat_now_ns();
    bool warned = false;
    while (seq > submit_seq) {
        if (!mk8_seq_recording || pthread_equal(mk8_seq_recorder, pthread_self())) {
            pthread_mutex_unlock(&seq_lock);
            wait_why = "SyncWait (open submission)";
            renderer_flush();
            return;
        }
        struct timespec ts;
        clock_gettime(CLOCK_REALTIME, &ts);
        ts.tv_nsec += 100000000;
        if (ts.tv_nsec >= 1000000000) ts.tv_sec++, ts.tv_nsec -= 1000000000;
        pthread_cond_timedwait(&mk8_seq_cond, &seq_lock, &ts);
        if (!warned && plat_now_ns() - t0 > 2000000000ull) {
            warned = true;
            LOG("[vk] SyncWait: submission %llu still open after 2 s (submitted %llu)\\n", (unsigned long long)seq,
                (unsigned long long)submit_seq);
        }
    }
    pthread_mutex_unlock(&seq_lock);
    wait_why = "SyncWait";
    vk_wait_seq(seq);
}
'''

OLD_WAIT = '''void renderer_wait_seq(uint64_t seq) {
    if (!seq) return;
    pthread_mutex_lock(&seq_lock);
    uint64_t s = submit_seq;
    pthread_mutex_unlock(&seq_lock);
    wait_why = seq > s ? "SyncWait (fence not submitted yet)" : "SyncWait";
    vk_wait_seq(seq > s ? s : seq);  // not submitted yet (other thread): everything submitted so far
}
'''


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'GPU wait boundary changed: {old[:90]}')
    return text.replace(old, new)


def pace_generated_frames(text):
    # A driver can spend a refresh inside the generated present (#532). Observe GPU completion
    # on the existing present thread during that call, before the real image is handed to it.
    text = replace(text, 'bool ok; TexBackend *off; } Frame;', 'bool ok, generated; TexBackend *off; } Frame;')
    text = replace(text, '                t_gen = plat_now_ns();\n', '')
    present = '                vk_frame_end(fg_base[0] ? gen_path : NULL);'
    text = replace(text, present, '''                t_gen = plat_now_ns();
                cur_frame.generated = true;
''' + present + '''
                cur_frame.generated = false;''')
    text = replace(text, '''static uint64_t last_frame_seq;  // the submission of the last window image (the in-between one, for a deferred present)
''', '')
    text = replace(text, '''    uint64_t prev_frame_seq = last_frame_seq;
    last_frame_seq = seq;
    static int started = -1;
    if (present_at && started < 0) {''', '''    static int started = -1;
    if ((cur_frame.generated || present_at) && started < 0) {''')
    text = replace(text, '    if (present_at && started) {', '''    if (cur_frame.generated && started) {
        pthread_mutex_lock(&dp_lock);
        dp.gen_seq = seq;
        pthread_cond_signal(&dp_cond);
        pthread_mutex_unlock(&dp_lock);
    }
    if (present_at && started) {''')
    text = replace(text, 'dp.at = present_at, dp.gen_seq = prev_frame_seq;', 'dp.at = present_at;')
    text = replace(text, '''    pthread_mutex_lock(&dp_lock);
    for (;;) {
        while (!dp.pending) pthread_cond_wait(&dp_cond, &dp_lock);
        uint64_t at = dp.at, gen_seq = dp.gen_seq;''', '''    uint64_t ready_ns = 0;
    pthread_mutex_lock(&dp_lock);
    for (;;) {
        while (!dp.pending && !dp.gen_seq) pthread_cond_wait(&dp_cond, &dp_lock);
        // A timeline wait alone never owns the swapchain. Only dp.pending blocks the next acquire.
        uint64_t at = dp.at, gen_seq = dp.gen_seq;
        dp.gen_seq = 0;''')
    return replace(text, '''            if (vkWaitSemaphores(g_vk.dev, &wi, 1000000000ull) == VK_SUCCESS) at = framegen_real_present_at(at, plat_now_ns());
        }''', '''            ready_ns = vkWaitSemaphores(g_vk.dev, &wi, 1000000000ull) == VK_SUCCESS ? plat_now_ns() : 0;
            pthread_mutex_lock(&dp_lock);
            continue;
        }
        if (ready_ns) at = framegen_real_present_at(at, ready_ns);
        ready_ns = 0;''')


def prepare(runtime):
    execute = runtime/'nvn/vulkan/exec.c'
    text = execute.read_text(encoding='utf-8')
    lock = 'static pthread_mutex_t seq_lock = PTHREAD_MUTEX_INITIALIZER;\n'
    text = replace(text, lock, lock + STATE)
    text = replace(text, '#include <pthread.h>\n', '#include <pthread.h>\n#include <time.h>\n')
    begun = '    VK_CHECK(vkBeginCommandBuffer(*cb, &bi));\n    *begun = true;\n'
    text = replace(text, begun, begun + '    pthread_mutex_lock(&seq_lock);\n    mk8_seq_recorder = pthread_self();\n'
                                        '    mk8_seq_recording = true;\n    pthread_mutex_unlock(&seq_lock);\n')
    submitted = '    pthread_mutex_lock(&seq_lock);\n    submit_seq++;\n    pthread_mutex_unlock(&seq_lock);\n'
    text = replace(text, submitted, '    pthread_mutex_lock(&seq_lock);\n    submit_seq++;\n    mk8_seq_recording = false;\n'
                                    '    pthread_cond_broadcast(&mk8_seq_cond);\n    pthread_mutex_unlock(&seq_lock);\n')
    text = replace(text, OLD_WAIT, WAIT)
    # Callers recycle command pools and buffers as soon as vk_wait_seq returns.
    wait = '    VkResult r = vkWaitSemaphores(g_vk.dev, &wi, 10ull * 1000000000ull);\n'
    text = replace(text, wait, wait + '''    if (r == VK_TIMEOUT) {
        LOG("[vk] submission %llu still pending after 10 s (%s), retrying\\n",
            (unsigned long long)seq, wait_why ? wait_why : "other");
        r = vkWaitSemaphores(g_vk.dev, &wi, 10ull * 1000000000ull);
    }
''')
    text = replace(text,
                   '    if (r == VK_TIMEOUT) LOG("[vk] GPU did not finish submission %llu within 10 s (device lost?)\\n", (unsigned long long)seq);',
                   '''    if (r == VK_TIMEOUT) {
        extern void mk8_fatal_trace(bool recover_mods) __attribute__((noreturn));
        fprintf(stderr, "FATAL: GPU submission %llu still pending after two waits\\n", (unsigned long long)seq);
        mk8_fatal_trace(false);
    }''')
    # SMM2's pacing raises the game's GPU timing counters to 20 ms so that SMM2 takes its two-steps-per-frame 30 fps
    # mode. MK8 4.0.1 has no such mode: Time Trial boot 67 measured 25.33 s of race timer over 1520 frames (16.66 ms
    # per frame, 48% speed at 29 fps) with pacing on, and the forged counters coincided with flashes. Opt-in only.
    text = replace(text, 'const char *e = getenv("LARECOMP_PACE"); on = !e || atoi(e) != 0;',
                   'const char *e = getenv("LARECOMP_PACE"); on = e && atoi(e) != 0; /* MK8: off unless asked */')
    # (Test) MK8_TIMESTAMP_TOP_GPU=1: TIMESTAMP_TOP counters (type 16) get the GPU's time too, like type 0, instead of
    # the host clock at translation: MK8 reports both, and mixing the two clocks can make an interval negative.
    text = replace(text, '            if (mode == 2 && type == 0) {  // (type 0: timestamp)\n',
                   '            static int mk8_top_gpu = -1;\n'
                   '            if (mk8_top_gpu < 0) mk8_top_gpu = getenv("MK8_TIMESTAMP_TOP_GPU") != NULL;\n'
                   '            if (mode == 2 && (type == 0 || (type == 16 && mk8_top_gpu))) {  // (type 0: timestamp; 16: top of pipe)\n')
    text = replace(text, '                    vkCmdWriteTimestamp2(cb, VK_PIPELINE_STAGE_2_ALL_COMMANDS_BIT, q->pool, q->n);\n                    q->out[q->n++] = out;\n',
                   '                    vkCmdWriteTimestamp2(cb, type == 16 ? VK_PIPELINE_STAGE_2_TOP_OF_PIPE_BIT : VK_PIPELINE_STAGE_2_ALL_COMMANDS_BIT,\n'
                   '                                         q->pool, q->n);\n                    q->out[q->n++] = out;\n')
    execute.write_text(text, encoding='utf-8')
    objects = runtime/'nvn/objects.c'
    text = objects.read_text(encoding='utf-8')
    text = replace(text, '''        uint64_t d = next - now;
        struct timespec ts = {(time_t)(d / 1000000000ull), (long)(d % 1000000000ull)};
        nanosleep(&ts, NULL);
''', '''        // Use the host's high-resolution deadline wait; Windows nanosleep truncates to milliseconds.
        plat_sleep_until_ns(next);
''')
    objects.write_text(text, encoding='utf-8')
    device = runtime/'nvn/vulkan/device.c'
    device.write_text(pace_generated_frames(device.read_text(encoding='utf-8')), encoding='utf-8')
    # A stalled GPU alone is no evidence against the loaded mods. Keep the normal crash trace and notice.
    dispatch = runtime/'dispatch.c'
    text = dispatch.read_text(encoding='utf-8')
    text = replace(text, 'void rt_fatal_trace(void) {', '''void mk8_fatal_trace(bool recover_mods) __attribute__((noreturn));
void rt_fatal_trace(void) { mk8_fatal_trace(true); }
void mk8_fatal_trace(bool recover_mods) {''')
    text = replace(text, '    usermods_note_crash();', '    if (recover_mods) usermods_note_crash();')
    dispatch.write_text(text, encoding='utf-8')
