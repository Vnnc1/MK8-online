"""Check storage descriptor limits and zero-uniform reuse in the prepared renderer."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'toolchain'))
from host import prepare_host_sources
from native import DEFAULT_COMPILER, TARGET_FLAGS, WINDOWS, cc, compiler_env, dep_include


class DescriptorSetTests(unittest.TestCase):
    @unittest.skipUnless(DEFAULT_COMPILER.is_file(), 'Native compiler required')
    def test_heap_descriptor_respects_device_limit_without_shrinking_import(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            runtime = prepare_host_sources(ROOT / 'upstream/smm2recomp/recomp', output / 'host')
            text = (runtime / 'nvn/vulkan/exec.c').read_text(encoding='utf-8')
            start = text.index('static VkDescriptorBufferInfo gmem_desc(void) {')
            descriptor = text[start:text.index('\n}\n', start) + 3]
            source = output / 'heap.c'
            source.write_text(r'''
#include <assert.h>
#include <vulkan/vulkan.h>
static struct { VkPhysicalDeviceProperties props; int bda; } g_vk;
static VkBuffer gmem_buf = (VkBuffer)1;
static uint64_t gmem_addr, gmem_size = 1u << 30;
static VkDescriptorBufferInfo gmem_info(void) {
    return (VkDescriptorBufferInfo){gmem_buf, 0, gmem_size};
}
typedef struct { VkBuffer buf; VkDeviceSize off; } VkSpan;
static VkSpan vk_transient_copy(const uint32_t *ab, size_t size, int align) {
    assert(size == 16 && ab[2] == (1u << 30) && ab[3] == 0);
    return (VkSpan){(VkBuffer)2, 256};
}
''' + descriptor + r'''
int main(void) {
    // The Intel device reports a limit four bytes below the 1 GiB import.
    g_vk.props.limits.maxStorageBufferRange = (1u << 30) - 4;
    VkDescriptorBufferInfo view = gmem_desc();
    assert(view.range == (1u << 30) - 4 && view.buffer == gmem_buf && view.offset == 0);
    assert(gmem_size == (1u << 30));
    g_vk.bda = 1;
    assert(gmem_desc().range == 16);
    g_vk.bda = 0;
    gmem_size = 4096;
    assert(gmem_desc().range == 4096);
}
''', encoding='utf-8')
            executable = output / ('heap.exe' if WINDOWS else 'heap')
            subprocess.run([*cc(), *TARGET_FLAGS, '-I'+str(dep_include()), '-O2', '-UNDEBUG', source, '-o', executable],
                           env=compiler_env(), check=True)
            subprocess.run([executable], env=compiler_env(), check=True, timeout=15)

    @unittest.skipUnless(DEFAULT_COMPILER.is_file(), 'Native compiler required')
    def test_zero_uniforms_grow_and_survive_only_their_submission(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            runtime = prepare_host_sources(ROOT / 'upstream/smm2recomp/recomp', output / 'host')
            text = (runtime / 'nvn/vulkan/exec.c').read_text(encoding='utf-8')
            start = text.index('uint64_t mk8_zero_uniform_seq')  # (thread_local_statics.py may make it _Thread_local)
            start = text.rindex('\n', 0, start) + 1
            cache = text[start:text.index('// Constant buffer k of a stage', start)]
            self.assertIn('if (size <= base) return ubo_span(mk8_zero_uniform(size), size);', text)
            self.assertIn('if (!r.addr) return ubo_span(mk8_zero_uniform(size), size);', text)
            self.assertIn('    mk8_zero_uniform_seq = 0;', text)
            stage_start = text.index('static VkDescriptorSet stage_set(')
            stage = text[stage_start:text.index('\n}\n', stage_start)]
            # MK8 merge adaptation: descriptor_scan.py partitions the late bindings
            # (scan_n2) instead of descriptor_sets.py's late[] collection.
            self.assertEqual(stage.count('j < p->scan_n2[sset]'), 1)
            self.assertLess(stage.index('texture_info('), stage.index('j < p->scan_n2[sset]'))
            source = output / 'zero_uniform.c'
            source.write_text(r'''
#include <assert.h>
#include <stdint.h>

typedef struct { uint64_t offset; } VkSpan;
static int prof = 1;
static uint64_t seq = 1, copies;
static uint64_t mk8_zero_uniform_calls, mk8_zero_uniform_hits;
static uint64_t vk_pending_seq(void) { return seq; }
static VkSpan vk_transient_copy(const void *data, uint64_t size, uint64_t align) {
    const uint8_t *p = data;
    assert(align == 256);
    for (uint64_t i = 0; i < size; i++) assert(p[i] == 0);
    return (VkSpan){++copies};
}
''' + cache + r'''
int main(void) {
    assert(mk8_zero_uniform(256).offset == 1);
    assert(mk8_zero_uniform(16).offset == 1);
    assert(mk8_zero_uniform(512).offset == 2);
    assert(mk8_zero_uniform(256).offset == 2);
    seq += 32;
    assert(mk8_zero_uniform(128).offset == 3);
    mk8_zero_uniform_seq = 0;  // Executor reset after the guest reboots.
    assert(mk8_zero_uniform(128).offset == 4);
    assert(mk8_zero_uniform_calls == 6 && mk8_zero_uniform_hits == 2);
}
''', encoding='utf-8')
            executable = output / ('zero_uniform.exe' if WINDOWS else 'zero_uniform')
            subprocess.run([*cc(), *TARGET_FLAGS, '-O2', '-UNDEBUG', source, '-o', executable],
                           env=compiler_env(), check=True)
            subprocess.run([executable], env=compiler_env(), check=True, timeout=15)
