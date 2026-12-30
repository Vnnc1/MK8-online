"""The Infinity tab against a fake Identity Provider and server directory: no real account, no outside service."""
import base64
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
import unittest
import urllib.parse
from unittest import mock
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DEVICE_KEY = "d.0a0a0a0a." + "1b" * 16
TOOLS = Path(os.environ.get("MK8_NATIVE_TOOLS") or ROOT / "local/native-tools")
LAUNCHER = os.environ.get("MK8_LAUNCHER_EXE", str(ROOT / "target/release/Launcher.exe"))
# Stands in for the game: says what it was told, then runs until the test ends it.
GAME = """
use std::{env, fs, path::Path, thread, time::Duration};
fn main() {
    let keys = ["RECOMP_NET_BACKEND", "RECOMP_INFINITY_SERVER", "RECOMP_INFINITY_NAME", "RECOMP_NET_TLS_CA",
        "RECOMP_NET_ID_TOKEN_FILE", "RECOMP_INFINITY_FRIENDS", "RECOMP_INFINITY_SHOWN",
        "RECOMP_INFINITY_STATUS", "RECOMP_INFINITY_RACE", "SteamAppId", "SteamGameId",
        "ENABLE_VK_LAYER_VALVE_steam_fossilize_1", "DISABLE_VK_LAYER_VALVE_steam_fossilize_1",
        "MK8_STEAM_INPUT", "LARECOMP_LAN_RELAY", "LARECOMP_LAN_ROOM", "LARECOMP_LAN_SLOT",
        "MK8_ONLINE_PROMPT", "MK8_ONLINE_REQUEST", "MK8_ONLINE_REPLY"];
    let told: Vec<_> = keys.iter().map(|k| env::var(k).unwrap_or_default()).collect();
    let content = ["MK8_ROMFS_OVERLAY", "RECOMP_MOD_DIR", "LARECOMP_SAVE_DIR", "MK8_AUTO_LAN", "MK8_CUPS_EXTRA", "MK8_CTGP_VOTE", "MK8_CTGP_FRIENDS"];
    let overrides = ["MK8_CUPS_RELOCATE", "MK8_CUPS_PREVIEW"];
    fs::write("cup-overrides.txt", overrides.map(|k| u8::from(env::var_os(k).is_some()))).unwrap();
    fs::write("content.txt", content.map(|k| env::var(k).unwrap_or_default()).join("\n")).unwrap();
    fs::write("told.tmp", told.join("\n")).unwrap();
    fs::rename("told.tmp", "told.txt").unwrap();
    while !Path::new("finish").exists() { thread::sleep(Duration::from_millis(50)); }
}
"""


class FakeInfinity(ThreadingHTTPServer):
    def __init__(self):
        super().__init__(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server_port}"
        self.calls = []
        self.sign_in = {"state": "waiting"}
        self.presence = None  # (code): what refuses the account
        self.signed_in = False  # one sign-in at a time, as the Identity Provider takes
        self.taken = {"Taken"}
        self.servers = []
        self.line = 0  # players ahead
        self.seats = 0
        self.seat = None  # the id of the seat the server knows
        self.refused = None
        self.friends = []
        self.shown = []  # what the friends on the server show
        self.rooms = None  # the rooms the server lists; an older one does not
        self.ends = False  # the sign-in is over
        self.delay = None
        self.refreshes = []
        self.received = threading.Event()
        self.reply = threading.Event()
        self.lobby = {"lobbyEndpoint": "127.0.0.1:44300", "lobbyCa": "a certificate"}

    def view(self):
        seat = {"sessionId": self.seat, "nextPollMs": 1000, "state": "queued" if self.line else "seated"}
        return dict(seat, position=self.line) if self.line else dict(seat, ticket={"token": f"ticket.{self.seat}"})

    def called(self, path):
        return [body for seen, body in self.calls if seen == path]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def answer(self, status, body=None):
        if self.path == self.server.delay:
            self.server.received.set()
            self.server.reply.wait(8)
        data = b"" if body is None else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def refuse(self, status, code):
        self.answer(status, {"error": {"code": code, "message": code}})

    def do_GET(self):
        fake = self.server
        if self.path == "/api/me":
            return self.answer(200, {"username": "TestPilot"})
        if self.path == "/api/nex-token":
            return self.answer(200, {"nex_token": "local.ticket"})
        if self.path.startswith("/api/developers/network-config"):
            return self.answer(200, {"ca_pem": "test certificate"})
        if self.path == "/identity/v1/friends":
            if fake.ends:
                fake.ends, fake.signed_in = False, False  # the sign-in it ended is free again
                return self.refuse(401, "PRESENCE_NOT_FOUND")
            return self.answer(200, {"friends": fake.friends, "incoming": [], "outgoing": []})
        if self.path == "/seat/v1/status":
            return self.answer(200, fake.lobby)
        if self.path.startswith("/seat/v1/sessions/"):
            known = self.path.endswith(f"/{fake.seat}") and self.headers["Authorization"] == f"Bearer key{fake.seat}"
            return self.answer(200, fake.view()) if known else self.refuse(404, "SESSION_NOT_FOUND")
        if self.path.endswith("/listings"):
            fake.calls.append(("listings", None))
        self.answer(200, {"kind": "server", "items": fake.servers})

    def do_DELETE(self):
        self.server.calls.append(("DELETE " + self.path, self.headers["Authorization"]))
        if self.path == "/identity/v1/presence":
            self.server.signed_in = False
        self.answer(204)

    def do_PUT(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.calls.append(("PUT " + self.path, (self.headers["Authorization"], body)))
        if self.path.endswith("/presence"):
            return self.answer(200, {"friends": self.server.shown})
        if self.path.endswith("/game"):
            rooms = self.server.rooms
            return self.answer(404) if rooms is None else self.answer(200, {"known": True, "online": 3, "rooms": rooms})
        self.answer(204)

    def do_POST(self):
        fake = self.server
        if self.path == "/api/oauth/token":
            form = urllib.parse.parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode())
            if "refresh_token" in form:
                fake.refreshes.append(form["refresh_token"][0])
            return self.answer(200, {"access_token": "test", "refresh_token": f"local{len(fake.refreshes)}"})
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        path = self.path.removeprefix("/identity/v1/")
        fake.calls.append((path, body))
        if path == "tokens":
            self.answer(200, {"token": "for " + body["aud"]})
        elif path == "/seat/v1/sessions":
            if fake.refused:
                return self.refuse(503, fake.refused)
            fake.seats += 1
            fake.seat = f"seat{fake.seats}"
            self.answer(201, dict(fake.view(), sessionKey="key" + fake.seat))
        elif path == "discord/oauth/begin":
            self.answer(200, {"code": "ABCD2345", "shownCode": "ABCD-2345", "url": fake.url + "/d/ABCD2345",
                              "pollToken": "0f" * 16, "expiresIn": 600, "interval": 1})
        elif path == "discord/oauth/poll":
            self.answer(200, fake.sign_in)
        elif path == "discord/oauth/finish":
            if body["name"] in fake.taken:
                self.refuse(409, "NAME_REGISTERED")
            else:
                self.answer(200, {"state": "done", "name": body["name"], "pin": "012345", "created": True})
        elif path == "presence":
            if fake.presence:
                self.refuse(403, fake.presence)
            elif fake.signed_in:
                self.refuse(409, "NAME_TAKEN")
            else:
                fake.signed_in = True
                self.answer(200, {"token": "session", "name": body["name"], "privacyAccepted": True,
                                  "privacyEnforced": False, "privacyVersion": "v1"})
        else:
            self.refuse(404, "NOT_FOUND")


class InfinityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="mk8-infinity-ui-")
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.fake = FakeInfinity()
        threading.Thread(target=self.fake.serve_forever, daemon=True).start()
        self.addCleanup(self.fake.server_close)
        self.addCleanup(self.fake.shutdown)

    def launcher(self, name="a", online=True):
        """A launcher of its own, with the account store shared by all of this test, on its Online page."""
        folder = self.folder / name
        folder.mkdir(exist_ok=True)
        (folder / "steam-integration.json").write_text("false")
        env = dict(os.environ)
        env.update(MK8_INFINITY_ACCOUNTS=self.fake.url, MK8_INFINITY_DIRECTORY=self.fake.url,
                   MK8_RUSTENDO_API=self.fake.url,
                   MK8_INFINITY_STORE=str(self.folder / "store"),
                   # Keep the default service independent of real server latency.
                   MK8_LATENCY_INFINITY="127.0.0.1:9", MK8_LATENCY_RUSTENDO="127.0.0.1:9",
                   # What a Steam room leaves in the launcher.
                   SteamAppId="480", SteamGameId="480", ENABLE_VK_LAYER_VALVE_steam_fossilize_1="1")
        (folder / "launcher.json").unlink(missing_ok=True)
        process = self.process = subprocess.Popen(
            [LAUNCHER, "--headless", "--data-dir", str(folder)], env=env,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        self.addCleanup(process.wait, timeout=10)
        self.addCleanup(process.terminate)
        deadline = time.monotonic() + 15
        while not (folder / "launcher.json").exists():
            self.assertIsNone(process.poll())
            self.assertLess(time.monotonic(), deadline)
            time.sleep(0.05)
        self.url = json.loads((folder / "launcher.json").read_text())["url"]
        page = self.browser.new_page(locale="en-US")
        # Physical controllers must not switch provider tabs during account tests.
        page.add_init_script("navigator.getGamepads = () => []")
        self.addCleanup(page.close)
        page.goto(self.url)
        self.page = page
        if not online:
            return page
        page.locator('[data-tab="session"]').click()
        # Online opens on Steam: Infinity asks nothing of its services until it is chosen.
        expect(page.locator("#online-steam")).to_have_attribute("aria-pressed", "true")
        page.locator("#online-infinity").click()
        return page

    def post(self, page, path, body):
        token = page.locator('meta[name="mk8-token"]').get_attribute("content")
        return page.request.post(self.url + path, headers={"X-MK8-Token": token}, data=json.dumps(body)).json()

    def test_a_new_player_signs_in_with_discord_and_picks_a_gamertag(self):
        self.fake.servers = [
            {"name": "Someone's", "endpoint": self.fake.url, "identity": self.fake.url, "players": 1, "capacity": 8},
            {"name": "Official", "endpoint": self.fake.url, "identity": self.fake.url, "players": 3, "capacity": 50, "official": True},
            {"name": "Other accounts", "endpoint": self.fake.url, "identity": "https://id.example.net", "players": 1, "capacity": 50},
        ]
        page = self.launcher()
        profile = page.locator("#infinity-profile")
        expect(page.locator("#online-infinity")).to_have_attribute("aria-pressed", "true")
        expect(page.locator("#online-steam")).to_be_visible()
        expect(profile).to_have_text("You are not signed in to Infinity.")
        expect(page.locator("#infinity-official-servers li")).to_have_text(["Official3/50Use this server"])
        expect(page.locator("#infinity-official-servers button")).to_be_disabled()
        community = page.locator("#infinity-community-servers li")
        expect(page.locator("#infinity-community summary")).to_have_text("Community servers (1)")
        expect(community).to_be_hidden()
        page.locator("#infinity-community summary").click()
        expect(community).to_be_visible()
        expect(community).to_have_text(["Someone's1/8Use this server"])
        page.wait_for_function("() => $('online-infinity').querySelector('img').naturalWidth > 0")

        page.locator("#infinity-login").click()
        expect(profile).to_have_text("Finish signing in in your browser. Code: ABCD-2345")
        expect(page.locator("#infinity-page")).to_have_attribute("href", self.fake.url + "/d/ABCD2345")
        self.fake.sign_in = {"state": "confirming"}
        expect(profile).to_have_text("Confirm in your browser that the code is ABCD-2345.")
        self.fake.sign_in = {"state": "choose", "suggested": "Taken", "discordName": "someone"}
        name = page.locator("#infinity-name")
        expect(name).to_have_value("Taken")
        page.locator("#infinity-create").click()
        expect(page.locator("#infinity-error")).to_have_text("This gamertag is already taken. Choose another.")
        self.assertFalse(self.post(page, "/api/infinity/name", {"name": "no spaces"})["ok"])
        name.fill("Kart_1")
        page.locator("#infinity-create").click()
        expect(profile).to_have_text("Playing as: Kart_1")
        expect(page.locator("#session")).to_be_visible()
        expect(page.locator("#infinity-official-servers li")).to_have_text(["Official3/50Selected server"])
        expect(page.locator("#infinity-error")).to_be_hidden()
        expect(page.locator("#infinity-login")).to_be_hidden()
        self.assertEqual(self.fake.called("presence"), [{"name": "Kart_1", "pin": "012345"}])
        self.assertEqual(self.fake.called("DELETE /identity/v1/presence"), ["Bearer session"])

        # The secret never reaches the page, and on Windows the file does not show it.
        state = page.evaluate("api('infinity/state')")
        self.assertNotIn("012345", json.dumps(state))
        if os.name == "nt":
            self.assertNotIn(b"Kart_1", (self.folder / "store/accounts.dat").read_bytes())

        # Another game of the same user has the account, and loses it when this one signs out.
        other = self.launcher("b")
        expect(other.locator("#infinity-profile")).to_have_text("Playing as: Kart_1")
        page.locator("#infinity-logout").click()
        expect(profile).to_have_text("You are not signed in to Infinity.")
        expect(other.locator("#infinity-profile")).to_have_text("You are not signed in to Infinity.")

    def test_leaving_the_discord_server_asks_to_sign_in_again(self):
        page = self.launcher()
        done = {"state": "done", "name": "Kart_1", "deviceKey": DEVICE_KEY, "created": False}
        self.fake.sign_in = done
        self.fake.presence = "DISCORD_REQUIRED"
        page.locator("#infinity-login").click()
        error = page.locator("#infinity-error")
        expect(error).to_have_text("To play online, be in the Infinity Discord server and accept the rules. "
                                   "Sign in with Discord again.")
        expect(page.locator("#infinity-profile")).to_have_text("Account: Kart_1")
        self.fake.presence = None
        page.locator("#infinity-login").click()
        expect(page.locator("#infinity-profile")).to_have_text("Playing as: Kart_1")
        expect(error).to_be_hidden()
        self.assertTrue(all("mode" not in body for body in self.fake.called("discord/oauth/begin")))

    def test_a_gamertag_with_a_pin_is_tied_to_discord(self):
        page = self.launcher()
        self.fake.sign_in = {"state": "choose", "suggested": "Kart_1"}
        self.fake.presence = "DISCORD_REQUIRED"
        page.locator("#infinity-login").click()
        page.locator("#infinity-create").click()
        expect(page.locator("#infinity-profile")).to_have_text("Account: Kart_1")
        self.fake.sign_in = {"state": "done", "name": "Kart_1", "linked": True}
        self.fake.presence = None
        page.locator("#infinity-login").click()
        expect(page.locator("#infinity-profile")).to_have_text("Playing as: Kart_1")
        link = self.fake.called("discord/oauth/begin")[-1]
        self.assertEqual((link["mode"], link["name"], link["pin"]), ("link", "Kart_1", "012345"))

    def test_refused_and_cancelled_sign_ins(self):
        page = self.launcher()
        error = page.locator("#infinity-error")
        self.fake.sign_in = {"state": "failed", "code": "DISCORD_TOO_NEW"}
        page.locator("#infinity-login").click()
        expect(error).to_have_text("Your Discord account must be at least 7 days old.")
        self.assertFalse((self.folder / "store/accounts.dat").exists())
        self.fake.sign_in = {"state": "waiting"}
        page.locator("#infinity-login").click()
        page.locator("#infinity-cancel").click()
        expect(page.locator("#infinity-profile")).to_have_text("You are not signed in to Infinity.")
        self.fake.sign_in = {"state": "done", "name": "Kart_1", "deviceKey": DEVICE_KEY}
        page.wait_for_timeout(2500)
        self.assertFalse((self.folder / "store/accounts.dat").exists())

    def restart(self, online=True):
        self.page.close()
        self.process.terminate()
        self.process.wait(timeout=10)
        return self.launcher(online=online)

    def rustendo_login(self, page):
        self.assertTrue(self.post(page, "/api/rustendo/login", {})["ok"])
        url = page.evaluate("api('rustendo/state')")["url"]
        self.assertTrue(url.startswith(self.fake.url + "/"))
        fields = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        callback = fields["redirect_uri"][0]
        self.assertEqual(callback, "http://127.0.0.1:47823/callback")
        self.assertTrue(page.request.get(callback, params={"code": "fixture", "state": fields["state"][0]}).ok)
        if not self.fake.delay:
            self.wait(lambda: page.evaluate("api('rustendo/state')")["signed_in"])

    def test_saved_account_stays_local_until_online_is_requested(self):
        self.fake.sign_in = {"state": "done", "name": "Kart_1", "deviceKey": DEVICE_KEY}
        page = self.launcher()
        page.locator("#infinity-login").click()
        self.wait(lambda: page.evaluate("api('infinity/state')")["verified"])
        self.fake.calls.clear()
        page = self.restart(online=False)
        page.locator('[data-tab="play"]').click()
        self.assertEqual(page.evaluate("api('infinity/brief')")["name"], "Kart_1")
        page.wait_for_timeout(2500)
        for path in ("presence", "listings", "tokens", "/seat/v1/sessions"):
            self.assertEqual(self.fake.called(path), [], path)
        page.locator('[data-tab="session"]').click()
        page.locator("#online-infinity").click()
        self.wait(lambda: self.fake.called("presence") and self.fake.called("listings"))

    def test_canceled_infinity_name_is_not_saved(self):
        self.fake.sign_in = {"state": "choose", "suggested": "Pilot"}
        self.fake.delay = "/identity/v1/discord/oauth/finish"
        page = self.launcher()
        page.locator("#infinity-login").click()
        expect(page.locator("#infinity-name")).to_have_value("Pilot")
        page.locator("#infinity-create").click()
        self.assertTrue(self.fake.received.wait(5))
        self.assertTrue(self.post(page, "/api/infinity/cancel", {})["ok"])
        self.fake.reply.set()
        page.wait_for_timeout(500)
        self.assertIsNone(self.restart().evaluate("api('infinity/state')")["name"])

    def test_canceled_rustendo_login_is_not_saved(self):
        self.fake.delay = "/api/me"
        page = self.launcher()
        self.rustendo_login(page)
        self.assertTrue(self.fake.received.wait(5))
        self.assertTrue(self.post(page, "/api/rustendo/cancel", {})["ok"])
        self.fake.reply.set()
        page.wait_for_timeout(500)
        self.assertFalse(self.restart().evaluate("api('rustendo/state')")["signed_in"])

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_logout_during_rustendo_refresh_survives_restart(self):
        page = self.launcher()
        self.assertTrue(self.post(page, "/api/mii/create", {"name": "Pilot", "color": 0, "gender": 0})["ok"])
        self.build(self.folder / "a", infinity=True)
        self.rustendo_login(page)
        self.fake.delay = "/api/oauth/token"
        self.assertTrue(self.post(page, "/api/rustendo/play", {})["ok"])
        self.assertTrue(self.fake.received.wait(5))
        self.assertTrue(self.post(page, "/api/rustendo/logout", {})["ok"])
        self.fake.reply.set()
        page.wait_for_timeout(500)
        self.assertFalse(self.restart().evaluate("api('rustendo/state')")["signed_in"])

    def build(self, folder, infinity=False):
        """A prepared game that is only the stand-in."""
        source, game = self.folder / "game.rs", self.folder / "game.exe"
        source.write_text(GAME)
        subprocess.run(["rustc", str(source), "-o", str(game)], check=True, capture_output=True)
        dummy = self.folder / "input"
        dummy.write_bytes(b"authored")
        record = lambda p: {"path": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size}
        files = {key: record(dummy) for key in ("npdm", "main", "sdk", "subsdk0", "gamelib")}
        libraries = [TOOLS / "deps/packages/ucrt64/bin" / name for name in ("vulkan-1.dll", "SDL3.dll")]
        software = os.environ.get("MK8_TEST_VULKAN_DLL")
        if not software and not all(library.is_file() for library in libraries):
            self.skipTest("Prepared SDL/Vulkan required for launch preflight")
        for library in [*(TOOLS / "deps/dlls").glob("*.dll"), *libraries]:
            source = software if software and library.name == "vulkan-1.dll" else library
            shutil.copyfile(source, self.folder / library.name)
            files[library.name] = record(self.folder / library.name)
        if software:
            # Report a bad test driver here instead of timing out waiting for the game to start.
            probe = subprocess.run([LAUNCHER, "--check-vulkan", str(self.folder)],
                                   capture_output=True, timeout=25, creationflags=subprocess.CREATE_NO_WINDOW)
            self.assertEqual(probe.returncode, 0, probe.stderr.decode(errors="replace"))
        (folder / "game/extracted/romfs").mkdir(parents=True)
        (folder / "candidate.json").write_text(json.dumps({
            "schema": 2, "identity": "fixture", "profile": "mk8d-smm2-experimental", "gameplay_verified": False,
            "menu_themes_supported": True, "menu_light_themes_supported": True, "native_menu_palettes": True,
            "infinity_supported": infinity, "online_entry_supported": infinity,
            "executable": record(game), "files": files, "data_root": str(folder / "game"), "shader_root": str(folder)}))
        # Built by this launcher: a build from another version is refused and locks the other tabs.
        version = self.page.evaluate("api('status')")["version"]
        (folder / "built-with.json").write_text(json.dumps({"version": version}))

    def wait(self, condition, seconds=20):
        until = time.monotonic() + seconds
        while not condition():
            self.assertLess(time.monotonic(), until)
            time.sleep(0.05)

    def ready(self):
        self.fake.servers = [{"name": "Test", "endpoint": self.fake.url, "identity": self.fake.url,
                              "capacity": 50, "official": True}]
        self.fake.sign_in = {"state": "done", "name": "Kart_1", "deviceKey": DEVICE_KEY}
        page = self.launcher()
        self.assertTrue(self.post(page, "/api/mii/create", {"name": "Pilot", "color": 0, "gender": 0})["ok"])
        folder = self.folder / "a"
        self.build(folder, infinity=True)
        page.locator("#infinity-login").click()
        self.wait(lambda: page.evaluate("api('infinity/state')")["selected"])
        return page

    def local_game(self, page):
        folder = self.folder / "a"
        page.locator('[data-tab="play"]').click()
        start = page.locator("#play-main")
        expect(start).to_be_enabled()
        start.press("Enter")
        launcher = self.process
        def finish():
            (folder / "user-no-mii/finish").touch()
            if launcher.poll() is not None:
                return
            self.wait(lambda: not page.evaluate("api('status')")["game_pid"])
        self.addCleanup(finish)
        told = folder / "user-no-mii/told.txt"
        self.wait(told.exists)
        settings = told.read_text().splitlines()
        self.assertEqual(settings[:3], ["ours", "", ""])
        # A previous Steam room must not label this game as Spacewar. Keep Steam Input.
        self.assertEqual(settings[9:14], ["", "", "", "1", "1"])
        request, answer = map(Path, settings[-2:])
        self.assertEqual(Path(settings[-3]), request.parent / "prompt")
        self.assertEqual(request.parent, answer.parent)
        # The launcher expands Windows short names such as RUNNER~1 in the data directory.
        self.assertEqual(request.parent.parent, folder.resolve() / "online-session")
        self.assertFalse(request.exists())
        return request, answer, page.evaluate("api('status')")["game_pid"]

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_native_queue_cancel_retry_and_disconnect_keep_the_game(self):
        page = self.ready()
        self.fake.line = 3
        request, answer, pid = self.local_game(page)
        self.assertEqual(self.fake.seats, 0)
        request.write_bytes(b"17\n")
        self.wait(lambda: self.fake.seats == 1)
        self.assertFalse(answer.exists())
        self.assertFalse((request.parent / "prompt").exists())
        self.assertFalse(self.post(page, "/api/online/cancel", {"entry": "16"})["ok"])
        request.unlink()  # Native B
        self.wait(lambda: self.fake.called("DELETE /seat/v1/sessions/seat1"))
        self.fake.line = 0
        self.fake.delay = "/identity/v1/friends"
        request.write_bytes(b"18\n")
        try:
            self.wait(answer.exists)
            self.wait(self.fake.received.is_set)
            # The first in-game notice must identify the account even if the friends list is slow.
            self.assertEqual((request.parent / "infinity-session/status").read_text(), "player\tKart_1\n")
        finally:
            self.fake.reply.set()
        self.assertEqual(answer.read_text().split(), ["18", "127.0.0.1:44300", "127.0.0.1", "-", "1"])
        ticket = request.parent / "infinity-session/ticket"
        self.assertEqual(ticket.read_text(), "ticket.seat2")
        self.assertFalse(self.post(page, "/api/infinity/logout", {})["ok"])
        request.unlink()
        self.wait(lambda: not ticket.exists())
        self.assertTrue(self.fake.called("DELETE /seat/v1/sessions/seat2"))
        self.assertTrue(self.post(page, "/api/infinity/logout", {})["ok"])
        self.assertEqual(page.evaluate("api('status')")["game_pid"], pid)

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_another_data_folder_cannot_sign_out_an_active_infinity_game(self):
        page = self.ready()
        request, answer, pid = self.local_game(page)
        request.write_bytes(b"55\n")
        self.wait(answer.exists)
        other = self.launcher("other", online=False)
        self.assertEqual(other.evaluate("api('infinity/brief')")["name"], "Kart_1")
        self.assertFalse(self.post(other, "/api/infinity/logout", {})["ok"])
        self.assertEqual(page.evaluate("api('infinity/brief')")["name"], "Kart_1")
        request.unlink()
        self.wait(lambda: not (request.parent / "infinity-session").exists())
        self.assertTrue(self.post(other, "/api/infinity/logout", {})["ok"])
        self.assertIsNone(page.evaluate("api('infinity/brief')")["name"])
        self.assertEqual(page.evaluate("api('status')")["game_pid"], pid)

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_native_request_signed_out_and_rustendo_refresh_cancel(self):
        page = self.launcher()
        self.assertTrue(self.post(page, "/api/mii/create", {"name": "Pilot", "color": 0, "gender": 0})["ok"])
        self.build(self.folder / "a", infinity=True)
        request, answer, pid = self.local_game(page)
        request.write_bytes(b"123\n")
        self.wait(lambda: (page.evaluate("api('status')")["online_entry"] or {}).get("stage") == "choose")
        self.assertEqual((request.parent / "prompt").read_text(), "123\n")
        expect(page.locator("#online-infinity-panel")).to_be_visible()
        expect(page.locator("#online-connect")).to_be_hidden()
        page.locator("#online-cancel").click()
        expect(page.locator("#play")).to_be_visible()
        self.assertEqual(answer.read_text(), "123 cancel\n")
        request.unlink()
        self.rustendo_login(page)
        self.fake.delay = "/api/oauth/token"
        request.write_bytes(b"124\n")
        self.assertTrue(self.fake.received.wait(5))
        self.assertFalse(self.post(page, "/api/rustendo/play", {"entry": "123"})["ok"])
        request.unlink()
        self.wait(lambda: page.evaluate("api('status')")["online_entry"] is None)
        self.fake.reply.set()
        page.wait_for_timeout(500)
        self.assertEqual(answer.read_text(), "123 cancel\n")
        self.assertTrue(page.evaluate("api('rustendo/state')")["signed_in"])
        request.write_bytes(b"125\n")
        self.wait(lambda: answer.read_text().startswith("125 "))
        self.assertEqual(answer.read_text(), "125 127.0.0.1:443 - 127.0.0.2 1\n")
        self.assertEqual(self.fake.refreshes, ["local0", "local1"])
        self.assertEqual((request.parent / "infinity-session/ticket").read_text(), "local.ticket")
        self.assertEqual(page.evaluate("api('status')")["game_pid"], pid)
        request.unlink()
        self.wait(lambda: not (request.parent / "infinity-session").exists())

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_two_accounts_can_switch_services_without_restarting_the_game(self):
        page = self.ready()
        self.rustendo_login(page)
        request, answer, pid = self.local_game(page)
        ticket = request.parent / "infinity-session/ticket"
        for entry, provider, token in [(31, "rustendo", "local.ticket"), (32, "infinity", "ticket.seat1")]:
            request.write_bytes(f"{entry}\n".encode())
            expect(page.locator("#online-cancel")).to_be_visible()
            self.assertFalse(ticket.exists())
            self.assertEqual(self.fake.seats, 0)
            page.locator(f"#online-{provider}").click()
            page.locator("#online-connect").click()
            self.wait(lambda: answer.exists() and answer.read_text().startswith(f"{entry} "))
            self.assertEqual(ticket.read_text(), token)
            self.assertEqual(page.evaluate("api('status')")["game_pid"], pid)
            self.assertIsNone(page.evaluate("api('status')")["online_provider"])
            answer.unlink()
            (request.parent / "prompt").unlink(missing_ok=True)
            request.unlink()
            self.wait(lambda: not ticket.exists())
            expect(page.locator("#play")).to_be_visible()
        self.assertEqual(self.fake.seats, 1)
        self.assertEqual(self.fake.refreshes, ["local0"])

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_killed_launcher_keeps_active_seat_until_game_exit(self):
        page = self.ready()
        request, answer, _ = self.local_game(page)
        request.write_bytes(b"55\n")
        self.wait(answer.exists)
        self.process.kill()
        self.process.wait(timeout=10)
        other = self.launcher("other", online=False)
        self.assertEqual(other.evaluate("api('infinity/brief')")["name"], "Kart_1")
        self.assertTrue((request.parent / "infinity-session/ticket").exists())
        self.assertFalse(self.post(other, "/api/infinity/logout", {})["ok"])
        self.fake.seat = None
        ticket = request.parent / "infinity-session/ticket"
        self.wait(lambda: ticket.exists() and ticket.read_text() == "ticket.seat2")
        (self.folder / "a/user-no-mii/finish").touch()
        self.wait(lambda: not request.parent.exists())
        self.assertEqual(self.fake.called("DELETE /seat/v1/sessions/seat2"), ["Bearer keyseat2"])
        self.assertTrue(self.post(other, "/api/infinity/logout", {})["ok"])

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_game_exit_waits_for_delayed_join_to_release_the_seat(self):
        page = self.ready()
        request, _, pid = self.local_game(page)
        self.fake.delay = "/seat/v1/sessions"
        request.write_bytes(b"56\n")
        try:
            self.wait(self.fake.received.is_set)
            (self.folder / "a/user-no-mii/finish").touch()
            self.wait(lambda: not request.exists())
            self.assertEqual(page.evaluate("api('status')")["game_pid"], pid)
        finally:
            self.fake.reply.set()
        self.wait(lambda: not page.evaluate("api('status')")["game_pid"])
        self.assertEqual(self.fake.called("DELETE /seat/v1/sessions/seat1"), ["Bearer keyseat1"])

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_failed_ticket_write_does_not_wait_for_the_network(self):
        page = self.ready()
        request, _, pid = self.local_game(page)
        blocker = request.parent / "infinity-session"
        blocker.write_bytes(b"not a directory")
        self.fake.delay = "/seat/v1/sessions/seat1"
        try:
            request.write_bytes(b"57\n")
            self.wait(lambda: self.fake.called("DELETE /seat/v1/sessions/seat1"))
            started = time.monotonic()
            self.assertEqual(page.evaluate("api('status')")["game_pid"], pid)
            self.assertLess(time.monotonic() - started, 4)
        finally:
            self.fake.reply.set()
            blocker.unlink()
        self.assertEqual(self.fake.called("DELETE /seat/v1/sessions/seat1"), ["Bearer keyseat1"])

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_game_exit_waits_for_release_before_reporting_the_game_closed(self):
        page = self.ready()
        request, answer, pid = self.local_game(page)
        request.write_bytes(b"44\n")
        self.wait(answer.exists)
        self.fake.delay = "/seat/v1/sessions/seat1"
        (self.folder / "a/user-no-mii/finish").touch()
        try:
            self.wait(lambda: self.fake.called("DELETE /seat/v1/sessions/seat1"))
            # Status must stay responsive, but Quit to Desktop must not kill the cleanup worker.
            self.assertEqual(page.evaluate("api('status')")["game_pid"], pid)
        finally:
            self.fake.reply.set()
        self.wait(lambda: not page.evaluate("api('status')")["game_pid"])
        self.assertFalse(request.parent.exists())

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_queue_owns_one_start_and_logout_releases_it(self):
        self.fake.line = 2
        page = self.ready()
        self.rustendo_login(page)
        self.assertTrue(self.post(page, "/api/infinity/play", {"endpoint": self.fake.url})["ok"])
        self.wait(lambda: (page.evaluate("api('infinity/state')")["play"] or {}).get("position") == 2)
        for path, body in (("rustendo/play", {}), ("play", {"startup": "auto"}), ("session/host", {})):
            self.assertFalse(self.post(page, "/api/" + path, body)["ok"], path)
        self.assertTrue(self.post(page, "/api/infinity/logout", {})["ok"])
        self.fake.line = 0
        self.wait(lambda: self.fake.called("DELETE /seat/v1/sessions/seat1"))
        self.assertIsNone(page.evaluate("api('infinity/brief')")["play"])
        self.assertIsNone(page.evaluate("api('status')")["game_pid"])

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_incomplete_seat_does_not_block_play(self):
        page = self.ready()
        self.fake.view = lambda: {"sessionId": self.fake.seat}
        self.assertTrue(self.post(page, "/api/infinity/play", {"endpoint": self.fake.url})["ok"])
        self.wait(lambda: page.evaluate("api('infinity/state')")["play_error"])
        self.assertIsNone(page.evaluate("api('infinity/state')")["play"])
        self.assertTrue(self.fake.called("DELETE /seat/v1/sessions/seat1"))

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_a_second_launcher_cannot_replace_active_session_files(self):
        page = self.launcher()
        self.assertTrue(self.post(page, "/api/mii/create", {"name": "Pilot", "color": 0, "gender": 0})["ok"])
        folder = self.folder / "a"
        self.build(folder, infinity=True)
        self.rustendo_login(page)
        self.assertTrue(self.post(page, "/api/rustendo/play", {})["ok"])
        self.wait(lambda: page.evaluate("api('status')")["game_pid"])
        try:
            ticket = folder / "rustendo-session/ticket"
            self.assertFalse(self.post(page, "/api/rustendo/logout", {})["ok"])
            second = self.launcher()
            self.assertFalse(self.post(second, "/api/rustendo/play", {})["ok"])
            self.assertFalse(self.post(second, "/api/rustendo/logout", {})["ok"])
            self.assertEqual(ticket.read_text(), "local.ticket")
            self.assertIsNotNone(page.evaluate("api('status')")["game_pid"])
        finally:
            (folder / "user-no-mii/finish").touch()
            self.wait(lambda: not page.evaluate("api('status')")["game_pid"])

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_requeue_drops_ticket_and_changed_server_requires_reconnect(self):
        page = self.ready()
        self.assertTrue(self.post(page, "/api/infinity/play", {"endpoint": self.fake.url})["ok"])
        self.wait(lambda: page.evaluate("api('status')")["game_pid"])
        folder = self.folder / "a"
        ticket = folder / "infinity-session/ticket"
        try:
            self.assertFalse(self.post(page, "/api/infinity/logout", {})["ok"])
            self.assertEqual(ticket.read_text(), "ticket.seat1")
            self.fake.delay = "/seat/v1/sessions/seat1"
            self.fake.line, self.fake.seat = 2, None
            self.assertTrue(self.fake.received.wait(5))
            # The game can still have the old ticket open when the refresh fails.
            with ticket.open("rb"):
                self.fake.reply.set()
                time.sleep(0.025)
            self.wait(lambda: self.fake.seats == 2 and not ticket.exists())
            self.fake.line = 0
            self.wait(lambda: ticket.exists() and ticket.read_text() == "ticket.seat2")
            self.fake.lobby["lobbyCa"] = "different"
            self.fake.seat = None
            self.wait(lambda: self.fake.called("DELETE /seat/v1/sessions/seat3"))
            self.wait(lambda: page.evaluate("api('infinity/state')")["play_error"])
            self.assertFalse(ticket.exists())
        finally:
            (folder / "user-no-mii/finish").touch()
            self.wait(lambda: not page.evaluate("api('status')")["game_pid"])

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_play_starts_locally_and_sign_in_connects_the_running_game(self):
        def server(name, players, official):
            endpoint = self.fake.url if name == "Free" else f"https://{name.lower()}.example.net"
            return {"name": name, "endpoint": endpoint, "identity": self.fake.url, "players": players, "capacity": 2,
                    "official": official}
        self.fake.servers = [server("Full", 2, True), server("Free", 0, True), server("Ours", 0, False)]
        self.fake.sign_in = {"state": "done", "name": "Kart_1", "deviceKey": DEVICE_KEY}
        page = self.launcher()
        folder = self.folder / "a"
        self.assertTrue(self.post(page, "/api/mii/create", {"name": "Pilot", "color": 0, "gender": 0})["ok"])
        self.build(folder, infinity=True)
        request, answer, pid = self.local_game(page)
        expect(page.locator("#play-main")).to_have_text("Stop game")
        expect(page.locator("#play-network, #play-options, #play-offline")).to_have_count(0)
        self.assertFalse(self.fake.called("tokens"))
        request.write_bytes(b"87\n")
        expect(page.locator("#online-infinity-panel")).to_be_visible()
        expect(page.locator("#online-infinity")).to_be_focused()
        expect(page.locator("#online-steam")).to_be_disabled()
        expect(page.locator("#online-connect")).to_be_hidden()
        page.locator("#infinity-login").click()
        servers = page.locator("#infinity-official-servers")
        expect(servers.locator("li")).to_have_text(["Full2/2Use this server", "Free0/2Selected server"], timeout=30000)
        servers.locator("button").click()
        expect(servers.locator("li").first).to_have_text("Full2/2Selected server")
        self.assertEqual(json.loads((folder / "infinity-server.json").read_text()), "https://full.example.net")
        servers.locator("button").click()
        expect(servers.locator("li").last).to_have_text("Free0/2Selected server")
        prompt = request.parent / "prompt"
        self.assertEqual(prompt.read_text(), "87\n")
        self.assertFalse(answer.exists())
        self.fake.delay = "/seat/v1/sessions"
        try:
            page.locator("#online-connect").click()
            self.assertTrue(self.fake.received.wait(5))
            self.assertFalse(answer.exists())
            self.assertEqual(prompt.read_text(), "")
        finally:
            self.fake.reply.set()
        self.wait(answer.exists)
        self.assertTrue(answer.read_text().startswith("87 127.0.0.1:44300 "))
        self.assertEqual(self.fake.called("tokens"), [{"aud": self.fake.url}])
        expect(page.locator("#play-main")).to_be_focused()
        self.assertEqual(page.evaluate("api('status')")["game_pid"], pid)
        page.locator('[data-tab="session"]').click()
        expect(servers.locator("li").last).to_have_text("Free0/2Connected")
        request.unlink()
        expect(servers.locator("li").last).to_have_text("Free0/2Selected server")

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_playing_on_a_server(self):
        self.fake.servers = [{"name": "Official", "endpoint": self.fake.url, "identity": self.fake.url, "capacity": 50}]
        self.fake.sign_in = {"state": "done", "name": "Kart_1", "deviceKey": DEVICE_KEY}
        page = self.launcher()
        folder = self.folder / "a"
        self.assertTrue(self.post(page, "/api/mii/create", {"name": "Pilot", "color": 0, "gender": 0})["ok"])
        expect(page.locator("#infinity-official-none")).to_have_text("No official servers are online right now.")
        page.locator("#infinity-community summary").click()
        row = page.locator("#infinity-community-servers li")
        entering = page.locator("#infinity-play")
        page.locator("#infinity-login").click()
        # Nobody is sent to a community server they did not choose.
        expect(row.get_by_role("button", name="Use this server")).to_be_enabled()
        expect(page.locator("#session")).to_be_visible()

        # A game prepared before Infinity does not start.
        self.build(folder)
        refused = self.post(page, "/api/infinity/play", {"endpoint": self.fake.url})
        self.assertEqual((refused["ok"], self.fake.seats), (False, 0))
        candidate = json.loads((folder / "candidate.json").read_text())
        candidate["infinity_supported"] = True
        (folder / "candidate.json").write_text(json.dumps(candidate))
        self.assertFalse(self.post(page, "/api/infinity/play", {"endpoint": "https://elsewhere.example.net"})["ok"])

        # Old launchers can still request an explicit connected startup on a legacy runtime.
        self.assertIsNone(page.evaluate("api('infinity/state')")["selected"])
        row.get_by_role("button", name="Use this server").click()
        expect(row).to_have_text("Official0/50Selected server")
        def start():
            self.assertTrue(self.post(page, "/api/infinity/play", {"endpoint": self.fake.url})["ok"])

        self.fake.refused = "QUEUE_FULL"
        start()
        expect(page.locator("#infinity-play-error")).to_have_text("The server and its line are full. Try again later.")
        self.fake.refused = None
        self.fake.line = 2
        start()
        expect(entering).to_have_text("In line for Official: position 2")
        expect(page.locator("#infinity-play-error")).to_be_hidden()
        page.locator("#infinity-leave").click()
        self.wait(lambda: self.fake.called("DELETE /seat/v1/sessions/seat1") == ["Bearer keyseat1"])
        start()
        expect(entering).to_have_text("In line for Official: position 2")
        # The wait goes on while another page is open.
        page.locator('[data-tab="settings"]').click()
        self.fake.line = 0
        saves = folder / "user-no-mii"
        def finish():
            if page.evaluate("api('status')")["game_pid"]:
                (saves / "finish").touch()
                self.wait(lambda: not page.evaluate("api('status')")["game_pid"])
        self.addCleanup(finish)
        self.wait((saves / "told.txt").is_file)
        page.locator('[data-tab="session"]').click()
        expect(page.locator("#infinity-play")).to_have_text("Game running")
        expect(row).to_have_text("Official0/50Connected")
        self.assertEqual(self.fake.called("tokens")[0], {"aud": self.fake.url})
        self.assertEqual(self.fake.called("/seat/v1/sessions")[-1], {"identityToken": "for " + self.fake.url})
        told = (saves / "told.txt").read_text().split("\n")
        backend, server, name, certificates, ticket, friends, shown, status, race = told[:9]
        # Steam does not take the game for its test application, and its controllers are still read.
        self.assertEqual(told[9:], ["", "", "", "1", "1", "", "", "", "", "", ""])
        self.assertEqual((backend, server, name), ("infinity", "127.0.0.1:44300", "127.0.0.1"))
        self.assertEqual(Path(certificates).read_text(), "a certificate")
        self.assertEqual(Path(ticket).read_text(), "ticket.seat2")

        # Friends: who they are, where those on this server are, and where this player is for them.
        ana = 2681591406612245010
        activity = ("Bearer session", {"game": "deluxekartmp", "server": self.fake.url, "joinable": False})
        self.wait(lambda: self.fake.called("PUT /identity/v1/presence/activity") == [activity])
        self.wait(Path(friends).is_file)
        self.assertEqual(Path(friends).read_text(), "")
        room = b"GID\0005\0EnableJoin\0001".ljust(0xc0, b"\0").hex()
        Path(shown).write_text(room)
        exchanged = "PUT /seat/v1/sessions/seat2/presence"
        self.wait(lambda: self.fake.called(exchanged)[-1] == ("Bearer keyseat2", {"data": room}))
        self.fake.shown = [{"name": "Ana", "data": room}]
        self.fake.friends = [{"name": "Ana", "state": "playing", "game": "deluxekartmp"}, {"name": "Bia", "state": "offline"}]
        # The server's rooms for the game's menu, and the course this player races on for the server.
        self.wait(lambda: Path(status).is_file() and Path(status).read_text() == "player\tKart_1\nunlisted\n")
        self.fake.rooms = [{"yours": True, "code": "54321", "kind": "friend", "state": "racing", "players": 2,
                            "capacity": 8, "course": 27}]
        Path(race).write_text("27\n")
        played = "PUT /seat/v1/sessions/seat2/game"
        self.wait(lambda: self.fake.called(played)[-1] == ("Bearer keyseat2", {"course": 27}))
        self.wait(lambda: Path(status).read_text() == "player\tKart_1\nonline\t3\t1\n"
                  "room\tfriend\tracing\t2\t8\t1\t54321\tMario Kart Stadium\n")
        Path(race).write_text("0\n")
        self.wait(lambda: self.fake.called(played)[-1] == ("Bearer keyseat2", {"course": None}))
        self.fake.ends = True
        self.wait(lambda: f"{ana} 2 1 {room} Ana\n" in Path(friends).read_text() and " 0 0 - Bia\n" in Path(friends).read_text(), 60)

        # The server starts again: another seat, and its ticket for the game, asked for with the sign-in the friends
        # hold (the Identity Provider refuses a second one while the game runs).
        self.fake.seat = None
        # When the server forgets us, the old ticket is unavailable until it gives us another.
        self.wait(lambda: Path(ticket).exists() and Path(ticket).read_text() == "ticket.seat3")
        self.wait(lambda: ("Bearer keyseat3", {"data": room}) in self.fake.called(exchanged.replace("seat2", "seat3")))

        (saves / "finish").touch()
        self.wait(lambda: self.fake.called("DELETE /seat/v1/sessions/seat3") == ["Bearer keyseat3"])
        expect(row).to_have_text("Official0/50Selected server")
        self.wait(lambda: not (folder / "infinity-session").exists())
        self.assertNotIn("ticket.seat", (folder / "game.log").read_text())

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_main_play_uses_the_connected_room(self):
        page = self.launcher()
        self.assertTrue(self.post(page, "/api/mii/create", {"name": "Pilot", "color": 0, "gender": 0})["ok"])
        folder = self.folder / "a"
        self.build(folder, infinity=True)
        self.assertTrue(self.post(page, "/api/session/host", {"bind": "127.0.0.1:0"})["ok"])
        self.wait(lambda: page.evaluate("api('status')")["session"]["connected"])
        saves = folder / "user-no-mii"
        launches = []
        for tab, button in (("play", "#play-main"), ("session", "#play-online")):
            page.evaluate("refresh()")
            page.locator(f'[data-tab="{tab}"]').click()
            if tab == "session":
                page.locator("#online-steam").click()
            page.locator(button).click()
            try:
                self.wait((saves / "told.txt").exists)
                told = (saves / "told.txt").read_text().split("\n")
                self.assertEqual(told[-3:], ["", "", ""])  # A LAN game never arms Internet entry.
                launches.append(told[-6:-3])
            finally:
                (saves / "finish").touch()
                self.wait(lambda: not page.evaluate("api('status')")["game_pid"])
            (saves / "finish").unlink()
            (saves / "told.txt").unlink()
        self.assertTrue(all(launches[0]))
        self.assertEqual(launches[0], launches[1])

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_private_ctgp_launch_rechecks_files_and_isolates_the_room(self):
        self.private_ctgp("base")

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_private_ctgp_votes_require_the_new_guest_and_unmodified_added_cups(self):
        self.private_ctgp("added")

    def ctgp_pack(self, folder, layout):
        from toolchain import ctgp_pack

        candidate = folder / "candidate.json"
        build = dict(json.loads(candidate.read_text()), pack_supported=True, cups_supported=True)
        candidate.write_text(json.dumps(build))
        pack = folder / "ctgp/pack"
        files = {}
        added = layout == "added"
        for slot, _, dirs, *_ in ctgp_pack.slots(layout):
            if added:
                dirs = (ctgp_pack.added_folder(slot),)
            for directory in dirs:
                for name in ("course_model.szs", "course_muunt.byaml", "course_kcl.szs"):
                    key = f"Course/{directory}/{name}"
                    path = pack / "romfs" / key
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(b"test")
                    files[key] = {"bytes": 4}
        manifest = pack / "manifest.json"
        spec = ctgp_pack.cups_extra() if added else ""
        data = {
            "schema": 1, "kind": "ctgp-deluxe", "revision": ctgp_pack.PACK_REVISION, "layout": layout,
            "plugin_sha256": ctgp_pack.PLUGIN_111, "names_verified": True, "courses": 64, "base_courses": 48,
            "files": files, "cups_extra": spec}
        manifest.write_text(json.dumps(data))
        (folder / "ctgp.json").write_text('{"enabled":true}')
        return candidate, build, manifest, data, path

    def private_ctgp(self, layout):
        with mock.patch.dict(os.environ, MK8_CUPS_RELOCATE="0", MK8_CUPS_PREVIEW="3"):
            page = self.launcher(online=False)
        folder = self.folder / "a"
        self.build(folder, infinity=True)
        self.assertTrue(self.post(page, "/api/mii/create", {"name": "Pilot", "color": 0, "gender": 0})["ok"])
        candidate, build, manifest, data, path = self.ctgp_pack(folder, layout)
        added, spec, pack = layout == "added", data["cups_extra"], manifest.parent
        host = {"private_ctgp": True}
        if added:
            self.assertFalse(page.evaluate("api('status')")["ctgp"]["private_rooms"])
            self.assertFalse(self.post(page, "/api/session/host", host)["ok"])
            candidate.write_text(json.dumps(dict(build, ctgp_votes_supported=True)))
            manifest.write_text(json.dumps(dict(data, cups_extra=spec.replace("CTGP64", "CTGP01"))))
            self.assertFalse(self.post(page, "/api/session/host", host)["ok"])
            manifest.write_text(json.dumps(data))
            self.assertTrue(page.evaluate("api('status')")["ctgp"]["private_rooms"])
        else:
            host["bind"] = "127.0.0.1:0"
        for service in ("infinity", "rustendo"):
            denied = self.post(page, f"/api/{service}/play", {})
            self.assertFalse(denied["ok"])
            self.assertIn("CTGP", denied["error"])
        room = self.post(page, "/api/session/host", host)
        self.assertTrue(room["ok"], room)
        self.wait(lambda: page.evaluate("api('status')")["session"]["connected"])
        session = page.evaluate("api('status')")["session"]
        self.assertTrue(session["ctgp_lan"])
        self.assertIsNone(session["stun_endpoint"])
        encoded = session["room_code"].removeprefix("MK8P-")
        ticket = json.loads(base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)))
        self.assertEqual(ticket["endpoints"], [session["relay"]])
        saves = folder / "user-no-mii"
        self.addCleanup((saves / "finish").touch)
        path.write_bytes(b"edit")
        self.assertFalse(self.post(page, "/api/play", {"startup": "auto"})["ok"])
        self.assertFalse((saves / "told.txt").exists())
        path.write_bytes(b"test")
        self.assertTrue(self.post(page, "/api/play", {"startup": "auto"})["ok"])
        self.wait((saves / "told.txt").exists)
        told = (saves / "told.txt").read_text().split("\n")
        self.assertTrue(all(told[-6:-3]))
        self.assertEqual(told[-3:], ["", "", ""])
        overlay, mods, save, role, cups, votes, friends = (saves / "content.txt").read_text().split("\n")
        self.assertFalse(friends)
        self.assertEqual(Path(overlay), pack / "romfs")
        self.assertEqual(Path(mods), folder / ".offline-no-romfs")
        self.assertFalse(list(Path(mods).iterdir()))
        self.assertEqual(Path(save), saves / "save-ctgp")
        self.assertEqual((role, cups, votes), ("host", spec, "1" if added else "0"))
        self.assertEqual((saves / "cup-overrides.txt").read_bytes(), bytes(2))
        (saves / "finish").touch()
        self.wait(lambda: not page.evaluate("api('status')")["game_pid"])

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_ctgp_offline_keeps_ghosts_and_votes_local(self):
        with mock.patch.dict(os.environ, MK8_CTGP_FRIENDS="abcd" * 16, MK8_CUPS_RELOCATE="0", MK8_CUPS_PREVIEW="3"):
            page = self.ready()
        folder = self.folder / "a"
        candidate, build, *_ = self.ctgp_pack(folder, "added")
        candidate.write_text(json.dumps(dict(build, ctgp_votes_supported=True, ctgp_friends_supported=True,
                                             custom_tracks_supported=True)))
        self.assertTrue(page.evaluate("api('status')")["ctgp"]["online"])
        saves = folder / "user-no-mii"
        self.assertTrue(self.post(page, "/api/play", {"startup": "offline"})["ok"])
        try:
            self.wait((saves / "told.txt").exists)
            self.assertEqual((saves / "told.txt").read_text().split("\n")[-3:], ["", "", ""])
            self.assertEqual((saves / "content.txt").read_text().split("\n")[-2:], ["0", ""])
            self.assertEqual((saves / "cup-overrides.txt").read_bytes(), bytes([1, 1]))
            self.assertEqual(self.fake.seats, 0)
        finally:
            (saves / "finish").touch()
            self.wait(lambda: not page.evaluate("api('status')")["game_pid"])

    @unittest.skipUnless(os.name == "nt", "the stand-in game is prepared for Windows")
    def test_ctgp_friends_requires_added_cups_and_keeps_infinity_out_of_the_game(self):
        with mock.patch.dict(os.environ, MK8_CUPS_RELOCATE="0", MK8_CUPS_PREVIEW="3"):
            page = self.ready()
        folder = self.folder / "a"
        page.locator("#online-default").click()
        self.wait(lambda: page.evaluate("api('status')")["online_provider"] == "infinity")
        self.rustendo_login(page)
        candidate, build, manifest, data, path = self.ctgp_pack(folder, "added")
        candidate.write_text(json.dumps(dict(build, ctgp_votes_supported=True)))
        self.assertFalse(page.evaluate("api('status')")["ctgp"]["online"])
        build.update(ctgp_votes_supported=True, ctgp_friends_supported=True, custom_tracks_supported=False)
        candidate.write_text(json.dumps(build))
        self.assertFalse(page.evaluate("api('status')")["ctgp"]["online"])
        candidate.write_text(json.dumps(dict(build, custom_tracks_supported=True)))
        # A pack replacing an original track would desync even with the CTGP votes disabled.
        bad = "Course/Gu_FirstCircuit/course_kcl.szs"
        intruder = manifest.parent / "romfs" / bad
        intruder.parent.mkdir()
        intruder.write_bytes(b"test")
        manifest.write_text(json.dumps(dict(data, files={**data["files"], bad: {"bytes": 4}})))
        self.assertFalse(page.evaluate("api('status')")["ctgp"]["online"])
        for service in ("infinity", "rustendo"):
            self.assertIn("CTGP", self.post(page, f"/api/{service}/play", {})["error"])
        intruder.unlink()
        manifest.write_text(json.dumps(data))
        self.assertTrue(page.evaluate("api('status')")["ctgp"]["online"])
        for service in ("infinity", "rustendo"):
            self.assertFalse(self.post(page, f"/api/{service}/play", {})["ok"])
        self.assertEqual(self.fake.seats, 0)
        page.locator('[data-tab="play"]').click()
        expect(page.locator("#play-hint")).to_contain_text("CTGP races in Friends on Rustendo")
        request, answer, pid = self.local_game(page)
        saves = folder / "user-no-mii"
        overlay, mods, save, role, cups, votes, friends = (saves / "content.txt").read_text().split("\n")
        self.assertEqual(Path(overlay), manifest.parent / "romfs")
        self.assertEqual(Path(save), saves / "save-ctgp")
        self.assertEqual(Path(mods), folder / ".offline-no-romfs")
        self.assertEqual((role, cups, votes), ("", data["cups_extra"], "0"))
        self.assertEqual((saves / "cup-overrides.txt").read_bytes(), bytes(2))
        self.assertRegex(friends, r"^[0-9a-f]{64}$")
        request.write_bytes(b"31\n")
        expect(page.locator("#online-rustendo-panel")).to_be_visible()
        expect(page.locator("#online-infinity")).to_be_disabled()
        expect(page.locator("#server-advice")).to_be_hidden()
        expect(page.locator("#online-prompt")).to_contain_text("Connect to Rustendo to play with CTGP.")
        expect(page.locator("#online-connect")).to_have_text("Connect to Rustendo")
        denied = self.post(page, "/api/infinity/play", {"entry": "31", "endpoint": self.fake.url})
        self.assertIn("CTGP", denied["error"])
        self.assertFalse(answer.exists())
        self.assertEqual(self.fake.refreshes, [])
        page.locator("#online-connect").click()
        self.wait(lambda: answer.exists() and answer.read_text().startswith("31 "))
        self.assertEqual((request.parent / "infinity-session/ticket").read_text(), "local.ticket")
        self.assertEqual(page.evaluate("api('status')")["game_pid"], pid)
        request.unlink()
        self.wait(lambda: not (request.parent / "infinity-session").exists())
        expect(page.locator("#online-infinity")).to_be_enabled()
        self.assertEqual(page.evaluate("api('status')")["online_provider"], "infinity")
        self.assertEqual(self.fake.seats, 0)

    def test_online_preference_survives_restart_and_never_changes_by_browsing(self):
        page = self.launcher()
        self.assertIsNone(page.evaluate("api('status')")["online_provider"])
        page.locator("#online-rustendo").click()
        page.locator("#online-default").click()
        expect(page.locator("#online-prompt")).to_have_text("Rustendo is your default for online play.")
        page = self.restart()
        expect(page.locator("#online-prompt")).to_have_text("Rustendo is your default for online play.")
        page.locator("#online-default").click()
        expect(page.locator("#online-prompt")).to_have_text("Infinity is your default for online play.")
        page.locator("#online-rustendo").click()
        self.assertEqual(page.evaluate("api('status')")["online_provider"], "infinity")
        self.assertFalse(self.fake.called("tokens"))

    def test_rustendo_tab_offers_sign_in(self):
        page = self.launcher()
        rustendo = page.locator("#online-rustendo")
        expect(rustendo).to_be_enabled()
        rustendo.click()
        expect(page.locator("#online-rustendo-panel")).to_be_visible()
        expect(page.locator("#rustendo-profile")).to_have_text("You are not signed in to Rustendo.")
        expect(page.locator("#rustendo-login")).to_have_text("Sign in to Rustendo")
        expect(page.locator("#online-connect")).to_be_hidden()
        self.assertEqual(page.request.get(self.url + "/service-icons/rustendo.png").status, 200)
        # While signing in, the address is there to copy: the launcher cannot always open a browser (#507).
        link, address, copy = (page.locator(f"#rustendo-{part}") for part in ("link", "url", "copy"))
        expect(link).to_be_hidden()
        page.locator("#rustendo-login").click()
        expect(link).to_be_visible()
        self.assertIn("/api/oauth/authorize?", address.input_value())
        self.assertIsNotNone(address.get_attribute("readonly"))
        page.evaluate("""() => Object.defineProperty(navigator, 'clipboard', {configurable: true, value: {
            writeText: async text => { if (!window.allowed) throw Error('denied'); window.copied = text; }}})""")
        copy.click()
        expect(copy).to_have_text("Press Ctrl+C to copy")
        self.assertEqual(page.evaluate("getSelection().toString() || document.activeElement.id"), address.input_value())
        page.evaluate("window.allowed = true")
        copy.click()
        expect(copy).to_have_text("Link copied")
        self.assertEqual(page.evaluate("window.copied"), address.input_value())
        page.locator("#rustendo-cancel").click()
        expect(link).to_be_hidden()
        self.assertEqual(address.input_value(), "")


if __name__ == "__main__":
    unittest.main()
