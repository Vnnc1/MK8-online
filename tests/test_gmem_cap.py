"""The heap-import cap bounds what MK8_GMEM_MB imports (toolchain/gmem_cap.py).

prepare_host_sources applies the patch; mk8_gmem_cap is extracted and compiled in a native harness, then run with
different environments so the static caching inside the function is exercised exactly as in the runtime.
"""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'toolchain'))
from host import prepare_host_sources
from native import DEFAULT_COMPILER, cc, compiler_env
import env_cache
import gmem_cap
import gmem_map

HARNESS = r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
/*CAP*/
int main(int argc, char **argv) {
    if (argc != 2) return 2;
    uint64_t size = (uint64_t)atoll(argv[1]) << 20;
    printf("%llu\n", (unsigned long long)(mk8_gmem_cap(size) >> 20));
    return 0;
}
'''


class GmemCapTests(unittest.TestCase):
    @unittest.skipUnless(DEFAULT_COMPILER.is_file(), 'Native C compiler required')
    def test_radv_navi10_heap_default_and_overrides(self):
        harness = r'''
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>
#define LOG(...) ((void)0)
int main(int argc, char **argv) {
    struct { bool host_import, bda; struct { unsigned vendorID, deviceID; const char *deviceName; } props; }
        g_vk = {true, false, {0x1002, strtoul(argv[1], NULL, 16), argv[2]}};
    struct { bool bufferDeviceAddress; } have12 = {true};
    struct { struct { bool shaderInt64; } features; } have = {{true}};
    bool low_vram = argc > 3, maxwell_gmem_no_import, maxwell_glsl_gmap_gfx;
#undef __linux__
/*PLATFORM*/
/*POLICY*/
    return maxwell_gmem_no_import;
}
'''
        with tempfile.TemporaryDirectory() as folder:
            source, exe = Path(folder)/'heap.c', Path(folder)/'heap.exe'
            env = {k: v for k, v in os.environ.items() if not k.startswith(('MK8_GMEM_', 'LARECOMP_VK_NO_'))}
            for linux in (False, True):
                text = harness.replace('/*PLATFORM*/', '#define __linux__ 1' if linux else '')
                source.write_text(text.replace('/*POLICY*/', gmem_map.BDA_NEW + gmem_map.DEVICE_NEW), encoding='utf-8')
                subprocess.run([*cc(), source, '-o', exe], env=compiler_env(), check=True)

                def disabled(device='731f', name='AMD Radeon RX 5700 XT (RADV NAVI10)', low=False, **overrides):
                    return subprocess.run([exe, device, name] + (['low'] if low else []),
                                          env=dict(env, **overrides), timeout=10).returncode

                self.assertEqual(disabled(), int(linux))
                self.assertEqual(disabled(name='AMD Radeon RX 5700 XT'), 0)
                self.assertEqual(disabled(device='7550'), 0)
                self.assertEqual(disabled(MK8_GMEM_MB='1024'), 0)
                self.assertEqual(disabled(MK8_GMEM_MAP='0'), 0)
                self.assertEqual(disabled(MK8_GMEM_MAP='1'), 0)
                self.assertEqual(disabled(low=True, MK8_GMEM_MB='1024'), 1)
                self.assertEqual(disabled(LARECOMP_VK_NO_GMEM='1', MK8_GMEM_MAP='0'), 1)

    def test_boundaries_are_checked(self):
        with tempfile.TemporaryDirectory() as folder:
            vulkan = Path(folder)/'nvn/vulkan'
            vulkan.mkdir(parents=True)
            (vulkan/'exec.c').write_text('int x;\n', encoding='utf-8')
            with self.assertRaises(ValueError):
                gmem_cap.prepare(Path(folder))

    @unittest.skipUnless(DEFAULT_COMPILER.is_file(), 'Native C compiler required')
    def test_cap_follows_the_environment(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            runtime = prepare_host_sources(ROOT/'upstream/smm2recomp/recomp', out/'host')
            device = env_cache.plain((runtime/'nvn/vulkan/device.c').read_text(encoding='utf-8'))
            self.assertEqual(device.count(gmem_map.BDA_NEW), 1)
            self.assertEqual(device.count(gmem_map.DEVICE_NEW), 1)
            text = (runtime/'nvn/vulkan/exec.c').read_text(encoding='utf-8')
            self.assertEqual(text.count('static uint64_t mk8_gmem_cap'), 1)
            self.assertEqual(text.count('gmem_want'), 3)  # (definition, import, gmem_info)
            start = text.index('static uint64_t mk8_gmem_cap')
            end = text.index('\n}\n', start) + 3
            harness = out/'harness.c'
            harness.write_text(HARNESS.replace('/*CAP*/', text[start:end]), encoding='utf-8')
            exe = out/'harness.exe'
            subprocess.run([*cc(), '-std=gnu11', '-O1', harness, '-o', exe], check=True, env=compiler_env())

            def cap_of(size_mb, cap_env=None):
                env = dict(os.environ)
                env.pop('MK8_GMEM_MB', None)
                if cap_env is not None:
                    env['MK8_GMEM_MB'] = str(cap_env)
                result = subprocess.run([str(exe), str(size_mb)], capture_output=True, text=True, timeout=60, env=env)
                self.assertEqual(result.returncode, 0, result.stderr)
                return int(result.stdout.strip())

            self.assertEqual(cap_of(3100), gmem_cap.DEFAULT_MB)
            self.assertEqual(cap_of(100), 100)
            self.assertEqual(cap_of(3100, 512), 512)
            self.assertEqual(cap_of(3100, 0), 3100)   # (0: the whole heap, the previous behaviour)
            self.assertEqual(cap_of(100, 1024), 100)
            self.assertEqual(cap_of(3100, 1024), 1024)


if __name__ == '__main__':
    unittest.main()
