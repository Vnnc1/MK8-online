<div align="center">

<img src="docs/tag-ratone-tend.png" alt="RatOne" width="160">

# MK8-online

**English** · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md)

</div>

Play **Mario Kart 8 Deluxe** natively on Windows or Linux. The launcher uses static recompilation to build a PC executable from your own game files. You can race solo, share a screen or play online.

> **Bring your own copy with the 4.0.1 update.** The project contains no game files, keys, saves or recompiled game code.

## Download

**[Release 0.9.0][release]** · [Release notes](docs/releases/0.9.0.md) · [All releases](https://github.com/Vnnc1/MK8-online/releases)

| System | Choose a download |
| --- | --- |
| Windows x64 | [Installer][setup] · [Portable ZIP][portable] |
| Linux amd64 | [AppImage][appimage] · [tar.gz][tar] |

On **Windows**, run the installer. For portable mode, extract the ZIP to a writable folder and open `Launcher.exe`. Keep `portable.txt` beside it.

On **Linux**, follow the [Linux setup guide](docs/en/LINUX.md) or the [Steam Deck instructions](docs/en/LINUX.md#steam-deck-ubuntu-via-distrobox). Linux support is experimental in 0.9.0.

**First time here?** [Skip to Quick start](#quick-start).

## Updating

Keep your data folder to preserve your saves and settings. [How to back up your installation](docs/en/GUIDE.md#updating-portable-mode-and-uninstalling)

| How you installed MK8-online | How to update |
| --- | --- |
| Windows installer, Linux package or Windows portable 0.9.0 and later | Click **Update available** or open **Support → Check for updates**. Choose **Update now** and wait for the launcher to restart. |
| Windows portable 0.8.1 or earlier | Choose **Support → Download portable ZIP**. Close the game and launcher, then replace only `Launcher.exe`. Keep `portable.txt` and the `portable/` folder. |
| [RecompLauncher](https://github.com/elripalda/RecompLauncher#readme) | Update MK8-online there. Wait for any release checks to finish. |

If prompted, choose **Install → Update build** before playing. The launcher reuses compatible files, but upgrading from 0.8.1 can require a full rebuild. Keep `imports/mk8-4.0.1/extracted` and `dlc` in your data folder. Back up your original files and keys separately.

## Features

- In the launcher, use the D-pad or left stick to move, **A** to select or adjust, **B** to go back, **LB/RB** to switch tabs and **LT/RT** to switch subtabs. Hints follow the last controller used. On PlayStation, × selects and ○ goes back. On Switch, B selects and A goes back. Launcher Settings lets you override Auto with Xbox, PlayStation or Switch. Controller navigation is on by default. Turn it off to hide the entire hint bar.

- From the main menu, open settings with **F1** on a keyboard or **Home/Guide** on a controller.
- Create a Mii, import a save or add the Booster Course Pass.
- Play online with Infinity, Rustendo or friends on Steam.
- Use ultrawide up to 32:9 with one local driver in supported races, including Worldwide VS. Frame generation can raise the displayed frame rate to 120 FPS.
- Assign controllers in the game. Use a keyboard and mouse, paired or split Joy-Cons, Switch Pro, DualSense, Xbox, Steam Controller or other compatible USB controllers. Windows also supports pairing a Wii U Pro Controller or Wii Remote Plus.
- Switch between first-person and third-person views for each player.
- Race on CTGP Deluxe courses in 4.0.1. Turn CTGP off to play online.
- Browse GameBanana and install RomFS mods. With **Use as → Variant**, you can choose between a compatible mod and the original driver or kart part, much like picking a Yoshi color.

## Quick start

### Requirements

- A GPU and driver that support **Vulkan 1.3 or newer**. Windows also needs WebView2.
- About **28 GiB of free space**, plus room for tools and caches.
- Internet access for the initial downloads.

### Build the game

1. Open **Install → Game files**. Choose **Game packages** and select the base game and the **4.0.1 update** in NSP or NSZ format, along with `prod.keys` from your console. If you’ve already extracted the game with the update applied, choose [Already extracted folder](docs/en/GUIDE.md#install-and-play).
2. Choose **Prepare game**. The launcher downloads the tools and builds the game on your PC. The first build can take a while. If it stops, **Try again** reuses completed steps.

### Start your first race

1. In **Mii profile**, [create a Mii or import a `.charinfo` file](docs/en/GUIDE.md#mii). Wait for the profile to finish preparing.
2. To play without an account in 0.9.0, open **Play**, click the arrow next to **Start game** and choose **Start offline**.

## Play with friends

- **Split-screen** — Choose **Multiplayer** in the game and [assign controllers](docs/en/GUIDE.md#controllers) when prompted. For 5–8 players, first enable [5–8 player local split-screen](docs/en/GUIDE.md#split-screen) under **Settings → In-game settings → Experimental**, save and restart the game.
- **Online** — On **Play**, select [Infinity](docs/en/GUIDE.md#infinity-account) or [Rustendo](docs/en/GUIDE.md#rustendo-account) (experimental), then **Start game**. Sign in if prompted. In the game, choose **Online Play**. You can also set up your account under **Online** in the launcher.
- **Steam or LAN** — Open **Online → Steam** to invite friends. The [room guide](docs/en/GUIDE.md#steam-rooms-with-friends) explains how to open LAN Play in the game.

## Make it yours

| I want to… | Where to go |
| --- | --- |
| [Import a save](docs/en/GUIDE.md#importing-save-data) | Play → Saves → Import save |
| [Adjust graphics](docs/en/GUIDE.md#graphics), audio or controls | [F1 → Settings](docs/en/GUIDE.md#in-game-menu-and-settings) in the game |
| Choose the starting window size (development builds) | Settings → In-game settings → Image → Window size |
| Add [Booster Course Pass](docs/en/GUIDE.md#booster-course-pass-dlc), [CTGP Deluxe](docs/en/GUIDE.md#ctgp-deluxe-course-pack) or [mods](docs/en/GUIDE.md#romfs-mods) | Play → Additional content |
| Toggle [Discord Rich Presence](docs/en/GUIDE.md#discord-rich-presence) (on by default) | Settings → Launcher settings |

<details>
<summary><strong>What’s new in 0.9.0?</strong></summary>

- **RomFS mods → Browse GameBanana** lets you find and install ZIP, RAR and 7Z mods. Choose [Use as → Variant](docs/en/GUIDE.md#native-cosmetic-variants) to keep the original driver or part alongside the mod. In the game, select the driver or press **X** on the part. Remote players see the original. Variants support up to four local players. Turn off CTGP and 5–8 player mode to use them.
- **Split-screen** adapts rendering to the number of players. The [5–8 player VS fix](docs/en/log/controllers.md) prevents a crash when quitting after a course change. Finish the game build update to apply it.
- To play without opening Spacewar, turn off **Steam integration** in **Settings → Launcher settings** and restart the launcher. On Linux, a non-Steam shortcut keeps its own ID when integration is off.

</details>

## Get help

Start with the [user guide](docs/en/GUIDE.md), [troubleshooting](docs/en/GUIDE.md#troubleshooting) or [Discord](https://discord.gg/Ge6uuhhd7s). This is a public test. First-use shader stutters and growing video memory use between courses are [known issues](docs/en/STATUS.md#open-items).

**If the game freezes, leave it open.** Choose **Support → Create report** in the launcher. Check the ZIP for personal information and screenshots. [Open an issue](https://github.com/Vnnc1/MK8-online/issues/new) with the steps to reproduce the problem and attach the reviewed ZIP. [How to capture a recurring problem with F10](docs/en/GUIDE.md#reporting-a-problem)

For stutters on Windows, select **Support → Debug mode → Performance**. Mention the course and whether the pause happened during loading or while driving.

## Contributing

[Build from source or send a change](CONTRIBUTING.md) · [Roadmap](docs/en/ROADMAP.md) · [Support the project on Ko-fi](https://ko-fi.com/vnnic)

## Credits and license

[**RatOne**](https://github.com/Vnnc1) created and maintains MK8-online. The project builds on SMM2Recomp (GPLv3) and LASRecomp (MIT). The Mii editor uses [FFL.js](https://github.com/ariankordi/FFL.js) (AGPL-3.0). The Windows installer includes FFmpeg (LGPL 2.1). Each release includes the FFmpeg source code.

[GPL-3.0-or-later](LICENSE) covers the project code. Contributors retain credit and ownership of their work. [Third-party components](docs/en/THIRD_PARTY.md) keep their [own licenses](docs/licenses).

This independent project has no affiliation with or endorsement from Nintendo or Valve. The license grants no rights to Nintendo’s code, assets or trademarks. Mario Kart and other names belong to their respective owners.

[release]: https://github.com/Vnnc1/MK8-online/releases/tag/v0.9.0
[setup]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-setup.exe
[portable]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-windows-x64-portable.zip
[appimage]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-linux-x86_64.AppImage
[tar]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-linux-x86_64.tar.gz
