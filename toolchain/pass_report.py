"""Name the render pass being started when the graphics driver crashes in vkCmdBeginRendering (runtime only).

Intel's Windows drivers 101.1660, 101.2115 and 101.2135 close the game inside vkCmdBeginRendering in the first 3D
frame of the menu (#340, #426, #503). The report showed only addresses inside igvk64.dll, so nobody could tell which
of the frame's passes the driver refuses. The crash report now lists the attachments of that pass: size, formats,
level, layer and load operation. The pass is described from the renderer's own state, on the thread that crashed, so
nothing is recorded or copied while the game runs.

MK8_TRACE_PASSES=1 logs each kind of pass once, with the frame it first appeared in, to compare PCs that crash with
PCs that do not.
"""

BEGIN = '''        LOG(" depth %d\\n", has_d);
    }
    vkCmdBeginRendering(cb, &ri);
'''
BEGIN_NEW = '''        LOG(" depth %d\\n", has_d);
    }
    mk8_pass_starting = &ri;  // MK8 (toolchain/pass_report.py)
    if (mk8_trace_passes()) mk8_pass_kind(&ri);
    vkCmdBeginRendering(cb, &ri);
    mk8_pass_starting = NULL;
'''
FUNCTION = 'static void begin_pass(void) {\n'
FUNCTION_NEW = '''// MK8 (toolchain/pass_report.py): the pass this thread is handing to the driver, described for the crash report
static __thread const VkRenderingInfo *mk8_pass_starting;
static size_t mk8_pass_describe(const VkRenderingInfo *ri, char *out, size_t size) {
    int n = snprintf(out, size, "%u color, area %ux%u, samples %d", ri->colorAttachmentCount, ri->renderArea.extent.width,
                     ri->renderArea.extent.height, (int)pass_samples);
    for (int i = 0; i <= st.rt.ncolor && n > 0 && (size_t)n < size; i++) {
        bool depth = i == st.rt.ncolor;
        const NvnTexture *t = depth ? st.rt.depth : st.rt.color[i];
        const VkRenderingAttachmentInfo *a = depth ? ri->pDepthAttachment ? ri->pDepthAttachment : ri->pStencilAttachment
                                             : (uint32_t)i < ri->colorAttachmentCount ? &ri->pColorAttachments[i] : NULL;
        const TexBackend *b = t ? t->backend : NULL;
        if (!a || !b) { n += snprintf(out + n, size - n, "; %s%d none", depth ? "d" : "c", depth ? 0 : i); continue; }
        bool has = depth ? st.rt.has_dview : st.rt.has_cview[i];
        const NvnTextureView *v = depth ? &st.rt.dview : &st.rt.cview[i];
        n += snprintf(out + n, size - n, "; %s%d %ux%u format %d (pass %d) level %d of %u layer %d of %u load %d%s%s",
                      depth ? "d" : "c", depth ? 0 : i, b->width, b->height, (int)b->format,
                      (int)(depth ? pass_depth ? pass_depth : pass_stencil : pass_color[i]),
                      has && (v->setmask & 1) ? (int)v->base_level : 0, b->levels, has && (v->setmask & 2) ? (int)v->min_layer : 0,
                      b->layers, (int)a->loadOp, depth && ri->pStencilAttachment ? " stencil" : "", a->imageView ? "" : " no view");
    }
    return n > 0 ? (size_t)n : 0;
}
void mk8_pass_report(void) {  // runtime/dispatch.c rt_fault_report, on the thread that crashed
    static char text[1536];
    if (!mk8_pass_starting) return;
    mk8_pass_describe(mk8_pass_starting, text, sizeof text);
    fprintf(stderr, "    in vkCmdBeginRendering: %s\\n", text);
}
static bool mk8_trace_passes(void) {
    static int on = -1;
    if (on < 0) { const char *e = getenv("MK8_TRACE_PASSES"); on = e && atoi(e); }
    return on;
}
static void mk8_pass_kind(const VkRenderingInfo *ri) {  // (MK8_TRACE_PASSES: serial frames only, no lock)
    static uint64_t seen[512];
    static int n;
    char text[1536];
    uint64_t h = 1469598103934665603ull;
    for (size_t i = 0, l = mk8_pass_describe(ri, text, sizeof text); i < l && i < sizeof text - 1; i++) h = (h ^ (uint8_t)text[i]) * 1099511628211ull;
    for (int i = 0; i < n; i++) if (seen[i] == h) return;
    if (n == 512) return;
    seen[n++] = h;
    LOG("[mk8:pass] frame %llu kind %d: %s\\n", (unsigned long long)vk_frame_counter(), n, text);
}
''' + FUNCTION
REPORT = '''            (unsigned long long)lr, ls ? ls : "?");
    rt_fatal_trace();
'''
REPORT_NEW = '''            (unsigned long long)lr, ls ? ls : "?");
    extern void mk8_pass_report(void) __attribute__((weak));  // MK8 (toolchain/pass_report.py)
    if (mk8_pass_report) mk8_pass_report();
    rt_fatal_trace();
'''


def prepare(runtime):
    for name, edits in (('nvn/vulkan/exec.c', ((FUNCTION, FUNCTION_NEW), (BEGIN, BEGIN_NEW))),
                        ('dispatch.c', ((REPORT, REPORT_NEW),))):
        path = runtime/name
        text = path.read_text(encoding='utf-8')
        for old, new in edits:
            if text.count(old) != 1:
                raise ValueError(f'Pass report boundary changed in {name}: {old.strip()[:70]}')
            text = text.replace(old, new)
        path.write_text(text, encoding='utf-8')
