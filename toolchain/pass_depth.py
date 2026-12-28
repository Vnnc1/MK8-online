"""Keep old Intel Windows drivers from closing the game in its first 3D frame (runtime only).

31.0.101.1660, 101.2115 and 101.2135 crash inside vkCmdBeginRendering (#340, #426, #503). They keep the note that a
pass has a depth attachment until the command buffer is reset, so a pass without one reads its depth view from a slot
that an earlier pass left behind. On those drivers runtime/mk8/graphics/pass_depth.c gives every pass a depth
attachment, and the pipelines drawn in it name its format. Every pass of the renderer starts through the mapping in
nvn/vulkan/vk.h (toolchain/parallel_record.py), so the new function goes in front of it there.

MK8_PASS_DEPTH=1 does it on any driver, 0 never.
"""

EDITS = {
    'nvn/vulkan/vk.h': (('#define vkCmdBeginRendering(...) mk8r_vkCmdBeginRendering(__VA_ARGS__)\n',
                         'void mk8_begin_rendering(VkCommandBuffer cb, const VkRenderingInfo *info);  // MK8 (toolchain/pass_depth.py)\n'
                         'VkFormat mk8_spare_depth(void);\n'
                         '#define vkCmdBeginRendering(...) mk8_begin_rendering(__VA_ARGS__)\n', 1),),
    'nvn/vulkan/exec.c': (('.depthAttachmentFormat = pass_depth,', '.depthAttachmentFormat = pass_depth || pass_stencil ? pass_depth : mk8_spare_depth(),', 1),
                          ('.depthAttachmentFormat = k->depth,', '.depthAttachmentFormat = k->depth || k->stencil ? k->depth : mk8_spare_depth(),', 1),
                          ('.pColorAttachmentFormats = &fmt};\n', '.pColorAttachmentFormats = &fmt, .depthAttachmentFormat = mk8_spare_depth()};\n', 2)),
    'nvn/vulkan/imgui_glue.cpp': (('extern "C" bool vk_imgui_backend_init(void) {\n',
                                   'extern "C" VkFormat mk8_spare_depth(void);  // MK8 (toolchain/pass_depth.py)\n'
                                   'extern "C" bool vk_imgui_backend_init(void) {\n', 1),
                                  ('    ii.PipelineRenderingCreateInfo.pColorAttachmentFormats = &g_vk.sc_format;\n',
                                   '    ii.PipelineRenderingCreateInfo.pColorAttachmentFormats = &g_vk.sc_format;\n'
                                   '    ii.PipelineRenderingCreateInfo.depthAttachmentFormat = mk8_spare_depth();\n', 1)),
}


def prepare(runtime):
    for name, edits in EDITS.items():
        path = runtime/name
        text = path.read_text(encoding='utf-8')
        for old, new, count in edits:
            if text.count(old) != count:
                raise ValueError(f'Pass depth boundary changed in {name}: {old.strip()[:70]}')
            text = text.replace(old, new)
        path.write_text(text, encoding='utf-8')
