# Project status

**English** · [Português (Brasil)](../pt-BR/STATUS.md) · 2026-12-31 · [0.10.1 release notes](../releases/0.10.1.md)

## Open items

- **The first lap stutters.** Preparing water effects for the first time can pause Dolphin Shoals for 2–5 seconds. Try the course again. If it still runs slowly, try the [Medium preset](GUIDE.md#graphics) and note game speed and per-player FPS.
- **Video memory grows between courses.** Some memory stays reserved after you return to the menu. If performance drops or the game closes, note the course order, resolution and lap where the problem started.
- **Lighting or water looks wrong.** The [Ice Ice Outpost fix](log/graphics.md) addresses a hard lighting edge. We still need examples of water flicker (#374), rectangles of light on dark courses and kart headlight issues in CTGP. Include the course and camera view. Enable [Debug mode](GUIDE.md#if-you-can-reproduce-the-problem) before launch and press **F10** when it happens.
- **Your Mii looks different after importing a save.** The save contains its own copy of the Mii. Compare the in-game driver with the [launcher profile](GUIDE.md#mii) before replacing another save.

If the problem persists, [create and review a report](GUIDE.md#reporting-a-problem). Include the steps to reproduce it. For setup problems, start with [troubleshooting](GUIDE.md#troubleshooting).

## Public test 0.10.1

**Start game** opens a local game unless you have joined a room. Choose **Online Play** or online ghosts in Time Trials to connect without restarting. The **Online** tab lets you manage accounts and set a default service. [How to connect](GUIDE.md#connecting-during-play) · [Test details](log/steam-multiplayer.md#connecting-from-the-game)

In 0.10.0, Windows and Ubuntu finished the same three-lap LAN race. On Windows, a player completed a Worldwide race on each public service and returned to local play after both. After racing on Infinity, the player started a local race and reached Rustendo’s online menu without restarting the game. [Test results](log/steam-multiplayer.md#verification)

## Updating from 0.10.0

Keep your data folder and choose **Install → Update build** after updating the launcher. The custom cup fixes require a full rebuild. The launcher can reuse the extracted game files. [Back up your data](GUIDE.md#back-up-first)

The [0.10.1 package checks](log/launcher-install.md) covered Windows setup, the portable ZIP, the Linux AppImage and the tar.gz. All four upgraded from 0.10.0 with a test save intact. The portable and Linux updaters also restored 0.10.0 after a simulated startup failure.

Reports are most useful from PCs with an Intel driver older than 31.0.101.2145, from those where preparation stopped with 0xC0000409, and about the launcher with a physical controller.

## Qualification

These results include earlier builds. The full course sweep was not repeated for 0.10.1.

- **Racing.** A full Mushroom Cup run preserved progress across a restart. All 160 courses loaded in Time Trial (48 base, 48 DLC and 64 CTGP). The course sweep only checked loading.
- **DLC.** A [verified import or reinstall](log/ctgp-dlc.md) enables the Booster Course Pass. An update preserves the [existing setting](GUIDE.md#booster-course-pass-dlc).
- **Split-screen.** In the [six-player test](log/controllers.md), players five and six kept control on the second course and quitting from pause returned to the menu on Windows and Ubuntu. This used scripted inputs. Five to eight players remain experimental.
- **Multiplayer.** A Windows player completed an Infinity Worldwide race with local variants. The test identified all four opponents as remote. Rustendo variant coverage is limited to a simulated service. A full Steam race between two PCs still needs testing.
- **Mods.** With both test collections enabled, the [selector](GUIDE.md#native-cosmetic-variants) registered 238 choices and preserved the original portraits.
- **Linux.** Ubuntu 24.04 tests covered AppImage and tar.gz. A Legion Go started solo play in Game Mode with the [#232](https://github.com/Vnnc1/MK8-online/issues/232) test AppImage. With Steam integration off, the launcher also keeps the shortcut ID (#469). Game Mode still needs a retest of this setting and a full race on a physical Steam Deck.

`gameplay_verified` and `multiplayer_verified` remain `false`. Full qualification requires the menu, a complete race, restart with saved progress, picture, audio, controller and clock speed in the same test. Multiplayer needs a separate two-machine check. See the [test roadmap](ROADMAP.md).

## Latest local validation

**Super Star music on Windows.** In a Stars-only VS race, 0.10.1 played an extra course’s bundled theme over an enabled replacement. The development build sent the [replacement](log/ctgp-dlc.md#super-star-music) to the mixer and kept the course’s own intro, starting grid and lap music.

**Wii Remote Plus on Windows.** The development build supports [sideways and Nunchuk controls](GUIDE.md). A player verified solo driving, per-player prompts with P1 and P2 swapped, reconnecting with **2** and **Power**, and changing grips in both registration screens. [Test details and limits](log/controllers.md#wii-remote-plus)

**Linux launcher.** Local packages with the `glib` iterator fix passed [installation, update and rollback checks](log/launcher-install.md#linux-string-iterator--2027-01-01) on Ubuntu 24.04. The published 0.10.1 packages predate this fix.

**0.10.1.** In the Windows preview, a player completed a four-track custom Grand Prix and confirmed the GameBanana server and speed display. On Windows, the [launcher](log/launcher-install.md) kept text selection in editable fields and disabled WebView2 form history suggestions. In [Extra courses](log/ctgp-dlc.md#extra-courses-and-arenas), VS Race now locks unused track slots. RomFS cups show the localized **Modded Cup** title when populated and no title when empty. Grand Prix requires a full cup. On Windows, we completed three-lap VS races with additional audio files and both shared and course-specific scenery folders. On Ubuntu, a 200cc Grand Prix with stock tracks in four extra slots returned to the menu after the standings.

The [CTGP Deluxe importer](log/ctgp-dlc.md#offline-launch-in-0100) accepts only 1.1.1 for new imports and replacements. A Windows check matched all 64 courses against an existing pack. Rejected imports kept the installed pack, the enabled setting and the test save intact.

The [Extra courses](GUIDE.md#extra-courses-and-arenas) option adds offline races and Battle arenas alongside the originals. All 96 races and eight arenas from SitBar’s pack reached gameplay across Windows and Ubuntu. The Windows test finished the 1-Up Cup. Water Park T now loads with its custom ramps on both systems. Time Trials keep the original courses. [Test coverage and limits](log/ctgp-dlc.md#extra-courses-and-arenas)

On a laptop with Intel UHD graphics, **Dynamic** resolution held 59–60 FPS on Mario Kart Stadium and Wario's Gold Mine. At 1920×1080 it drew 1152×648 to 1536×864, where 0.9.2 stayed mostly at 768×432. A fixed 1344×756 on Gold Mine went from about 45 to 55–60 FPS. The log explains the [resolution rule](log/graphics.md#dynamic-resolution-by-gpu-time--2026-12-27), the [size of the 3D scene](log/graphics.md#the-3d-scene-changes-size-in-steps--2026-12-27) and the [lighter FSR 1](log/graphics.md#fsr-1-in-one-pass-on-integrated-gpus--2026-12-27).

Intel's Windows drivers before 31.0.101.2145 closed the game at its first 3D scene (#340, #426, #503). The fix passed with the driver's fault emulated on a newer one. A PC with one of those drivers still needs to confirm it. [Old Intel drivers](log/graphics.md#old-intel-windows-drivers-closed-the-game-in-its-first-3d-scene-340-426-503--2026-12-27)

When a key press at the title leaves Player 1 on the keyboard, the next button on the controller now takes Player 1 back while you play alone (#422, #480). This was tested in the game with a virtual controller. [Controller log](log/controllers.md#a-controller-takes-player-1-back-after-the-title-422-480--2026-12-27)

With [Steam Input on Linux](log/controllers.md#steam-input-on-linux-419-500--2026-12-28), the development launcher kept Steam’s virtual pad and an independent Xbox controller without counting the physical Steam Controller twice. The Ubuntu test used simulated devices. A physical Steam Controller still needs verification.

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
