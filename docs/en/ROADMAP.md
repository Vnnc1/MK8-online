# Open work and roadmap

**English** · [Português](../pt-BR/ROADMAP.md) · [Status summary](STATUS.md)

For what works and what to do when something goes wrong, see [known issues](STATUS.md#open-items). This roadmap lists outstanding tests and investigations. [How to help](#how-to-help)

## 0.10.1 release

The [package checks](log/launcher-install.md) covered fresh installs and upgrades from 0.10.0. A player finished a custom Grand Prix on Windows. Ubuntu passed the [custom cup checks](log/ctgp-dlc.md#extra-courses-and-arenas) with stock tracks in extra slots. Linux race tests are still pending for custom tracks with course-specific scenery and additional audio files.

- **Release follow-up.** Run the game on a PC with an Intel driver older than 31.0.101.2145 (#340, #426, #503) and prepare it on one where the translation closed with 0xC0000409 (#424, #509). Import a real cartridge copy converted to NSP (#279, #506).
- **Earlier fixes.** Check the graphics artifacts reported on Intel N97 (#491) and confirm the space recovered after a runtime update (#484). Retest the non-Steam shortcut in SteamOS Game Mode (#469) and compare two-player race speed at 1× and 3× after the [race-start checks](log/graphics.md#two-player-internal-resolution-441).
- **Network variants.** A live Infinity Worldwide race with variants passed on Windows. Test a live Rustendo race with variants and extend Windows–Linux coverage. Up to four local players can use the [selector](GUIDE.md#native-cosmetic-variants).
- **Controllers and split-screen.** With a physical controller, use the [launcher](GUIDE.md#the-launcher-with-a-controller) and take Player 1 back from the keyboard after the title (#422, #480). Then open the assignment menu with **+** after switching from five to three and seven to four players. Check the row count, then repeat the [two-course pause and quit test](log/controllers.md) with five to eight players.
- **Performance.** Compare **Dynamic** resolution on AMD, NVIDIA and the Steam Deck. Compare per-player refresh and race speed on more GPUs. [Parallel command recording](log/performance.md#local-split-screen) depends on player count and camera target.
- **Online flow.** Repeat the [Windows check](log/steam-multiplayer.md#verification) on Linux. Race on both services, return to local play and switch services without restarting. Verify that the launcher blocks connections with CTGP Deluxe or extra courses enabled.

## Multiplayer

- Finish a Steam race on two PCs with separate accounts. Check the invite, joining, results and reconnection to the same room (#32). Record any Steam DLL conflicts.
- Repeat the friend-room test across separate networks on Rustendo and Infinity. Note where the room appears and whether both PCs reach the race.
- Repeat the development build’s [Windows–Ubuntu LAN race](log/steam-multiplayer.md#verification) on more PCs. Check names and Miis in the lobby (#301). Test the public relay beyond loopback separately. With five to twelve instances, measure the effects of latency, packet loss and reconnection.

## Performance and graphics

- **Video memory.** Repeat cups and return to the menu. Compare active and reserved memory across pool block sizes. Isolate the possible Thwomp Ruins GP regression before changing the default for `MK8_RELEASE_POOL_TEXTURES`. See the [performance log](log/performance.md).
- **Lower-end PCs.** Compare Medium and Light beyond the UHD 620 and on two-core CPUs. Measure the race clock with and without frame skipping. Identify which end-of-frame copies the game still reads. Each cost about 1.3 ms on the UHD 620.
- **Stutter.** Compare the first and second runs on Dolphin Shoals. Separate shader preparation pauses from 25–45 ms spikes in new areas. Measure the GPU wait on exit.
- **Picture quality.** Reproduce water flicker (#374), lighting and shadow defects and the intermittent stadium sign glow. Compare identical scenes across races, replays and MKTV. [Graphics log](log/graphics.md)
- **Displays and GPUs.** Check fullscreen 4K and physical 32:9 displays with and without frame generation. Test DLSS on RTX, FSR 4 on RDNA 4 and solo without DLC on the reported RTX 4090. Confirm startup and memory failures on integrated GPUs (#5, #11, #17), the Vulkan warning (#326) and a Maxwell race (#157, #234, #246). The public build still requires Vulkan 1.3.

## Controllers, camera and audio

- Check F1, camera selection and framing in online Battle and with three or four local players. Include team modes and check that character selection still responds after controller assignment.
- Check for duplicate devices with Steam open, rumble during purple drift (#241), DualSense HD Rumble over USB and DSU motion (#377). Repeat motion tests on more controllers. [Controller tests](log/controllers.md)
- Test real 5.1 speakers. During the same run, verify picture, clock speed, input and saved progress after restarting.

## Installation and updates

- Prepare in Desktop Mode and complete a race in Game Mode on a physical Steam Deck. Check audio, controls and save reload. Repeat setup on immutable Linux with Distrobox and on Debian 13 (#232, #258, #298). [Linux guide](LINUX.md)
- Update from a published release in the launcher. Check data location, portable mode, Mii profiles, saves and the reporter’s DLC import (#257).

For earlier versions, see the [release notes](../releases/), [technical log](log/README.md) or [original roadmap by version](https://github.com/Vnnc1/MK8-online/blob/885a1a2784aa01d725b21f89523b5f692898f33d/docs/en/ROADMAP.md).

## How to help

1. [Install the launcher](../../README.md#download) and use files from your own console.
2. For a two-PC test, follow the [room guide](GUIDE.md#steam-rooms-with-friends). Tell us how you connected and where it stopped.
3. Use **Support → Create report** on each affected PC. [Review the reports](GUIDE.md#reporting-a-problem) before attaching them to an issue.
