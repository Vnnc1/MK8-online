<div align="center">

<img src="docs/tag-ratone-tend.png" alt="RatOne — creator and maintainer of MK8-online" width="560">

# MK8-online

### Prepare once. Race natively. Connect with friends.

**Created and maintained by [RatOne](https://github.com/Vnnc1)**

**English** · [Português (Brasil)](README.pt-BR.md)

![Release](https://img.shields.io/badge/Release-0.6.3-ef795d)
![Status](https://img.shields.io/badge/Status-Public_test-e6a23c)
![Platforms](https://img.shields.io/badge/Windows_x64-Linux_amd64_%28experimental%29-0078D6)
![Graphics](https://img.shields.io/badge/Graphics-Vulkan-AC162C)
[![License](https://img.shields.io/badge/License-GPL--3.0--or--later-blue)](LICENSE)
[![Discord](https://img.shields.io/badge/Discord-Join-5865F2?logo=discord&logoColor=white)](https://discord.gg/Ge6uuhhd7s)

[Download](https://github.com/Vnnc1/MK8-online/releases) · [User guide](docs/en/GUIDE.md) · [Status](docs/en/STATUS.md) · [Roadmap](docs/en/ROADMAP.md) · [Report an issue](https://github.com/Vnnc1/MK8-online/issues) · [Discord](https://discord.gg/Ge6uuhhd7s)

</div>

MK8-online is an experimental static recompilation of **Mario Kart 8 Deluxe 4.0.1** for Windows x64 and Linux amd64. The game's AArch64 executable is translated to C and compiled on your PC. A Vulkan runtime supplies graphics, audio, input and system services. A Rust/Tauri launcher handles preparation, builds, updates, Miis and online play.

> [!IMPORTANT]
> Bring your own game files and console keys. This repository and its releases contain no ROMs, game assets, keys, saves or recompiled game code. The game is compiled locally from your own files.

## Features

- **Native build:** the game runs as a native Windows or Linux executable, with no emulator.
- **Guided launcher:** installation, game build, updates, uninstall and diagnostic reports, in English, Brazilian Portuguese and Spanish.
- **Mii creator:** your Mii appears in game portraits, suits, the driver and the minimap.
- **Online play:** native matchmaking through [Nextendo](https://nextendo.network/) shows your account's country flag in the race roster. Steam rooms support friend invites.
- **Graphics:** internal resolution scaling with FSR 1/3/4 and DLSS, plus experimental ultrawide and frame generation. The scaled bloom correction also covers the tree lights in Vancouver Velocity. MKTV also keeps its theater lighting after returning from VS races.
- **Fullscreen:** the idle mouse pointer hides by default. Change this in Video settings.
- **Course music:** turn it off in Audio settings to mute track and Super Star music while keeping sound effects.
- **Controllers:** SDL gamepads, keyboard, Switch Pro Controller and Joy-Cons, with HD Rumble, motion steering and local split-screen. See the [controller guide](docs/en/GUIDE.md#controllers) for motion steering with Steam Input on Windows. The 0.6.4 test build adds four native menu themes and L/R section switching.
- **Extra content:** optional Booster Course Pass DLC and an experimental CTGP Deluxe course pack, both from your own files, plus RomFS mods you install yourself (textures, models, music). The launcher defaults to 16 additional CTGP cups.

The native **Online → Friends** menu can read the signed-in Nextendo friend list. Joining by name still needs two-machine verification. [Test status](docs/en/log/nextendo.md)

## Download

| Platform | Package |
| --- | --- |
| Windows x64 | [Installer](https://github.com/Vnnc1/MK8-online/releases/download/v0.6.3/MK8-online-0.6.3-setup.exe) · [Portable ZIP](https://github.com/Vnnc1/MK8-online/releases/download/v0.6.3/MK8-online-0.6.3-portable.zip) |
| Linux amd64 (experimental) | [AppImage](https://github.com/Vnnc1/MK8-online/releases/download/v0.6.3/MK8-online-0.6.3-linux-x86_64.AppImage) · [tar.gz](https://github.com/Vnnc1/MK8-online/releases/download/v0.6.3/MK8-online-0.6.3-linux-x86_64.tar.gz) · [Linux guide](docs/en/LINUX.md) |

[Release notes for 0.6.3](docs/releases/0.6.3.md) · [All releases](https://github.com/Vnnc1/MK8-online/releases) · [Windows 0.6.4 testing notes](docs/releases/0.6.4.md) · [0.6.4 issue review](docs/en/log/integration.md#github-issues-in-the-windows-064-test-build)

To start Solo from a Steam Deck shortcut, see the [Distrobox launch command](docs/en/LINUX.md#steam-deck-ubuntu-via-distrobox).

## Requirements

- Windows x64 with WebView2, or Linux amd64 ([details](docs/en/LINUX.md))
- A GPU and driver with **Vulkan 1.3** or newer
- Your own base game, **4.0.1 update** and `prod.keys`
- About **28 GiB** of free disk space (SSD recommended) and an internet connection for the first setup

## Quick start

1. Run the installer and choose the application and data folders. No administrator rights are needed.
2. In **Install**, complete **Tools**, then select your base game and update in **Game files**. On Windows, Tools tries a second download source if the pinned Zig compiler download fails.
3. Run **Build the game**. The first build takes around 30 minutes. On `fix-chore`, a new package import also serves as the game's playable asset folder.
4. Create a Mii or import a saved `.charinfo` in **Mii profile**, then choose **Play solo**, **Play on Nextendo** or **Multiplayer**. Opening a saved profile with the parts library installed prepares missing game models automatically. If the 3D preview is unavailable, you can still edit and save using the numbered options.

Adjust the analog stick dead zone under **Settings → Controls**.

On `fix-chore`, **Settings → Audio → Movie audio** enables the soundtrack embedded in the base-game credits.

**Upgrading?** Use **Support → Update now**, keep your data folder, then run **Update the build** if the launcher asks. If the wrench entry is missing with a custom CTGP menu, run **Install → Tools**. The [user guide](docs/en/GUIDE.md) covers graphics, controllers, online play, DLC, CTGP, portable mode and troubleshooting.

## Project status

MK8-online is a **public test**. It reaches the menu and completes full cups, and online races have been played on Nextendo, but it has known defects and is **not qualified**: `gameplay_verified` and `multiplayer_verified` remain `false`. On the reference PC (RX 580), measured race sections hold around 60 FPS. First-use shader stutters and VRAM growth between courses are still open.

[Current status](docs/en/STATUS.md) · [Roadmap](docs/en/ROADMAP.md)

## Contributing

Attach a diagnostic ZIP from **Support → Create report** when reporting a bug. If the game freezes, leave it open while creating the ZIP so the launcher can request a thread snapshot ([how to report](docs/en/GUIDE.md#reporting-a-problem)). To build from source or send changes, read [CONTRIBUTING.md](CONTRIBUTING.md). AI agents should also follow [AGENTS.md](AGENTS.md).

## Credits and license

**MK8-online is created and maintained by RatOne.** The translation and runtime foundation comes from **SMM2Recomp** and **LASRecomp**, with additional credited work from other projects and contributors. Upstream authors keep credit and ownership of their contributions. The Mii creator draws faces with [FFL.js](https://github.com/ariankordi/FFL.js) (AGPL-3.0). See [third-party sources and licenses](docs/en/THIRD_PARTY.md) and [docs/licenses](docs/licenses).

Project code is licensed under **[GPL-3.0-or-later](LICENSE)**. Dependencies keep their own licenses: the SMM2Recomp snapshot includes GPLv3, LASRecomp includes MIT notices, and the setup carries FFmpeg (LGPL 2.1), with its source attached to each release. The license grants no rights to Nintendo's game code, assets or trademarks.

MK8-online is an independent community project. It is not affiliated with or endorsed by Nintendo or Valve. Mario Kart and related names belong to their respective owners.
