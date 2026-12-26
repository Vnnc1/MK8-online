# Project status

**English** · [Português (Brasil)](../pt-BR/STATUS.md) · 2026-12-24 · [0.9.2 release notes](../releases/0.9.2.md)

## Open items

- **The first lap stutters.** Preparing water effects for the first time can pause Dolphin Shoals for 2–5 seconds. Try the course again. If it still runs slowly, try the [Medium preset](GUIDE.md#graphics) and note game speed and per-player FPS.
- **Video memory grows between courses.** Some memory stays reserved after you return to the menu. If performance drops or the game closes, note the course order, resolution and lap where the problem started.
- **Lighting or water looks wrong.** The [Ice Ice Outpost fix](log/graphics.md) addresses a hard lighting edge. We still need examples of water flicker (#374), rectangles of light on dark courses and kart headlight issues in CTGP. Include the course and camera view. Enable [Debug mode](GUIDE.md#if-you-can-reproduce-the-problem) before launch and press **F10** when it happens.
- **Your Mii looks different after importing a save.** The save contains its own copy of the Mii. Compare the in-game driver with the [launcher profile](GUIDE.md#mii) before replacing another save.

If the problem persists, [create and review a report](GUIDE.md#reporting-a-problem). Include the steps to reproduce it. For setup problems, start with [troubleshooting](GUIDE.md#troubleshooting).

## Public test 0.9.2

Keep your data folder and choose **Install → Update build** if prompted. With five to eight players, press **+** on Player 1’s controller at character selection to [reassign controllers](log/controllers.md). Switching to fewer players now shows the correct number of rows. [Back up your data](GUIDE.md#back-up-first)

[Package checks](log/launcher-install.md) covered Windows setup, the portable ZIP and both Linux packages. The upgrade tests used the published 0.9.1 packages and disposable data.

## Qualification

These results include earlier builds. The 0.9.2 package checks did not repeat the full course sweep.

- **Racing.** A full Mushroom Cup run preserved progress across a restart. All 160 courses loaded in Time Trial (48 base, 48 DLC and 64 CTGP). The course sweep only checked loading.
- **DLC.** A [verified import or reinstall](log/ctgp-dlc.md) enables the Booster Course Pass. An update preserves the [existing setting](GUIDE.md#booster-course-pass-dlc).
- **Split-screen.** In the [six-player test](log/controllers.md), players five and six kept control on the second course and quitting from pause returned to the menu on Windows and Ubuntu. This used scripted inputs. Five to eight players remain experimental.
- **Multiplayer.** A Windows player completed an Infinity Worldwide race with local variants. The test identified all four opponents as remote. Rustendo variant coverage is limited to a simulated service. A full Steam race between two PCs still needs testing.
- **Mods.** With both test collections enabled, the [selector](GUIDE.md#native-cosmetic-variants) registered 238 choices and preserved the original portraits.
- **Linux.** Ubuntu 24.04 tests covered AppImage and tar.gz. A Legion Go started solo play in Game Mode with the [#232](https://github.com/Vnnc1/MK8-online/issues/232) test AppImage. With Steam integration off, the launcher also keeps the shortcut ID (#469). Game Mode still needs a retest of this setting and a full race on a physical Steam Deck.

`gameplay_verified` and `multiplayer_verified` remain `false`. Full qualification requires the menu, a complete race, restart with saved progress, picture, audio, controller and clock speed in the same test. Multiplayer needs a separate two-machine check. See the [test roadmap](ROADMAP.md).

## Latest local validation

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
