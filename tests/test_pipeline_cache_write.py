"""Exercise the prepared pipeline cache reader and writer against real files."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'toolchain'))
from host import prepare_host_sources
from native import DEFAULT_COMPILER, cflags, compiler_env, dep_include

HARNESS = r'''
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#define VK_NO_PROTOTYPES
#include <vulkan/vulkan.h>
#ifdef _WIN32
#include <windows.h>
#include <direct.h>
#define mkdir(path, mode) _mkdir(path)
#else
#include <unistd.h>
#endif
#define LOG(...) ((void)0)
static struct { int dev, pcache; VkPhysicalDeviceProperties props; } g_vk;
static int fault;
static size_t test_read(void *p, size_t size, size_t n, FILE *f) {
    if (!p && size && n) exit(30);
    return fread(p, size, fault == 6 && n ? n - 1 : n, f);
}
#define malloc(n) (fault == 4 ? NULL : malloc(n))
#define ftell(f) (fault == 5 ? -1L : ftell(f))
#define fseek(f, off, origin) (fault == 7 ? -1 : fseek(f, off, origin))
#define fread test_read
static size_t load_cache(void) {
    #include "reader.inc"
    if ((sz == 0) != (data == NULL)) exit(31);
    free(data);
    return sz;
}
#undef fread
#undef fseek
#undef ftell
#undef malloc

static int vkGetPipelineCacheData(int dev, int cache, size_t *n, void *p) {
    (void)dev; (void)cache;
    if (!p) { *n = 4; return 0; }
    memcpy(p, "new!", 4);
    return fault == 1 ? 5 : 0; // incomplete snapshot must not replace the old file
}
static size_t test_write(const void *p, size_t s, size_t n, FILE *f) {
    return fwrite(p, s, fault == 2 ? n - 1 : n, f);
}
static int test_close(FILE *f) {
    int result = fclose(f);
    return fault == 3 ? EOF : result;
}
#define fwrite test_write
#define fclose test_close
#include "writer.inc"
#undef fwrite
#undef fclose
static bool contents(const char *expected) {
    char buf[5] = {0}; FILE *f = fopen("cache/vk_pipelines.bin", "rb");
    if (!f) return false;
    size_t n = fread(buf, 1, sizeof buf, f); fclose(f);
    return n == 4 && !memcmp(buf, expected, 4);
}
int main(void) {
    mkdir("cache", 0755);
    FILE *f = fopen("cache/vk_pipelines.bin", "wb");
    if (!f) return 1;
    fwrite("old!", 1, 4, f); fclose(f);
    for (fault = 1; fault <= 3; fault++) {
        if (vk_pipeline_cache_save_locked() || !contents("old!")) return 10 + fault;
    }
    fault = 0;
#ifdef _WIN32
    HANDLE locked = CreateFileA("cache/vk_pipelines.bin", GENERIC_READ, FILE_SHARE_READ,
                                NULL, OPEN_EXISTING, 0, NULL);
    if (locked == INVALID_HANDLE_VALUE) return 20;
#else
    // POSIX rename() replaces even a read-only destination and has no mandatory handle sharing: deny writes on
    // the directory instead, which also blocks the temp file the save writes before renaming.
    if (chmod("cache", 0555)) return 20;
#endif
    bool ok = vk_pipeline_cache_save_locked();
#ifdef _WIN32
    CloseHandle(locked);
#else
    chmod("cache", 0755);
#endif
    if (ok || !contents("old!")) return 21;
    if (!vk_pipeline_cache_save_locked() || !contents("new!")) return 22;
    VkPipelineCacheHeaderVersionOne header = {
        .headerSize = sizeof header, .headerVersion = VK_PIPELINE_CACHE_HEADER_VERSION_ONE,
        .vendorID = 1, .deviceID = 2, .pipelineCacheUUID = {3}
    };
    g_vk.props.vendorID = 1;
    g_vk.props.deviceID = 2;
    g_vk.props.pipelineCacheUUID[0] = 3;
    if (load_cache()) return 23;  // Only four bytes.
    f = fopen("cache/vk_pipelines.bin", "wb");
    if (!f || fwrite(&header, sizeof header, 1, f) != 1 || fclose(f)) return 24;
    if (load_cache() != sizeof header) return 25;
    for (fault = 4; fault <= 7; fault++)
        if (load_cache()) return 26;
    fault = 0;
    g_vk.props.deviceID++;
    if (load_cache()) return 27;
    g_vk.props.deviceID--;
    g_vk.props.pipelineCacheUUID[0]++;
    if (load_cache()) return 28;
    return 0;
}
'''


class PipelineCacheWriteTests(unittest.TestCase):
    @unittest.skipUnless(DEFAULT_COMPILER.is_file(), 'Native compiler required')
    def test_cache_recovery_on_read_and_write_failures(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            runtime = prepare_host_sources(ROOT / 'upstream/smm2recomp/recomp', out / 'host')
            text = (runtime / 'nvn/vulkan/device.c').read_text(encoding='utf-8')
            start = text.index('    size_t sz = 0;', text.index('// pipeline cache: cache/vk_pipelines.bin'))
            end = text.index('    VkPipelineCacheCreateInfo pc', start)
            (out / 'reader.inc').write_text(text[start:end], encoding='utf-8')
            start = text.index('static bool vk_pipeline_cache_save_locked(void) {')
            end = text.index('\n}', start) + 2
            (out / 'writer.inc').write_text(text[start:end], encoding='utf-8')
            (out / 'test.c').write_text(HARNESS, encoding='utf-8')
            exe = out / 'test.exe'
            built = subprocess.run([*cflags(), '-I'+str(dep_include()),
                                    '-O1', out / 'test.c', '-o', exe],
                                   capture_output=True, text=True, env=compiler_env())
            self.assertEqual(built.returncode, 0, built.stderr)
            run = subprocess.run([exe], cwd=out, capture_output=True, text=True, timeout=30)
            self.assertEqual(run.returncode, 0, run.stderr)


if __name__ == '__main__':
    unittest.main()
