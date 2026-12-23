# Project status

**English** · [Português (Brasil)](../pt-BR/STATUS.md) · 2026-12-22 · [0.9.0 release notes](../releases/0.9.0.md)

## Open items

- **The first lap stutters.** Preparing water effects for the first time can pause Dolphin Shoals for 2–5 seconds. Try the course again. If it still runs slowly, try the [Medium preset](GUIDE.md#graphics) and note game speed and per-player FPS.
- **Video memory grows between courses.** Some memory stays reserved after you return to the menu. If performance drops or the game closes, note the course order, resolution and lap where the problem started.
- **Lighting or water looks wrong.** The [Ice Ice Outpost fix](log/graphics.md) addresses a hard lighting edge. We still need examples of water flicker (#374), rectangles of light on dark courses and kart headlight issues in CTGP. Include the course and camera view. Enable [Debug mode](GUIDE.md#if-you-can-reproduce-the-problem) before launch and press **F10** when it happens.
- **Your Mii looks different after importing a save.** The save contains its own copy of the Mii. Compare the in-game driver with the [launcher profile](GUIDE.md#mii) before replacing another save.

If the problem persists, [create and review a report](GUIDE.md#reporting-a-problem). Include the steps to reproduce it. For setup problems, start with [troubleshooting](GUIDE.md#troubleshooting).

## In development after 0.9.0

**Start game** opens a local game unless you have joined a room. Choose **Online Play** or online ghosts in Time Trials to connect without restarting. The **Online** tab lets you manage accounts and set a default service. [How to connect](GUIDE.md#connecting-during-play) · [Test details](log/steam-multiplayer.md#connecting-from-the-game)

Windows and Ubuntu finished the same three-lap LAN race. On Windows, a player reconnected to Infinity Worldwide after an idle timeout, saw the Miis in the lobby and raced again. [Test results](log/steam-multiplayer.md#verification)

## Public test 0.9.0

When upgrading from 0.8.1, keep your data folder and choose **Install → Update build**. This installs the variant selector and the fix for quitting a five- to eight-player VS race from pause. See [how to back up your data](GUIDE.md#back-up-first).

## Qualification

- **Racing.** A full Mushroom Cup run preserved progress across a restart. All 160 courses loaded in Time Trial (48 base, 48 DLC and 64 CTGP). The course sweep only checked loading.
- **Split-screen.** In the [six-player test](log/controllers.md), players five and six kept control on the second course and quitting from pause returned to the menu on Windows and Ubuntu. This used scripted inputs. Five to eight players remain experimental.
- **Multiplayer.** A Windows player completed an Infinity Worldwide race with local variants. The test identified all four opponents as remote. Rustendo variant coverage is limited to a simulated service. A full Steam race between two PCs still needs testing.
- **Mods.** With both test collections enabled, the [selector](GUIDE.md#native-cosmetic-variants) registered 238 choices and preserved the original portraits.
- **Linux.** Ubuntu 24.04 tests covered AppImage and tar.gz. A Legion Go started solo play in Game Mode with the [#232](https://github.com/Vnnc1/MK8-online/issues/232) test AppImage. A physical Steam Deck still needs a full race.

`gameplay_verified` and `multiplayer_verified` remain `false`. Full qualification requires the menu, a complete race, restart with saved progress, picture, audio, controller and clock speed in the same test. Multiplayer needs a separate two-machine check. See the [test roadmap](ROADMAP.md).

## Latest local validation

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
