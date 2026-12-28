// MK8 (toolchain/pass_depth.py): a depth attachment in every render pass, for Intel's Windows drivers before
// 31.0.101.2145.
//
// Those drivers note in the command buffer that a pass has a depth attachment and never clear the note. A later pass
// without one then takes its depth view from the slot after its colors, which holds whatever an earlier pass left
// there. MK8's first 3D frame draws six cube faces in one pass, then passes with depth, then a pass with two colors:
// the slot still held the third cube face, and the driver read a depth description that a color view does not have
// (#340, #426, #503: an access violation at 0x68 inside vkCmdBeginRendering). 31.0.101.2145 clears the note.
//
// With a depth attachment in every pass the note is always true and the slot always this pass's own. The spare one is
// neither tested nor written: the renderer turns both off in a pass without a depth target. It has one sample, like
// everything MK8 draws.
//
// MK8_PASS_DEPTH=1/0: on any driver / never.
#include "vulkan/vk.h"

#include <pthread.h>
#include <stdlib.h>

#define FIXED (101u << 14 | 2145u)  // how Intel's Windows driver packs 31.0.101.2145
#define FORMAT VK_FORMAT_D16_UNORM  // every device draws to it
#define STEP 1024u

static bool wanted(void) {
    static int on = -1;
    if (on < 0) {
        const char *set = getenv("MK8_PASS_DEPTH");
#ifdef _WIN32
        int use = g_vk.props.vendorID == 0x8086 && g_vk.props.driverVersion < FIXED;
#else
        int use = 0;
#endif
        if (set && *set) use = atoi(set) != 0;
        if (use) LOG("[mk8] a depth attachment in every pass (Intel drivers before 31.0.101.2145 crash without it)\n");
        on = use;
    }
    return on;
}

// The depth format of the pipelines drawn in a pass without a depth target
VkFormat mk8_spare_depth(void) { return wanted() ? FORMAT : VK_FORMAT_UNDEFINED; }

// A view at least that large, in the layout every image of the renderer has
static VkImageView spare(VkCommandBuffer cb, uint32_t width, uint32_t height) {
    static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
    static VkImage image;
    static VmaAllocation memory;
    static VkImageView view;
    static VkExtent3D size = {0, 0, 1};
    pthread_mutex_lock(&lock);
    if (width > size.width || height > size.height) {
        if (view) vk_defer_view(view), vk_defer_image(image, memory);
        if (width > size.width) size.width = (width + STEP - 1) / STEP * STEP;
        if (height > size.height) size.height = (height + STEP - 1) / STEP * STEP;
        VkImageCreateInfo ci = {.sType = VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO, .imageType = VK_IMAGE_TYPE_2D, .format = FORMAT,
                                .extent = size, .mipLevels = 1, .arrayLayers = 1, .samples = VK_SAMPLE_COUNT_1_BIT,
                                .tiling = VK_IMAGE_TILING_OPTIMAL, .usage = VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT};
        VmaAllocationCreateInfo ai = {.usage = VMA_MEMORY_USAGE_AUTO_PREFER_DEVICE};
        VK_CHECK(vmaCreateImage(g_vk.vma, &ci, &ai, &image, &memory, NULL));
        VkImageViewCreateInfo vi = {.sType = VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO, .image = image,
                                    .viewType = VK_IMAGE_VIEW_TYPE_2D, .format = FORMAT,
                                    .subresourceRange = {VK_IMAGE_ASPECT_DEPTH_BIT, 0, 1, 0, 1}};
        VK_CHECK(vkCreateImageView(g_vk.dev, &vi, NULL, &view));
        vk_image_init_layout(cb, image, VK_IMAGE_ASPECT_DEPTH_BIT);
    }
    VkImageView v = view;
    pthread_mutex_unlock(&lock);
    return v;
}

void mk8_begin_rendering(VkCommandBuffer cb, const VkRenderingInfo *info) {
    bool has = (info->pDepthAttachment && info->pDepthAttachment->imageView) ||
               (info->pStencilAttachment && info->pStencilAttachment->imageView);
    if (has || !wanted()) {
        mk8r_vkCmdBeginRendering(cb, info);
        return;
    }
    VkRenderingAttachmentInfo depth = {
        .sType = VK_STRUCTURE_TYPE_RENDERING_ATTACHMENT_INFO, .imageLayout = VK_IMAGE_LAYOUT_GENERAL,
        .imageView = spare(cb, (uint32_t)info->renderArea.offset.x + info->renderArea.extent.width,
                           (uint32_t)info->renderArea.offset.y + info->renderArea.extent.height),
        .loadOp = VK_ATTACHMENT_LOAD_OP_DONT_CARE, .storeOp = VK_ATTACHMENT_STORE_OP_DONT_CARE};
    VkRenderingInfo with = *info;
    with.pDepthAttachment = &depth;
    mk8r_vkCmdBeginRendering(cb, &with);
}
