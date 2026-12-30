# Project status

**English** · [Português (Brasil)](../pt-BR/STATUS.md) · 2026-12-27 · [0.9.3 release notes](../releases/0.9.3.md)

## Open items

- **The first lap stutters.** Preparing water effects for the first time can pause Dolphin Shoals for 2–5 seconds. Try the course again. If it still runs slowly, try the [Medium preset](GUIDE.md#graphics) and note game speed and per-player FPS.
- **Video memory grows between courses.** Some memory stays reserved after you return to the menu. If performance drops or the game closes, note the course order, resolution and lap where the problem started.
- **Lighting or water looks wrong.** The [Ice Ice Outpost fix](log/graphics.md) addresses a hard lighting edge. We still need examples of water flicker (#374), rectangles of light on dark courses and kart headlight issues in CTGP. Include the course and camera view. Enable [Debug mode](GUIDE.md#if-you-can-reproduce-the-problem) before launch and press **F10** when it happens.
- **Your Mii looks different after importing a save.** The save contains its own copy of the Mii. Compare the in-game driver with the [launcher profile](GUIDE.md#mii) before replacing another save.

If the problem persists, [create and review a report](GUIDE.md#reporting-a-problem). Include the steps to reproduce it. For setup problems, start with [troubleshooting](GUIDE.md#troubleshooting).

## In development after 0.9.3

**[Private CTGP rooms](GUIDE.md#private-ctgp-rooms)** can keep all 64 CTGP courses alongside the 48 base courses and optional 48 DLC courses. Windows and Ubuntu players finished GPDX Omatsuri Circuit over LAN and by Steam invitation on the same home network. Steam invitations worked in both directions, including when a friend appeared offline. The 48-course replacement layout still works without DLC. On a local Rustendo server, an Ubuntu host and a Windows guest used a Friends room ID and finished a four-race series across CTGP, the base game and DLC. They agreed on the final 12–4 score. Separate tests on Windows checked room admission. A late spectator used to see Mario Kart Stadium. With the updated host, Rustendo rejected a third player after the vote, then accepted the same account with the same room ID after results. All three finished Moo Moo Mountain. The server also refused guests with a changed file, no CTGP or a different DLC setting. The public Rustendo service still needs testing. Infinity stays unavailable with CTGP until its servers can confirm a separate group for each pack. [Details](log/ctgp-dlc.md#private-ctgp-rooms)

**Start game** opens a local game unless you have joined a room. Choose **Online Play** or online ghosts in Time Trials to connect without restarting. The **Online** tab lets you manage accounts and set a default service. [How to connect](GUIDE.md#connecting-during-play) · [Test details](log/steam-multiplayer.md#connecting-from-the-game)

Windows and Ubuntu finished the same three-lap LAN race. On Windows, a player reconnected to Infinity Worldwide after an idle timeout, saw the Miis in the lobby and raced again. [Test results](log/steam-multiplayer.md#verification)

## Public test 0.9.3

Keep your data folder and choose **Install → Update build** if prompted. The launcher translates the game again and reuses the files that did not change. [Back up your data](GUIDE.md#back-up-first)

The release workflow opens the Windows portable edition and starts the launcher from both Linux packages before it publishes them. The [package checks](log/launcher-install.md) of 0.9.2 also covered the setup window and upgrades.

Reports are most useful from PCs with an Intel driver older than 31.0.101.2145, from those where preparation stopped with 0xC0000409, and about the launcher with a physical controller.

## Qualification

These results include earlier builds. The full course sweep was not repeated for 0.9.3.

- **Racing.** A full Mushroom Cup run preserved progress across a restart. All 160 courses loaded in Time Trial (48 base, 48 DLC and 64 CTGP). The course sweep only checked loading.
- **DLC.** A [verified import or reinstall](log/ctgp-dlc.md) enables the Booster Course Pass. An update preserves the [existing setting](GUIDE.md#booster-course-pass-dlc).
- **Split-screen.** In the [six-player test](log/controllers.md), players five and six kept control on the second course and quitting from pause returned to the menu on Windows and Ubuntu. This used scripted inputs. Five to eight players remain experimental.
- **Multiplayer.** A Windows player completed an Infinity Worldwide race with local variants. The test identified all four opponents as remote. Rustendo variant coverage is limited to a simulated service. The two-PC Steam race used a later development build with CTGP.
- **Mods.** With both test collections enabled, the [selector](GUIDE.md#native-cosmetic-variants) registered 238 choices and preserved the original portraits.
- **Linux.** Ubuntu 24.04 tests covered AppImage and tar.gz. A Legion Go started solo play in Game Mode with the [#232](https://github.com/Vnnc1/MK8-online/issues/232) test AppImage. With Steam integration off, the launcher also keeps the shortcut ID (#469). Game Mode still needs a retest of this setting and a full race on a physical Steam Deck.

`gameplay_verified` and `multiplayer_verified` remain `false`. Full qualification requires the menu, a complete race, restart with saved progress, picture, audio, controller and clock speed in the same test. Multiplayer needs a separate two-machine check. See the [test roadmap](ROADMAP.md).

## Latest local validation

**Development build.** The [Extra courses](GUIDE.md#extra-courses-and-arenas) option adds offline races and Battle arenas alongside the originals. All 96 races and eight arenas from SitBar’s pack reached gameplay across Windows and Ubuntu. The Windows test finished the 1-Up Cup. Water Park T now loads with its custom ramps on both systems. Time Trials keep the original courses. [Test coverage and limits](log/ctgp-dlc.md#extra-courses-and-arenas)

On a laptop with Intel UHD graphics, **Dynamic** resolution held 59–60 FPS on Mario Kart Stadium and Wario's Gold Mine. At 1920×1080 it drew 1152×648 to 1536×864, where 0.9.2 stayed mostly at 768×432. A fixed 1344×756 on Gold Mine went from about 45 to 55–60 FPS. The log explains the [resolution rule](log/graphics.md#dynamic-resolution-by-gpu-time--2026-12-27), the [size of the 3D scene](log/graphics.md#the-3d-scene-changes-size-in-steps--2026-12-27) and the [lighter FSR 1](log/graphics.md#fsr-1-in-one-pass-on-integrated-gpus--2026-12-27).

Intel's Windows drivers before 31.0.101.2145 closed the game at its first 3D scene (#340, #426, #503). The fix passed with the driver's fault emulated on a newer one. A PC with one of those drivers still needs to confirm it. [Old Intel drivers](log/graphics.md#old-intel-windows-drivers-closed-the-game-in-its-first-3d-scene-340-426-503--2026-12-27)

When a key press at the title leaves Player 1 on the keyboard, the next button on the controller now takes Player 1 back while you play alone (#422, #480). This was tested in the game with a virtual controller. [Controller log](log/controllers.md#a-controller-takes-player-1-back-after-the-title-422-480--2026-12-27)

Launcher navigation with automatic and manual Xbox, PlayStation and Switch hints passed a simulated standard gamepad test in Edge on Windows. Physical controllers and Linux still need verification. [Test scope](log/launcher-install.md#controller-navigation)

On Windows, the game and the results screen now use the same display language with **Auto**. The compiled settings test covers Spanish from Spain and Latin America, both Chinese scripts, Portuguese and fallback to English. [Language checks](log/integration.md#automatic-game-language-on-windows)

Successful runtime-only updates now check for [duplicate game data](log/launcher-install.md#runtime-only-updates-484) just like full builds. A failed update leaves the old copies in place.

On Windows, **Performance** debug mode now skips the detailed memory scan. In a 200cc run the six frames after memory reports on Mario Kart Stadium took 16–17 ms, down from 57–72 ms. Course loading still caused pauses. [Frame timing measurements](log/performance.md#windows-frame-times-460)

The launcher and F1 share the starting window size. On Windows, 25% opened at 320×180 and the default stayed at 1280×720. Fullscreen used the entire display. [Graphics log](log/graphics.md#starting-window-size-323)

<details>
<summary>Additional checks recorded on earlier builds</summary>

- The launcher checks the metadata version as soon as an extracted game folder is selected. If it does not contain 4.0.1 metadata, preparation directs the user to an updated folder or the base and update packages. [Extracted folder check](log/launcher-install.md#checking-extracted-game-folders-269)
- The launcher and F1 Controls menu share an adjustable 0–50% dead zone for both analog sticks. The default preserves the previous stick response. [Controller log](log/controllers.md#adjustable-stick-dead-zone)
- Clean build with game, update, DLC and keys at once: 26.7 min, DLC imported in about 20 s, race opened from the launcher at 60 FPS.
- Main menu in Simplified Chinese; a RomFS mod serving the menu video.

On Windows, the final display buffer followed the internal resolution on Sunshine Airport with FSR 1 selected (#390). At 4×, Bilinear presented 7680×4320 to a 3840×2160 window. DLSS ghosting remains unverified.

</details>

## Benchmarks

On an RX 580 2048SP, measured sections of the Mushroom Cup averaged 59.97–59.99 FPS. See the [per-course results](log/performance.md#earlier-rx-580-measurements) and [split-screen tests](log/performance.md#local-split-screen). Results depend on hardware, mode and course.

## Updating this page

Replace outdated conclusions here and in the [Portuguese summary](../pt-BR/STATUS.md). Keep evidence in the [technical log](log/README.md) and history in the [release notes](../releases/).
