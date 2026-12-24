"""Compatibilidade do esquema do launcher com o leitor e os bindings nativos."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "toolchain"))
from native import DEFAULT_COMPILER, cflags, compiler_env, sdl3_flags
from host import prepare_host_sources

HARNESS = r'''
#include <stdio.h>
#include <stdlib.h>
#include <fcntl.h>
#include "settings.h"
#include "input_bind.h"
const char *const g_tunic_colours[N_TUNIC_COLOURS] = {0};
const char *const g_heart_colours[N_HEART_COLOURS] = {0};
void rt_log(const char *fmt, ...) { (void)fmt; }
int input_pad_family(void) { return 0; }
int main(void) {
#ifdef _WIN32
    _fmode = _O_BINARY;  /* same file mode as the real runtime's Windows platform startup */
#endif
    settings_load();
    printf("%.2f %d %d %d %d %d %d %d\n", g_settings.volume, g_settings.res_mode,
           g_settings.fullscreen, g_settings.show_fps, g_settings.language,
           g_settings.upscaler, g_settings.antialias, g_settings.frame_gen);
    printf("%d %d %d %d %d %d %d %d %d\n", g_settings.aspect, g_settings.theme,
           g_settings.reverb, g_settings.movie_audio, g_settings.mute_in_background,
           g_settings.skip_intro, g_settings.show_memory, g_settings.ahead_fast,
           g_settings.prompts);
    printf("camera_distance=%d\n", mk8_settings_camera_distance());
    printf("language=%s\n", settings_language());
    printf("dualsense_hd=%d\n", g_settings.dualsense_hd);
    printf("rumble_intensity=%d\n", mk8_rumble_slider_percent());
    // Use the same dimensions passed to SDL_CreateWindow by the prepared host.
    #include "window_size.inc"
    printf("window=%dx%d\n", win_w, win_h);
    bind_settings_save(stdout);
    settings_save();
    return 0;
}
'''


@unittest.skipUnless(DEFAULT_COMPILER.is_file(), "Compilador nativo necessário")
class RuntimeSettingsTests(unittest.TestCase):
    def test_shared_ini_values_and_remapping_are_loaded_by_the_runtime(self):
        tools = Path(os.environ.get("MK8_NATIVE_TOOLS", ROOT / "local/native-tools"))
        base = ROOT / "upstream/smm2recomp/recomp/runtime"
        deps = tools / "deps/packages/ucrt64"
        schema = json.loads((ROOT / "apps/launcher/game-settings.json").read_text(encoding="utf-8"))
        defaults = {f["key"]: f["default"] for g in schema["groups"] for f in g["fields"]}
        with tempfile.TemporaryDirectory(prefix="mk8-settings-native-") as temporary:
            folder = Path(temporary)
            base = prepare_host_sources(base.parent, folder / 'prepared')
            device = (base/'nvn/vulkan/device.c').read_text(encoding='utf-8')
            start = device.index('    int win_w =', device.index('void ui_window_init(void) {'))
            (folder/'window_size.inc').write_text(device[start:device.index('    SDL_WindowFlags wflags', start)])
            harness = folder / "main.c"
            harness.write_text(HARNESS)
            settings = base / "settings.c"
            if os.name == "nt":
                # Exercise the real Auto path without changing the user's display language.
                settings = folder / "test_locale.c"
                settings.write_text('''#include <windows.h>
#include <stdlib.h>
#define GetUserDefaultUILanguage() ((LANGID)strtoul(getenv("TEST_UI_LANG"), NULL, 0))
#include "settings.c"
''')
            exe = folder / "settings.exe"
            result = subprocess.run([*cflags(), "-O1",
                "-I" + str(base), "-I" + str(deps / "include"), harness, settings,
                base / "hle/bindings.c", *sdl3_flags(), "-o", exe],
                capture_output=True, env=compiler_env())
            self.assertEqual(result.returncode, 0, result.stderr.decode(errors="replace"))
            env = dict(os.environ, LARECOMP_SETTINGS=str(folder / "mk8d.ini"), TEST_UI_LANG="0x0409",
                       PATH=str(deps / "bin") + os.pathsep + os.environ.get("PATH", ""))
            env.pop("LARECOMP_WINDOW", None)
            env.pop("LARECOMP_HIDDEN", None)
            def run(values, newline='\r\n'):
                (folder / "mk8d.ini").write_bytes("".join(f"{k} = {v}{newline}" for k,v in values.items()).encode('utf-8'))
                result = subprocess.run([exe], capture_output=True, text=True, env=env, timeout=20)
                self.assertEqual(result.returncode, 0, result.stderr)
                return result.stdout
            baseline = run(defaults)
            self.assertEqual(baseline, run({}))
            self.assertEqual(baseline.splitlines()[0], "1.00 0 0 0 0 2 0 0")
            self.assertNotIn("bind_", baseline)
            self.assertIn("window=1280x720\n", baseline)
            sizes = next(f["options"] for group in schema["groups"] for f in group["fields"]
                         if f["key"] == "window_scale")
            for scale, label in sizes:
                with self.subTest(window_scale=scale):
                    width, height = ((n * int(scale) + 50) // 100 for n in (1280, 720))
                    self.assertEqual(label, f"{scale}% ({width}×{height})")
                    self.assertIn(f"window={width}x{height}\n", run({"window_scale": scale, "resolution": "3"}))
            self.assertIn("window=960x540\n", run({"window_scale": "75 \t"}))
            for invalid in ("0", "70", "075", "75junk", "-1", "999999999999"):
                self.assertIn("window=1280x720\n", run({"window_scale": invalid}))
            env["LARECOMP_HIDDEN"] = "1"
            self.assertIn("window=1280x720\n", run({"window_scale": "50"}))
            env.pop("LARECOMP_HIDDEN")
            env["LARECOMP_WINDOW"] = "1920x1080"
            self.assertIn("window=1920x1080\n", run({"window_scale": "50"}))
            env.pop("LARECOMP_WINDOW")
            if os.name == "nt":
                for lang, expected in (("0x080a", "es-419"), ("0x0416", "pt"), ("0x0c04", "zh-TW"),
                                       ("0x0804", "zh-CN"), ("0x0415", "en-US"), ("0x0c0a", "es")):
                    env["TEST_UI_LANG"] = lang
                    self.assertIn(f"language={expected}\n", run({"language": "auto"}))
                    self.assertIn("language = auto", (folder / "mk8d.ini").read_text().splitlines())
            for code in ("es", "es-419", "pt"):
                with self.subTest(language=code):
                    self.assertIn(f"language={code}\n", run({"language": code}))
                    self.assertIn(f"language = {code}", (folder / "mk8d.ini").read_text().splitlines())
            self.assertIn("dualsense_hd=0\n", baseline)
            for raw, expected in (("1", 1), ("1 \t", 1), ("0", 0), ("11", 0), ("1x", 0), ("", 0)):
                with self.subTest(dualsense_hd=raw):
                    self.assertIn(f"dualsense_hd={expected}\n", run({"dualsense_hd": raw}))
                    self.assertIn(f"dualsense_hd = {expected}", (folder/"mk8d.ini").read_text().splitlines())
            self.assertIn("rumble_intensity=25\n", baseline)  # (MK8_RUMBLE_DEFAULT since 0.7.0)
            env.pop('MK8_RENHDRUM_DLL', None)
            env.pop('MK8_RENHDRUM_FAILED', None)
            self.assertIn("rumble_intensity=25\n", run({"dualsense_hd":"1"}))
            # The higher DualSense HD default needs the verified RenHDrum download (dualsense_usb.c is Windows-only).
            from native import WINDOWS
            if WINDOWS:
                env["MK8_RENHDRUM_DLL"] = str(folder / "renhdrum.dll")
                for hd, level in (("1", 50), ("0", 25)):
                    self.assertIn(f"rumble_intensity={level}\n", run({"dualsense_hd": hd}))
                    saved = (folder / "mk8d.ini").read_text()
                    self.assertNotIn("rumble_intensity =", saved)
                    self.assertNotIn("controller_vibration =", saved)
            for values, expected in (
                ({"dualsense_hd": "1", "rumble_intensity": "25"}, 25),
                ({"dualsense_hd": "1", "rumble_intensity": "37"}, 37),
                ({"dualsense_hd": "1", "controller_vibration": "0"}, 0),
                ({"controller_vibration": "0 \t"}, 0),
                ({"controller_vibration": "1"}, 100),
                ({"controller_vibration": "0junk"}, 100),
                ({"controller_vibration": "0", "rumble_intensity": "37"}, 37),
                ({"rumble_intensity": "00037", "controller_vibration": "0"}, 37),
                ({"rumble_intensity": "0", "controller_vibration": "1"}, 0),
                ({"controller_vibration": "0", "rumble_intensity": "101"}, 0),
                ({"rumble_intensity": "-1"}, 25),
                ({"rumble_intensity": "+35"}, 25),
            ):
                with self.subTest(values=values):
                    self.assertIn(f"rumble_intensity={expected}\n", run(values))
                    saved = (folder / "mk8d.ini").read_text().splitlines()
                    self.assertIn(f"rumble_intensity = {expected}", saved)
                    self.assertIn(f"controller_vibration = {int(expected != 0)}", saved)
            for value, expected in (("75", 75), ("117", 117), ("150", 150), ("", 100), ("74", 100),
                                    ("151", 100), ("117x", 100), ("+117", 100), ("99.5", 100), ("999999999999", 100)):
                with self.subTest(camera_distance=value):
                    self.assertIn(f"camera_distance={expected}\n", run({"camera_distance": value}))
                    saved = (folder / "mk8d.ini").read_text().splitlines()
                    self.assertIn(f"camera_distance = {expected}", saved)
            for value, expected in (("unlocked", 0), ("original", 1), ("ultrawide", 2), ("unknown", 0)):
                with self.subTest(aspect=value):
                    output = run(dict(defaults, aspect=value))
                    self.assertEqual(int(output.splitlines()[1].split()[0]), expected)
            for mode, index in (("bilinear", 0), ("fsr1", 2), ("fsr3", 3), ("fsr4", 4), ("dlss", 5)):
                with self.subTest(upscaler=mode):
                    output = run(dict(defaults, upscaler=mode))
                    self.assertEqual(int(output.splitlines()[0].split()[5]), index)
                    written = (folder / "mk8d.ini").read_text().splitlines()
                    self.assertIn("upscaler = " + mode, written)
            changed = dict(defaults, volume="0.65", resolution="75%", fullscreen="1",
                           show_fps="1", language="fr", upscaler="bilinear", antialias="smaa",
                           frame_gen="120", bind_key_a="Space", bind_pad_a="south")
            output = run(changed)
            self.assertEqual(output.splitlines()[0], "0.65 10 1 1 4 0 1 1")
            self.assertIn("bind_key_a = Space", output)
            self.assertIn("bind_pad_a = south", output)
            self.assertEqual(output, run(changed, '\n'))
