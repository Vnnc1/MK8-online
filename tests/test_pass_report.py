"""A crash inside vkCmdBeginRendering names the render pass that the driver was given."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'toolchain'))
import pass_report  # noqa: E402
from host import prepare_host_sources  # noqa: E402
from native import DEFAULT_COMPILER, cflags, compiler_env, dep_include, has_native_package  # noqa: E402

HARNESS = r'''
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vulkan/vulkan.h>
#define LOG(...) printf(__VA_ARGS__)
typedef struct { uint32_t width, height, levels, layers; VkFormat format; } TexBackend;
typedef struct { TexBackend *backend; } NvnTexture;
typedef struct { unsigned setmask; int base_level, min_layer; } NvnTextureView;
static struct { struct { int ncolor; NvnTexture *color[8], *depth; bool has_cview[8], has_dview; NvnTextureView cview[8], dview; } rt; } st;
static VkFormat pass_color[8], pass_depth, pass_stencil;
static VkSampleCountFlagBits pass_samples = VK_SAMPLE_COUNT_1_BIT;
static uint64_t vk_frame_counter(void) { return 7; }
/*SOURCE*/
}
int main(void) {
    TexBackend face = {256, 256, 9, 6, VK_FORMAT_R16G16B16A16_SFLOAT}, depth = {1024, 512, 1, 1, VK_FORMAT_D32_SFLOAT};
    NvnTexture cube = {&face}, shadow = {&depth}, gone = {0};
    VkRenderingAttachmentInfo ca[2] = {{.imageView = (VkImageView)(uintptr_t)1, .loadOp = VK_ATTACHMENT_LOAD_OP_CLEAR}},
                              da = {.imageView = (VkImageView)(uintptr_t)2, .loadOp = VK_ATTACHMENT_LOAD_OP_LOAD};
    VkRenderingInfo ri = {.renderArea = {{0, 0}, {128, 64}}, .colorAttachmentCount = 2, .pColorAttachments = ca, .pDepthAttachment = &da};
    st.rt.ncolor = 2, st.rt.color[0] = &cube, st.rt.color[1] = &gone, st.rt.depth = &shadow;
    st.rt.has_cview[0] = true, st.rt.cview[0] = (NvnTextureView){.setmask = 3, .base_level = 1, .min_layer = 4};
    pass_color[0] = VK_FORMAT_R16G16B16A16_SFLOAT, pass_depth = VK_FORMAT_D32_SFLOAT;
    mk8_pass_report();  // (no pass: nothing to say)
    mk8_pass_starting = &ri;
    mk8_pass_report();
    fflush(stderr);
    assert(mk8_trace_passes());
    mk8_pass_kind(&ri), mk8_pass_kind(&ri);  // each kind once
    ri.renderArea.extent.width = 64;
    mk8_pass_kind(&ri);
    return 0;
}
'''


class PassReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as folder:
            runtime = prepare_host_sources(ROOT/'upstream/smm2recomp/recomp', Path(folder)/'host')
            cls.executor = (runtime/'nvn/vulkan/exec.c').read_text(encoding='utf-8')
            cls.dispatch = (runtime/'dispatch.c').read_text(encoding='utf-8')

    def test_the_crash_report_asks_for_the_pass(self):
        self.assertIn(pass_report.BEGIN_NEW, self.executor)
        self.assertIn(pass_report.REPORT_NEW, self.dispatch)
        self.assertEqual(self.executor.count('    vkCmdBeginRendering(cb, &ri);\n    mk8_pass_starting = NULL;\n'), 1)
        with tempfile.TemporaryDirectory() as folder:
            runtime = Path(folder)
            (runtime/'nvn/vulkan').mkdir(parents=True)
            (runtime/'nvn/vulkan/exec.c').write_text('int x;\n', encoding='utf-8')
            with self.assertRaises(ValueError):
                pass_report.prepare(runtime)

    @unittest.skipUnless(DEFAULT_COMPILER.is_file() and has_native_package('vulkan', 'include/vulkan/vulkan.h'),
                         'Native compiler and Vulkan headers required')
    def test_the_pass_is_described(self):
        source = pass_report.FUNCTION_NEW.replace(pass_report.FUNCTION, 'static void unused(void) {\n')
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            (out/'report.c').write_text(HARNESS.replace('/*SOURCE*/', source), encoding='utf-8')
            exe = out/'report.exe'
            done = subprocess.run([*map(str, cflags()), '-O1', '-w', '-UNDEBUG', '-I'+str(dep_include()), str(out/'report.c'),
                                   '-o', str(exe)], env=compiler_env(), capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr[-3000:])
            done = subprocess.run([str(exe)], env={**compiler_env(), 'MK8_TRACE_PASSES': '1'}, capture_output=True, text=True,
                                  timeout=30)
        self.assertEqual(done.returncode, 0, done.stderr)
        text = ('2 color, area 128x64, samples 1; c0 256x256 format 97 (pass 97) level 1 of 9 layer 4 of 6 load 1; c1 none; '
                'd0 1024x512 format 126 (pass 126) level 0 of 1 layer 0 of 1 load 0')
        self.assertEqual(done.stderr.splitlines(), ['    in vkCmdBeginRendering: ' + text])
        self.assertEqual(done.stdout.splitlines(), [f'[mk8:pass] frame 7 kind 1: {text}',
                                                    f'[mk8:pass] frame 7 kind 2: {text.replace("128x64", "64x64")}'])


if __name__ == '__main__':
    unittest.main()
