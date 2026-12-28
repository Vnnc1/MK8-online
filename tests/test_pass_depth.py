"""Every render pass has a depth attachment on the Intel drivers that crash in one without it, and only there."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'toolchain'))
import pass_depth  # noqa: E402
from host import prepare_host_sources  # noqa: E402
from native import DEFAULT_COMPILER, cflags, compiler_env, dep_include, has_native_package  # noqa: E402

HEADER = r'''
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <vulkan/vulkan.h>
#define LOG(...) printf(__VA_ARGS__)
#define VK_CHECK(x) do { if ((x) != VK_SUCCESS) return VK_NULL_HANDLE; } while (0)
typedef struct Block *VmaAllocation;
typedef int VmaAllocator;
typedef struct { int usage; } VmaAllocationCreateInfo;
enum { VMA_MEMORY_USAGE_AUTO_PREFER_DEVICE = 8 };
typedef struct { VkDevice dev; VmaAllocator vma; struct { uint32_t vendorID, driverVersion; } props; } VkG;
extern VkG g_vk;
VkResult make_image(const VkImageCreateInfo *info, VkImage *image, VmaAllocation *memory);
VkResult make_view(const VkImageViewCreateInfo *info, VkImageView *view);
#define vmaCreateImage(vma, info, how, image, memory, x) ((void)(vma), (void)(how), make_image(info, image, memory))
#define vkCreateImageView(dev, info, x, view) make_view(info, view)
void vk_defer_image(VkImage image, VmaAllocation memory);
void vk_defer_view(VkImageView view);
void vk_image_init_layout(VkCommandBuffer cb, VkImage image, VkImageAspectFlags aspect);
void mk8r_vkCmdBeginRendering(VkCommandBuffer cb, const VkRenderingInfo *info);
'''
HARNESS = r'''
#include "vulkan/vk.h"
#include <assert.h>
#include <stdlib.h>
VkG g_vk;
VkFormat mk8_spare_depth(void);
void mk8_begin_rendering(VkCommandBuffer cb, const VkRenderingInfo *info);
static VkExtent3D made;
static int images, layouts, dropped;
static VkRenderingInfo got;
static VkRenderingAttachmentInfo got_depth;
static const VkRenderingInfo *given;
VkResult make_image(const VkImageCreateInfo *info, VkImage *image, VmaAllocation *memory) {
    assert(info->format == mk8_spare_depth() && info->samples == VK_SAMPLE_COUNT_1_BIT);
    assert(info->usage & VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT);
    made = info->extent;
    *image = (VkImage)(uintptr_t)++images;
    *memory = NULL;
    return VK_SUCCESS;
}
VkResult make_view(const VkImageViewCreateInfo *info, VkImageView *view) {
    assert(info->subresourceRange.aspectMask == VK_IMAGE_ASPECT_DEPTH_BIT);
    *view = (VkImageView)(uintptr_t)(100 + (uintptr_t)info->image);
    return VK_SUCCESS;
}
void vk_defer_image(VkImage image, VmaAllocation memory) { (void)memory; assert(image); dropped++; }
void vk_defer_view(VkImageView view) { assert(view); }
void vk_image_init_layout(VkCommandBuffer cb, VkImage image, VkImageAspectFlags aspect) {
    assert(image && aspect == VK_IMAGE_ASPECT_DEPTH_BIT && !cb);
    layouts++;
}
void mk8r_vkCmdBeginRendering(VkCommandBuffer cb, const VkRenderingInfo *info) {
    (void)cb;
    given = info, got = *info;
    if (info->pDepthAttachment) got_depth = *info->pDepthAttachment;
}
int main(int argc, char **argv) {
    assert(argc == 4);
    g_vk.props.vendorID = strtoul(argv[1], NULL, 0);
    g_vk.props.driverVersion = strtoul(argv[2], NULL, 0);
    int on = atoi(argv[3]);
    VkRenderingAttachmentInfo colors[2] = {{.imageView = (VkImageView)(uintptr_t)7}, {.imageView = (VkImageView)(uintptr_t)8}},
                              own = {.imageView = (VkImageView)(uintptr_t)9}, none = {0};
    VkRenderingInfo pass = {.renderArea = {{0, 0}, {288, 163}}, .layerCount = 1, .colorAttachmentCount = 2, .pColorAttachments = colors};
    assert(mk8_spare_depth() == (on ? VK_FORMAT_D16_UNORM : VK_FORMAT_UNDEFINED));
    mk8_begin_rendering(NULL, &pass);
    if (!on) {
        assert(given == &pass && !got.pDepthAttachment && !images);
        return 0;
    }
    assert(got.pDepthAttachment && got_depth.imageView == (VkImageView)(uintptr_t)101 && !got.pStencilAttachment);
    assert(got_depth.loadOp == VK_ATTACHMENT_LOAD_OP_DONT_CARE && got_depth.storeOp == VK_ATTACHMENT_STORE_OP_DONT_CARE);
    assert(got.colorAttachmentCount == 2 && got.pColorAttachments == colors && got.renderArea.extent.width == 288);
    assert(!pass.pDepthAttachment && images == 1 && layouts == 1 && made.width >= 288 && made.height >= 163);
    // An attachment without a view is no attachment, and a pass inside the image needs no other
    pass.pDepthAttachment = pass.pStencilAttachment = &none;
    mk8_begin_rendering(NULL, &pass);
    assert(got_depth.imageView == (VkImageView)(uintptr_t)101 && images == 1);
    // A pass with depth, or with only stencil, goes on as it is
    pass.pDepthAttachment = &own;
    mk8_begin_rendering(NULL, &pass);
    assert(given == &pass && got_depth.imageView == own.imageView);
    pass.pDepthAttachment = NULL, pass.pStencilAttachment = &own;
    mk8_begin_rendering(NULL, &pass);
    assert(given == &pass && images == 1);
    // A larger pass gets a larger image that still covers the smaller ones; the old one goes when the GPU is done
    pass.pStencilAttachment = NULL, pass.renderArea = (VkRect2D){{0, 0}, {1920, 100}};
    mk8_begin_rendering(NULL, &pass);
    assert(images == 2 && layouts == 2 && dropped == 1 && made.width >= 1920 && made.height >= 163);
    pass.renderArea = (VkRect2D){{10, 20}, {1910, 1060}};
    mk8_begin_rendering(NULL, &pass);
    assert(images == 3 && dropped == 2 && made.width >= 1920 && made.height >= 1080);
    pass.renderArea = (VkRect2D){{0, 0}, {1920, 1080}};
    mk8_begin_rendering(NULL, &pass);
    assert(images == 3 && got_depth.imageView == (VkImageView)(uintptr_t)103);
    return 0;
}
'''


class PassDepthTests(unittest.TestCase):
    def test_every_pass_and_pipeline_goes_through_it(self):
        with tempfile.TemporaryDirectory() as folder:
            runtime = prepare_host_sources(ROOT/'upstream/smm2recomp/recomp', Path(folder)/'host')
            executor = (runtime/'nvn/vulkan/exec.c').read_text(encoding='utf-8')
            self.assertIn(pass_depth.EDITS['nvn/vulkan/vk.h'][0][1], (runtime/'nvn/vulkan/vk.h').read_text(encoding='utf-8'))
            # A pipeline without depth names the spare attachment's format wherever one is made
            for name in ('exec.c', 'imgui_glue.cpp'):
                text = (runtime/'nvn/vulkan'/name).read_text(encoding='utf-8')
                made = len(re.findall(r'VkPipelineRenderingCreateInfo \w+ = \{|PipelineRenderingCreateInfo\.sType', text))
                self.assertEqual(text.count('mk8_spare_depth()'), made, name)
                self.assertGreater(made, 0)
            # and nothing starts a pass behind its back
            direct = [path.name for path in runtime.rglob('*.[chi]*')
                      if re.search(r'(?:vkl_|\(vk)CmdBeginRender\w+\)?\(', path.read_text(encoding='utf-8', errors='replace'))]
            self.assertEqual(sorted(set(direct)), ['mk8_parallel_record.inc'])
            self.assertIn('bool dt = st.ds[0] && !nodt && pass_depth;', executor)  # (the spare one is never tested)

    @unittest.skipUnless(DEFAULT_COMPILER.is_file() and has_native_package('vulkan', 'include/vulkan/vulkan.h'),
                         'Native compiler and Vulkan headers required')
    def test_only_the_drivers_that_need_it_get_the_attachment(self):
        intel, nvidia = '0x8086', '0x10de'
        windows = sys.platform == 'win32'
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            (out/'include/vulkan').mkdir(parents=True)
            (out/'include/vulkan/vk.h').write_text(HEADER, encoding='utf-8')
            (out/'harness.c').write_text(HARNESS, encoding='utf-8')
            exe = out/'depth.exe'
            build = subprocess.run([*map(str, cflags()), '-O1', '-Wall', '-Wextra', '-Werror', '-UNDEBUG',
                                    '-I'+str(out/'include'), '-isystem', str(dep_include()), str(out/'harness.c'),
                                    str(ROOT/'runtime/mk8/graphics/pass_depth.c'), '-o', str(exe), '-lpthread'],
                                   env=compiler_env(), capture_output=True, text=True)
            self.assertEqual(build.returncode, 0, build.stderr[-3000:])
            for vendor, driver, forced, on in ((intel, 101 << 14 | 1660, None, windows), (intel, 101 << 14 | 2115, None, windows),
                                               (intel, 101 << 14 | 2135, None, windows), (intel, 100 << 14 | 9864, None, windows),
                                               (intel, 101 << 14 | 2145, None, False), (intel, 101 << 14 | 7095, None, False),
                                               (nvidia, 1 << 14, None, False), (nvidia, 1 << 14, '1', True),
                                               (intel, 101 << 14 | 2135, '0', False), (intel, 101 << 14 | 2135, '', windows)):
                env = {k: v for k, v in compiler_env().items() if k != 'MK8_PASS_DEPTH'}
                if forced is not None:
                    env['MK8_PASS_DEPTH'] = forced
                run = subprocess.run([str(exe), vendor, str(driver), str(int(on))], capture_output=True, text=True, env=env)
                self.assertEqual(run.returncode, 0, f'{vendor} {driver >> 14}.{driver & 0x3fff} {forced}: {run.stderr}')
                self.assertEqual('a depth attachment in every pass' in run.stdout, on)


if __name__ == '__main__':
    unittest.main()
