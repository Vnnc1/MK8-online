# User guide

[Home](../../README.md) · **English** · [Português (Brasil)](../pt-BR/GUIDE.md) · [Español](../es/GUIDE.md)

**Development build · Mario Kart 8 Deluxe 4.0.1** · [Download](../../README.md#download) · [Linux and Steam Deck](LINUX.md)

> **Using the [0.9.3 download](../releases/0.9.3.md)?** For local play, open the arrow next to **Start game** and choose **Start offline**. For online play, select Infinity or Rustendo on **Play**, then **Start game**. Connecting from inside the game requires the development launcher and an updated game build.

- **First race** — [Requirements](#requirements) · [Install and play](#install-and-play) · [Mii](#mii) · [Controls](#controllers)
- **Play together** — [One screen](#split-screen) · [Connect in the game](#connecting-during-play) · [Online services](#which-server-to-use) · [Steam and LAN](#steam-rooms-with-friends)
- **Customize** — [DLC](#booster-course-pass-dlc) · [CTGP](#ctgp-deluxe-course-pack) · [Extra courses](#extra-courses-and-arenas) · [Mods](#romfs-mods) · [Variants](#native-cosmetic-variants) · [Fonts](#console-fonts)
- **Settings** — [Graphics](#graphics) · [F1 and audio](#in-game-menu-and-settings) · [Discord activity](#discord-rich-presence)
- **Manage files** — [Update, back up or uninstall](#updating-portable-mode-and-uninstalling) · [Import or restore a save](#importing-save-data)
- **Get help** — [Troubleshooting](#troubleshooting) · [Freeze or crash](#reporting-a-problem) · [Known issues](STATUS.md#open-items)

## Requirements

- **Windows x64** with WebView2. The launcher installs its own private **Python 3.12 x64**.
- **Linux amd64 (experimental)** with the libraries in the [Linux guide](LINUX.md). The launcher can download a private Python 3.12 if needed.
- A GPU and driver exposing **Vulkan 1.3 or newer**. No general minimum CPU/GPU specification has been qualified.
- Your own base game, the **4.0.1 update** and `prod.keys` from your console, or a supported extracted game folder.
- About **28 GiB free** for extraction and preparation (including a 4 GiB safety reserve), plus room for tools and caches. An SSD is recommended.
- Internet access to download tools and libraries on first use and to check for updates.

## Install and play

1. On Windows, run the installer. For the portable ZIP, extract it to a writable folder, keep `portable.txt` beside `Launcher.exe` and open the executable. On Linux, [open the package for your system](LINUX.md#install).
2. Open **Install → Game files** and choose the option that matches your files.
   - **Game packages** — Select the base game and 4.0.1 update as NSP or NSZ files. If the launcher can’t find `prod.keys` beside them, select your own file. You can also select your Booster Course Pass package.
   - **Already extracted folder** — Choose the folder containing `exefs`, `romfs` and `control.nacp` (or `control/control.nacp`). Check that the launcher detects **4.0.1**. The update must already be applied.
3. Choose **Prepare game**. The launcher downloads tools and builds the game locally. If it stops, **Try again** reuses completed work.
4. [Create or import a Mii](#mii) and wait for preparation to finish. To keep play activity private, [turn off Discord Rich Presence](#discord-rich-presence) before starting.
5. Choose **Play → Start game**. At the title screen, press a controller button or **K** on the keyboard. Local races need no account. If you already joined a room, the game uses that room.

**Imported the Booster Course Pass?** New imports turn on automatically after verification. Check **Play → Additional content → Booster Course Pass**. If the switch is unavailable, choose **Show log**. [DLC help](#booster-course-pass-dlc)

<details>
<summary><strong>Language, file checks and tool logs</strong></summary>

**Stop game** asks the game to close normally. The launcher opens on **Play** next time if the build is current.

**Language:** the launcher and installer offer English, Português (Brasil) and Español (**Language / Idioma**). The game's language is set separately, in **Play → Language**.

On Windows, **Auto** follows your Windows display language and falls back to English if the game doesn't support it. To override it, choose a language and restart the game.

Use the 4.0.1 update. A cartridge copy converted to NSP is accepted when every extracted file matches 4.0.1. The launcher doesn’t import XCI or XCZ files directly, and other game versions are unverified. An extracted copy can use system fonts.

**Install → Prepare game → Tools** shows tool progress and logs and lets you install tools separately. On Windows, CPython comes from the pinned official NuGet package. The launcher verifies the archive and dependency hashes and tries a second source if the pinned Zig download fails on Windows. Keep your antivirus enabled.

</details>

## Mii

1. Open **Mii profile**. Wait for the first download or expand **Use a local file** to select your own Mii library.
2. Enter a name (1–10 characters), choose **Create Mii** and customize your Mii. To use an existing profile, select **Import Switch Mii (.charinfo)** instead.
3. Choose **Save Mii** after editing. The launcher prepares the in-game models. Wait for **Play** to unlock.

Select the active Mii at the top of the page. To move it to another PC, save your edits and choose **Export .charinfo**.

**Missing faces in the game?** Close the game and reopen **Mii profile** so the launcher can prepare missing models. Wait for preparation to finish before playing again. The editor can show a face even when the game models are missing.

<details>
<summary><strong>Mii library, 3D preview and amiibo</strong></summary>

On first use, the launcher checks and caches `AFLResHigh_2_3.dat` from an Internet Archive copy of the former Miitomo library.

If the 3D preview is unavailable, you can still edit and save using the numbered options. On Linux, if the WebKit page crashes, the launcher reloads once with WebGL off for that session. Unsaved edits may be lost.

To read your own amiibo `.bin` files, open the game's **amiibo** screen and choose **Scan amiibo (F2)**. Pick one file or a folder. Racing Suits unlocked in this menu are stored in the game's save.

</details>

## Discord Rich Presence

**Discord Rich Presence** is on by default. If Discord desktop is running and activity sharing is allowed, it can show elapsed time, the menu or lobby, course, mode and player count. Even a local race can appear on Discord.

To hide this activity, turn off **Settings → Launcher settings → Discord Rich Presence** before starting the game. Changes apply on the next launch. If the switch is unavailable, check whether `MK8_DISCORD_APP_ID` is invalid or set to `0`.

## Controllers

At the title screen, press a button on the controller you want for Player 1 or press **K** to use the keyboard. A mouse click keeps the current controller. Return to the title screen to change it. If Player 1 is on the keyboard and you play alone, press a button on the controller in a menu or during the race to use it. The keyboard keeps working.

**Default keyboard controls**

- **K / J** — A / B (confirm or accelerate / back or brake)
- **W A S D** — left stick. Use **A / D** to steer.
- **Q / E** — L / R (use an item / hop or drift)
- **Enter** — + (pause)
- **F1** — settings. During a local multiplayer race it opens the regular pause menu.

To change a binding, open **Settings → In-game settings → Controls** in the launcher. Select an action and press the new key or button. **Esc** cancels. Use **Bind Tab** to assign Tab. Save before launching again.

### The launcher with a controller

Move with the D-pad or left stick. **A** selects or adjusts, **B** goes back, **LB/RB** switch tabs and **LT/RT** switch subtabs. The bar at the bottom shows the buttons of the last controller you used. On PlayStation, **×** selects and **○** goes back. On Switch, **B** selects and **A** goes back.

To choose which buttons the bar shows, or to turn this off and hide the bar, open **Settings → Launcher settings**.

### Split-screen

1. For five to eight players, turn on **Settings → In-game settings → Experimental → 5–8 player local split-screen**, save and restart the game. Leave it off for two to four players.
2. Choose **Multiplayer** and the player count. On the way to character selection, join with **L + R**, **SL + SR** on a single Joy-Con or **Enter** on an available keyboard. Only one player can use the keyboard directly.
3. Player 1 confirms with **OK**. For five to eight players, everyone else joins again in order on the first visit after the title screen.

<details>
<summary><strong>Pair or split Joy-Cons and reassign players</strong></summary>

Press **SL** or **SR** to play with a single horizontal Joy-Con. With one left and one right, a face button selects the pair. With multiple halves connected, hold **L** on the left and **R** on the desired right controller, then release both.

**Reassign controllers.** At character selection with two to eight local players, press **+** on Player 1’s controller or the key mapped to Start. With two to four players you can also click **−/+**. Select a row to assign a spare controller or swap two players, then choose **Apply**.

**Splitting a pair of Joy-Cons:** in the controller menu, select the player who will receive a half and hold **SL + SR** on that Joy-Con. **Apply** splits the pair and **Cancel** keeps it. Each half then controls its own player. A Pro Controller and the keyboard can be mixed with Joy-Cons in any order.

**Keyboard Splitter on Windows:** MK8-online has one native keyboard slot. If a key moves two players, open the controller menu at character selection and choose **Clear all**. Press the mapped **L + R** on each of the two virtual controllers, in player order, then choose **Apply**. This removes the native keyboard assignment, so only the virtual controllers send input to those players.

</details>

<details>
<summary><strong>Wii controllers, Steam Input and reconnecting</strong></summary>

**Wii controllers on Windows.** Press the controller’s red **SYNC** button, then choose **Settings → Launcher settings → Pair controller**. Rumble is disabled on Wii Remote and Wii U Pro Controller. Release any buttons held during reconnection before pressing them again. Hold the [Wii Remote Plus](log/controllers.md#wii-remote-plus) sideways with the D-pad on the left. Press **2** to confirm and **1** to go back.

SDL-compatible controllers, the keyboard and Switch controllers are supported. Steam Input can stay enabled for Spacewar when playing solo or in a Steam room; an idle virtual Steam controller leaves the player slot free for a physical controller detected through Windows GameInput.

**Disconnects:** in a local split-screen race, a disconnected player's controls go neutral and others keep racing. An identifiable controller returns to its slot on reconnect.

In an active solo race, if the only assigned controller disconnects, you can reconnect it wirelessly or connect a different controller to take over Player 1. This also works when USB and Bluetooth report different device identities. Explicit player assignments and paired Joy-Cons retain their reservations.

</details>

<details>
<summary><strong>Stick calibration and controller test</strong></summary>

Under **Controls → Stick dead zone**, choose 0–50% to ignore small movements near the center of both sticks. The setting applies to all controllers and defaults to 10%. You can change it in the launcher or in the F1 menu during play.

Under **Controls → Calibrate sticks**, release both sticks on the first gamepad and select **Start**. A paired set of Joy-Cons counts as one gamepad. After half a second the game samples peak radial drift for two seconds, rounds up and adds one percentage point. Select **Apply** to set the shared dead zone for all gamepads. Retry if the result exceeds 50% or there were too few samples.

**Controls → Controller test** shows buttons, triggers and sticks on the first SDL gamepad. Inputs still navigate the menu. **Interface → Reduce menu motion** skips F1 page slides and selection pulses.

</details>

<details>
<summary><strong>Rumble and DualSense USB setup</strong></summary>

**HD Rumble** works on the original Switch Pro Controller, individual Joy-Cons and one identifiable pair of official Bluetooth Joy-Cons. Windows also has an optional USB mode for DualSense controllers. Other controllers use standard SDL rumble.

The analog stick dead zone defaults to 10%. **Rumble intensity** defaults to 25% for standard rumble and Nintendo controllers, and 50% for DualSense HD over USB. A saved slider value applies to all players, including when you change modes. Set it to 0% to mute all controllers. Earlier On and Off selections carry over to 100% and 0%.

**DualSense HD Rumble over USB (Windows)**

DualSense HD Rumble is off by default. The launcher downloads the library only after you enable it.

1. Connect the DualSense with a USB data cable. Keep its playback device enabled in Windows. Leave your usual speakers or headphones selected for game audio.
2. In **Settings → In-game settings → Controls**, turn on **DualSense HD Rumble (USB)**, save and start the game. If you enable it in **F1 → Settings → Controls** during play and see **Pending**, close the menu to save. Choose **F1 → Quit → Return to Launcher**, then start the game again. **Restart Game** stays in the same process and leaves setup pending.
3. On the first enabled start, the launcher downloads [RenHDrum 0.8.0](THIRD_PARTY.md) from GitHub (about 1 MB) and verifies its size and SHA-256. It reuses the verified copy offline and across game rebuilds. The launcher can stay open.

**Pending** and **Setup failed** both keep standard rumble at its usual 25% default. **On** means the launcher verified RenHDrum for this session. The default then becomes 50% for DualSense USB HD. A saved slider value, including 0%, always takes priority. If setup fails, leave the option selected, quit to desktop and start the game through the launcher with internet access to retry. Once the library is loaded, switch HD off and on in F1 to compare both modes during the same session. Turning it off leaves the cache in place.

If you only feel standard rumble, check that the cable carries data, Windows exposes the controller's four-channel 48 kHz audio device and a remapper or Steam Input is not hiding the physical controller. Check **Rumble intensity** and look for `[RenHDrum] DualSense USB ready` in `game.log`. If the launcher option is disabled, update the Windows game build. Bluetooth uses standard rumble. This mode sends vibration to the grips only and leaves the controller speaker and adaptive triggers alone.

</details>

<details>
<summary><strong>Motion steering and external sensors</strong></summary>

**Motion steering:** connect a controller that exposes a gyroscope and accelerometer to SDL. In the race pause menu, press **Y** to enable **Tilt Controls**, then hold the controller like a steering wheel.

For an XInput controller with a local Cemuhook/DSU server, keep your existing button mapping. Close the launcher, set `MK8_DSU=1:0` in its environment and reopen it. This pairs player 1 with server slot 0 at `127.0.0.1:26760`. The format is `player:slot[:port]` with one player from 1–4 and one slot from 0–3. Enable **Tilt Controls** as above. Native SDL sensors and Steam motion take priority. Remove the variable and restart to disable DSU.

On Windows, the game can read motion from one Bluetooth Switch Pro Controller while Steam Input handles its buttons and sticks. The motion reader starts automatically. If the controller disconnects, reconnect it through Bluetooth to resume steering. If motion is unavailable with your setup, you can select **Disable Steam Input** in the game's **Properties → Controller** in Steam and restart to use the native controller. [Steam Input report #164](https://github.com/Vnnc1/MK8-online/issues/164)

</details>

## Connecting during play

1. Select **Online Play** for one or two players, or choose online ghosts in Time Trials. Opening a solo Time Trial keeps you offline.
2. If you haven’t set a default and only one account is signed in, the game uses that account. To pick a preferred service before playing, go to **Online**, choose [Infinity](#infinity-account) or [Rustendo](#rustendo-account) and select **Set as default**. If both accounts are signed in with no default, the launcher asks you to choose.
3. Stay in the game during **Connecting…**. If **Continue in the launcher** appears, sign in if needed and select **Connect to Infinity** or **Connect to Rustendo**. The same game continues. Press **B** while waiting or choose **Cancel** in the launcher to back out.

Return to the game's main menu to disconnect. You can then keep playing locally, switch accounts or sign out. While you play on Infinity, other launcher windows can’t change that account. Closing the launcher window during this type of session minimizes it so it can handle sign-in and keep the connection alive.

## Which server to use

- **On one PC** — [Set up split-screen](#split-screen). No online account is required.
- **Worldwide** — Select **Online Play** in the game. To set up an account ahead of time, open **Online** in the launcher and choose [Infinity](#infinity-account) or [Rustendo](#rustendo-account).
- **With Steam friends** — [Create or join a room](#steam-rooms-with-friends) in the launcher. The game uses [LAN Play](#lan-play) for these rooms.

Disable **Extra courses** packs, including packs with only Battle arenas, before connecting. In 0.9.3 also disable CTGP Deluxe. Development builds can test [CTGP with friends](#private-ctgp-rooms).

Opening **Online** checks how quickly Infinity in São Paulo and Rustendo in Falkenstein respond. The launcher recommends the faster service. A server's distance matters most when joining rooms. During a race, the distance between players matters more.

The check opens a connection to each game server without sending account information. Results are cached for 30 minutes. Local play alone does not trigger these checks.

## Infinity account

Signing in joins the Infinity Discord server. You must stay in that server to play, accept its rules and have a Discord account at least seven days old.

1. Open **Online → Infinity → Sign in with Discord**. Check that the browser and launcher show the same code. If no browser opens, choose **Copy link** and paste the address into one.
2. Accept the rules and choose a gamertag if asked.
3. If the game is waiting, choose **Connect to Infinity**. Otherwise, select **Online Play** in the game.

The launcher selects an available official server unless you already chose one. To change servers, select **Use this server**. A full server puts you in line when the game requests a connection. You can check your position and cancel under **Online → Infinity**.

<details>
<summary><strong>Change servers, see rooms and sign out</strong></summary>

Official servers appear first. Expand **Community servers** to see other options. The launcher remembers your server choice until you sign in again.

In an Infinity session, choose **F1 → Online → Open Infinity** to see who is on the server, the rooms anyone can join with the course being raced, your own room with its Room ID, and your friends. A room for friends is listed only for who is in it. To join a race or a friend, use **Online Play** in the game. A server older than DeluxeKartMP 0.3.0 does not list its rooms there.

Infinity games on this computer share the account. Signing out affects all of them. The launcher stores the account encrypted for your Windows user or in a file restricted to your Linux user.

</details>

## Rustendo account

Rustendo is our own online server, still **experimental**. Expect bugs and disconnects. Its server is in Falkenstein, Germany. You need an account at [rustendo.network](https://rustendo.network) with a confirmed email.

1. Open **Online → Rustendo** and choose **Sign in to Rustendo**. The sign-in opens in your browser; if you closed it, choose **Open the browser again**. If no browser opens, choose **Copy link** and paste the address into one.
2. If the game is waiting, choose **Connect to Rustendo**. Otherwise, return to the game and choose **Online Play**.

In a Rustendo session, **F1 → Online** shows your player name. Choose **Open Rustendo** to check your friends. Rustendo does not list rooms here.

Your Rustendo friends show up in the game, but joining a friend's room from the friends list doesn't work yet. **Sign out of Rustendo** forgets the account on this computer. It is saved encrypted for your Windows user, or in a file only your user can read on Linux.

## Steam rooms with friends

For a standard room, each PC needs the same game version (4.0.1) and DLC setting, CTGP and extra courses off, a Mii and a signed-in Steam account. Turn on **Settings → Launcher settings → Steam integration**. Steam displays **Spacewar**, its test app. The launcher looks for a compatible Steam library in installed games.

1. As host, choose **Online → Steam → Create room**, then **Invite** next to a friend under **Steam friends**, or use **Invite through Steam**. The host's game opens and creates the LAN room.
2. **Friend:** accept the invite in the launcher (**Accept**), in Steam chat, or with **Join** under the friend's room, and choose **one or two local players**. The game opens the LAN room list and joins; with two players, the second one registers and picks a Mii first.
3. Everyone picks a character and kart; the host sets the rules.

### LAN Play

If automatic entry stops, keep the Steam room connected. At the main menu hold **L + R** and press the **left stick**. Select **LAN Play**. The host chooses **Create Room** and guests select that room in **Lobby**. This shortcut reveals the menu. It does not send an invitation or connect separate networks.

<details>
<summary><strong>Missing friends, Steam library errors and Spacewar</strong></summary>

**Known limits.** If your friend's launcher is closed, Steam may try to open Spacewar. Open the launcher and use **Join** instead. The [two-PC Steam test](log/ctgp-dlc.md#private-ctgp-rooms) used a private CTGP room on the same home network. Reconnecting after a disconnect still needs testing.

**Steam library.** The Steam client alone may lack the library the launcher needs. The launcher checks the configured path, the data folder, the executable folder and installed Steam games until it finds a compatible library. If none works or you see a missing `SteamAPI_SteamFriends_v017` error, set `MK8_STEAM_DLL` to the full path of a compatible 64-bit `steam_api64.dll` (Windows) or `libsteam_api.so` (Linux) from a trusted installed game. Restart the launcher.

You can play without opening Spacewar. Turn off **Settings → Launcher settings → Steam integration**. If Steam is already connected, restart the launcher. Turn integration back on to use Steam rooms.

</details>

## Booster Course Pass DLC

**Already imported it?** Check **Play → Additional content → Booster Course Pass**. If you imported it in 0.9.0 and it’s still off, turn it on here. Since 0.9.1, a verified import or reinstall enables the pass. Updating without a package keeps your choice. The optional file field can be blank even when the courses are installed.

To add it later, select your Booster Course Pass v65536 NSP or NSZ and your keys if needed. Choose **Import DLC NSP/NSZ…**, then wait for verification. Choose **Show log** to check the result. If verification fails, leave the switch off to play the base game. **Reinstall or select another NSP/NSZ** lets you retry without removing a working installation.

## CTGP Deluxe course pack

CTGP Deluxe 1.1.1 targets MK8 3.0.3. MK8-online adapts its course resources to 4.0.1 without running the original plugin. Compatibility is incomplete: track-specific bugs, graphical defects and performance drops remain.

1. Download CTGP Deluxe from [ctgpdx.com](https://www.ctgpdx.com/download) (personal use) and extract it.
2. **Play → Additional content → CTGP Deluxe**: choose the extracted folder (the one with `atmosphere/`) and click **Import CTGP…**. On the same disk as the data folder it takes seconds and no extra space (hard links). Choose where the courses go:
   - **16 new cups (default)** — all 64 courses on two more cup pages (L/R), with their own names, images, music and icons.
   - **Replace the base game's cups** — 48 courses, +16 with the DLC.
   - **Replace the DLC's cups** — 48 courses next to the 48 originals; needs the Booster Course Pass.
3. In **Play → Additional content → CTGP Deluxe**, turn on the switch after the launcher verifies the import. A new import starts disabled. Turn it off to play the original game. With CTGP on, the game uses its own saves, created once as a copy of yours.

**Start offline** keeps your DLC setting and allows other RomFS mods. CTGP's own menus and random button are unavailable. Staff ghosts belong to the original courses. Online ghosts require turning off CTGP so custom times stay local. MK8-online does not distribute CTGP.

### Private CTGP rooms

**Experimental, development build only.** Everyone needs a Mii, game 4.0.1 and the same CTGP Deluxe 1.1.1 files. Rebuild the game if your game library predates mixed course voting. Updating only the runtime keeps the old voting code.

In **Play → Additional content**, disable **Extra courses**, import CTGP and enable it. Choose the same layout on every PC.

- **In 16 new cups** adds all 64 CTGP courses on pages three and four. With the Booster Course Pass enabled on every PC, you can vote for any of 160 courses. With it disabled on every PC, you have 112. Pick a CTGP course directly. On page four, choose one of the first four cups. The remaining slots are empty and can show an old DLC notice. **Random** draws from the game's own courses. Everyone loads the winning player's version, even when two courses share a number.
- **In place of the base game's cups** keeps the original private-room option with 48 CTGP courses. Disable the Booster Course Pass for this layout.

Open **Online → Steam** on both PCs and choose one method.

- **Steam invites.** Sign in to Steam and enable Steam integration. Keep both launchers open. The host selects **Create room** and invites the other players directly. Accept the invitation in the launcher to start the game. The room does not appear in the friends list.
- **Same network.** Expand **Play on the same network without Steam**. Select **Host LAN room** and share the code privately. Guests paste the code and select **Join**. Once connected, each player selects **Play in room**. If the host doesn't respond, check whether the host's firewall allows the launcher on your local network or try switching hosts.

The launcher checks the entire pack when connecting and again before launch. On slower storage this can take a few minutes. Wait for everyone to join before starting the race.

Other RomFS mods stay off for the session. Progress goes to the CTGP save. Layouts that replace DLC cups remain offline.

**Friends via Rustendo (experimental).** Update the launcher, prepare the game again and use **In 16 new cups** with the same CTGP files and DLC setting on every PC. Choose **Start game → Online Play**, connect to Rustendo and open **Friends**.

1. The host chooses **Create Room**, displays the five-digit room ID with **−** or **+** and shares it privately.
2. Have the ID ready. Other players choose **Search by Room ID** and enter the five digits, even if the keyboard asks for a name. Clear any previous ID before entering a new one. This worked on our local Rustendo server when **Join** on the friend's card was unavailable.
3. Join before the vote ends. On Rustendo, the host closes the room when the winning course is decided. If the room is closed, try **Search by Room ID** again with the same ID when the group returns to course selection or the lobby. A spectator who missed the vote may see the original track.
4. With at least two racers, turn past the DLC page to vote for a CTGP course. If the group or packs do not match at voting time, the game falls back to the original course. Check the course on the loading screen before counting the result.

**Rustendo room check.** The game sets a password automatically when you host with CTGP enabled. Guests only need the five-digit room ID. If you see `2618-0545`, check that everyone has rebuilt the game, selected the same CTGP pack with 16 added cups and matched the host’s DLC setting. The password checks compatibility. Keep the room ID private.

Public races keep the original courses. Other RomFS mods are off for this launch. With CTGP enabled, only Rustendo is available for Online Play. To use Infinity, turn off CTGP and restart the game. Your default service stays the same.

**If someone disconnects**, their kart can still score points, even without CTGP. Check the finishers before recording league standings. If the host exits mid-race, the group may have to create a new room. Until we test the live Rustendo service, use LAN or Steam for scheduled races.

<details>
<summary><strong>Updating a pack imported before 0.7.1</strong></summary>

If you imported the pack before 0.7.1, choose the same extracted CTGP folder with **Import again…** to refresh the cup colors, course music, localized names and console labels. Your CTGP save is kept.

</details>

## RomFS mods

Close the game and open **Play → Additional content → RomFS mods**. Use trusted mods for 4.0.1 that change game assets. Executable patches, cheats and plugins are unsupported. Use only cosmetic changes online.

1. **Get a file.** In **Browse GameBanana**, choose a category, open a listing, check its requirements and select **Download**. If you already have a ZIP, RAR or 7Z, skip this step.
2. **Install it.** Choose **Install from file**, pick the archive and confirm the name or folders. A download alone does not install a mod. New mods start disabled.
3. **Choose how to use it.** For a character skin that keeps the original, choose [Use as → Variant](#native-cosmetic-variants). For courses, choose [Extra courses](#extra-courses-and-arenas) to keep the originals. **Replacement** changes the asset everywhere on your PC.
4. **Enable and play.** Turn on the mod and start the game. For a variant, select the original driver or press **X** on the original kart, tire or glider. Use **L/R** to change driver pages.

**Missing a choice?** Check that the original is unlocked and the mod is enabled. Variants support up to four local players. Turn off 5–8 player mode and conflicting menu replacements. CTGP on its own disables variants. The [extra courses preview](#extra-courses-and-arenas) can combine them with CTGP. Mii outfits are unsupported.

<details>
<summary><strong>GameBanana categories, downloads and manual installation</strong></summary>

**Browse GameBanana** opens the public MK8 Deluxe catalog from **Play → Additional content → RomFS mods**. Opening it contacts GameBanana for listings and previews. Searches send the title and filters. You can still use local mods offline.

1. Choose **Mods → Skins → Characters** and a driver, **Courses** for track mods, or **Sounds & music → Soundtrack** for music. Categories come from GameBanana and keep their original names. Use the category menu in a narrow window.
2. Search within the current category, sort the results or change pages. **Search by track name** fills the title search. It can miss uploads that omit the name or use a different spelling.
3. Open a listing and check **View on GameBanana** for requirements and author instructions. Choose **Download** next to the file you want. **Open downloads** shows the `gamebanana/` directory inside the launcher data folder.

The launcher downloads ZIP, RAR and 7Z files up to 4 GiB with completed, clean GameBanana checks. It verifies size and checksum and keeps at least 4 GiB free. These checks cannot guarantee safety or compatibility. Use trusted authors and check that the mod supports RomFS on 4.0.1. An identical download is reused. If a different file has the same name, move it aside before retrying.

Use an unencrypted, single-volume ZIP, RAR or 7Z. It can contain `romfs/` or folders like `Driver/`, `Audio/` or `Model/` inside a wrapper. RAR and 7Z need the system archive reader. If it’s missing, use ZIP or **Open mods folder** and place files under `<mod name>/romfs/`.

</details>

<details>
<summary><strong>Collections, search, load order and crash recovery</strong></summary>

When an archive contains several `romfs/` folders, **Choose mods from this pack** replaces the name field. Filter by folder or section and use **Select visible** to add the matches to your selection. The picker counts checked folders hidden by the filter. **Install** includes them and **Clear selection** clears them too. Each folder gets its own switch. The picker adds a number to repeated names and shows how many of the 128 slots remain. Disabled mods use slots too.

On builds with the native selector, leave **Use drivers as variants** checked to offer compatible driver replacements alongside the originals. Clear it to use those folders as ordinary replacements. Enable the mods you want after installation. A collection with a single `romfs/` folder installs as one mod. Choose its drivers after installation under **Use as → Variant**.

Use **Search installed mods** to find a mod by name. Select **Enabled only** to narrow the results to active mods. The numbers still show the full load order. Clear the filters to reorder mods if any rows are hidden.

Use the table to enable, rename, delete or reorder mods. Changes take effect at the next launch. Mods lower in the list take priority when they replace the same file.

After a crash, the launcher can test ordinary replacements offline up to the title screen. It disables the mods it isolates and offers **Open log**. If it cannot isolate the cause, or if the report includes a variant or extra course, it disables the flagged mods together. Re-enable them one at a time to narrow down the cause.

A replacement that changes `UI/cmn/common.sarc` or `menu.sarc` can disable the native Menu entry. Agree on manual mods with Steam friends. Use the dedicated importer for CTGP.

</details>

### Extra courses and arenas

**Development builds only.** Prepare or update the game with this launcher to add compatible RomFS courses alongside the originals. Version 0.9.3 supports ordinary replacements and the separate CTGP importer.

1. In **RomFS mods**, click **Replacement** next to the installed pack. Choose **Use as → Extra courses**.
2. Select the courses to keep. Search by cup, course or **Battle arena**. Edit names if needed, save and enable the pack.
3. Start the game offline. Press **L/R** on the cup screen in Grand Prix or VS Race, or on the arena screen in Battle. In VS and Battle, set **Courses** to **Choose** to pick a specific course.

The game fills empty slots with originals. Courses based on DLC slots need the Booster Course Pass enabled. Time Trials keep the original courses and ghosts. Disable extra course packs before joining a room or going online.

Each course lineup starts with a copy of your regular save. Changing the selection or pack order can switch saves. Disable the packs and CTGP to return to your usual progress. Keep the `save-tracks-…` folders under **Open active saves** to reuse a lineup.

<details>
<summary><strong>Combining packs and troubleshooting</strong></summary>

- Up to 48 extra cups fit across four pages. CTGP Deluxe uses 16 of those. To use both, import CTGP with the default 16 new cups. Battle has room for eight extra pages.
- Packs that use the same original slot can coexist in different cups or on different arena pages. A missing thumbnail uses the original picture.
- If another mod replaces the course menu or object table, the launcher names the mod and file. Disable that replacement and try again.
- If the launcher reports a missing track object, reinstall the complete pack, including its `Data` and `MapObj` folders. If two packs define the same new object differently, enable one at a time.
- This mode skips global changes such as menu replacements and trophies. Packs that depend on code patches or a different game version may look wrong or stop loading. Disable the affected course and restart.

</details>

### Native cosmetic variants

A variant keeps the original stats and unlocks. In a network race, each PC shows its own local players’ choices. Other PCs see the original drivers and parts, even if they have the same mods. Ordinary replacements still apply to everyone on the PC that installed them.

Open **Use as → Variant**. Choose the drivers or colors you want, edit names if needed, save and enable the pack. For separate portraits, voices or thumbnails, set the second pack to **Add-on**, choose its target and enable both packs. Restart the game from the launcher after changing variants.

<details>
<summary><strong>Pack names, matching assets and older installations</strong></summary>

If your build predates the selector, use **Install → Update build**. Existing replacements stay active until you change **Use as**. Later changes only require restarting the game from the launcher.

The importer looks for portrait PNGs next to each driver’s `romfs/` folder. For a single model, it can match `tc_Chara_…^l.png` (selection), `tc_MapChara_…^l.png` (minimap) and `tc_edChara_…^l.png` (results), including numbered colors. Matching PNGs in `romfs/UI/` take priority over embedded portraits. Each missing portrait uses a generic icon. The original files stay intact. If the full set exceeds the menu budget, the launcher tries 96- and then 64-pixel selection thumbnails. If it still cannot fit, disable some variants.

The selector compares the pack’s menu archives with your 4.0.1 files. It uses changed names and portraits for compatible models and colors while keeping the original menus and other drivers intact. Each driver can have a different portrait for selection, the minimap and results. Linked add-ons take priority for the assets you select.

A name you enter for a driver takes priority. Clear it to restore the suggested name. The launcher checks your language, then English. If the pack supplies no changed name, a collection uses the pack name and the original driver or color. A single model shared across slots keeps one pack name unless you give the choices different names.

Keep the original filenames for DLC drivers. The selector recognizes `Driver/DrvChr01.szs` through `Driver/DrvChr08.szs` and the corresponding numbered suit and voice files. For example, a mod with `Driver/DrvChr08.szs` appears under Pauline.

Disable a mod to hide its choices. Switch back to **Replacement** to apply all its files globally. The launcher remembers the variant settings and keeps links when you rename a mod. Keep unrelated replacements in a different folder because the selector reserves the entire pack. Existing `variant.json` files still work.

If an older setup reports a duplicate variant ID, leave only one of the conflicting variants enabled and check its add-ons before playing. Renaming a folder preserves its ID.

</details>

## Console fonts

By default, dialogs use substitute fonts (Segoe UI before Arial on Windows). To use fonts dumped from your own Switch:

1. With homebrew working, put the `.nro` from [SharedFontDumper releases](https://github.com/simontime/SharedFontDumper/releases) under `switch/` on the SD card and launch it from the Homebrew Menu. Press **A** to extract individual TTF files, then **+** to exit.
2. Copy the SD card's `fonts` folder to your PC.
3. In **Play → Additional content → Game fonts**, use **Import Font Folder**. `FontStandard.ttf` or `nintendo_udsg-r_std_003.ttf/.bfttf` is required; regional/button fonts are optional.

The **Use imported fonts** switch selects the console fonts. Turn it off to use the system font and keep the imported files. Changes apply on the next launch. Combined `shared_font.bin` dumps and firmware archives are not accepted.

## Graphics

Close the game, open **Settings → In-game settings → Image** and choose **Graphics quality**.

- **Original** — Start here. The default aspect ratio is 16:9.
- **Medium** — Try this first if races slow down. Renders at 75% and upscales with FSR 1.
- **Light** — Renders at 50% with FSR 1 and disables bloom.

Medium and Light can skip view updates to help maintain game speed. Changing individual options can switch the preset to **Custom**. Choose **Save settings** and launch the game.

<details>
<summary><strong>Ultrawide, camera distance and bloom</strong></summary>

**Aspect ratio:** Original 16:9, Stretch, or **Ultrawide (experimental)**. On Windows, Ultrawide shows more of the course between 16:9 and 32:9 and keeps the HUD proportional. With one local driver, it supports Time Trial, Grand Prix, local VS with or without teams, all five local battle modes and online Worldwide VS. Spectating, split-screen and replays keep their 16:9 framing. Click **Save settings** before starting the game.

**Driving camera distance:** 75% to 150% (100% is the original). It moves the forward and rear driving cameras in those same races. The opening close-up keeps its original distance.

**Bloom:** on by default. Turning it off removes the glow around bright surfaces while the lights themselves stay lit.

</details>

<details>
<summary><strong>Resolution, FSR and DLSS</strong></summary>

**Window size** sets the starting size in windowed mode. Choose a preset from 25% (320×180) to 100% (1280×720, the default) under **Image** in the launcher or **F1 → Settings → Display**. Save and relaunch the game. You can still resize the window by hand or press F11 for fullscreen.

**Internal resolution** controls how many pixels the game draws. At 2×, it renders at 3840×2160 even in a 1080p window. Check the last session in Settings to see the input and output sizes.

**Dynamic** draws fewer pixels while a race slows down and more again once the graphics card has room. PCs with integrated graphics start with it until you choose a resolution.

**Upscaling:** choose a lower internal resolution such as **75%**, then a method:

| Method | Availability |
| --- | --- |
| Bilinear, FSR 1 | Built in |
| FSR 3.1.6 | Optional component |
| FSR 4.1.2 | Optional component, compatible RDNA 4 GPUs |
| DLSS Super Resolution | Optional component, compatible RTX GPUs |

Optional components are downloaded from the vendor after you accept their terms in the launcher. The panel shows the method and dimensions reported by the game; actual input dimensions can be rounded to fit the game's render targets. If a provider is rejected, the game falls back to built-in scaling. In game, **F1 → Settings → Graphics** lists the same methods; reopen the game through the launcher to load a different temporal provider.

On Linux, the temporal upscalers and FSR 3 frame generation are built on your PC from the vendor SDK on the launcher's **FSR** page after you accept the license. Open that page from the sidebar or the link below the upscaler under Image, then select **Upscaling → Version**. To test temporal upscaling by itself, turn **Frame generation** off and restart the game.

</details>

<details>
<summary><strong>Split-screen, frame generation and the FPS counter</strong></summary>

See [split-screen setup](#split-screen) to enable five to eight players.

When upgrading from 0.8.1, complete **Install → Update build** for the [5–8 player VS fix](log/controllers.md). This keeps players five through eight registered between races and fixes a crash when quitting from pause after a course change.

**60 FPS in 3–8 player split-screen** controls how often each view updates. With the default setting off, each view targets 30 FPS. Races with five to eight players alternate between views 1–4 and 5–8. Enabling 60 FPS targets an update for every view on every frame and increases GPU load. Adaptive frame skipping can still reduce that rate under load.

**Frame generation (experimental, off by default):** interpolates one image between rendered frames. This increases the output rate without speeding up the simulation. It needs a high-refresh display and GPU headroom, and does not remove shader stutters.

**FPS counter:** shows game FPS, output FPS and milliseconds per game frame.

Before racing, turn on **F1 → Settings → Interface → Show FPS**. **Per player** compares the average camera update rate to the target. For example, 30 / 60 Hz means about 30 updates per second per view at a target of 60. Generated frames are excluded. If the option is missing, update the build.

</details>

## In-game menu and settings

- **In the game** — Press **F1**, **Home/Guide** or **Back + Start**. Use **L/R** to switch sections and **B** to go back. Changes save automatically. In a local multiplayer race, F1 opens pause. Change shared settings before racing.
- **In the launcher** — Close the game and wait for preparation to finish. Use **Settings → In-game settings** and select **Save settings**. **Reload from game** reads changes you made in F1.
- **To restart** — **Quit → Restart Game** restarts in place. If an option needs a new launch, choose **Return to Launcher** and start again. **Quit to Desktop** closes both windows when the launcher is running.

To change the camera for one player, open kart stats or pause, then tilt that player’s right stick left or right. Choose third person (default) or first person from the vehicle or character. Click the player’s camera panel or press the stick on a sideways Joy-Con to cycle through views.

<details>
<summary><strong>Audio, display and frame timing</strong></summary>

- In the launcher, **Settings → In-game settings → Audio → Movie audio** enables the soundtrack in the base game’s credits.
- **Audio → Course music** — Turn this off to mute track and Super Star music while keeping sound effects.
- **Audio → Audio Output** — Stereo is the default. The experimental 5.1 mode falls back to stereo when six channels are unavailable. **Auto** requests 5.1 if SDL reports at least six channels. Reopen the game from the launcher to apply your choice.
- **Advanced → Frame skipping** — Turn this on to reuse previously drawn views when a solo or split-screen race falls behind. It’s off by default.

In native **F1 → Settings**, choose the monitor and presentation mode under **Display** and the output under **Audio**. Close the game and reopen it from the launcher to apply these preferences and **Graphics → Anisotropic filtering**. Monitor numbers follow SDL enumeration and can change on reconnection. Audio devices with identical names share an entry. If a selected output is unavailable, the game tries the system default. Automatic presentation prefers Mailbox. VSync uses FIFO. Immediate can tear. Unsupported explicit modes fall back to FIFO. `LARECOMP_VK_PRESENT` takes precedence.

**Gameplay → P1 camera** shares the first player's pause-menu view for this session. **Advanced** shows rendered FPS, mean frame time and output FPS including generated frames. An active provider takes priority over built-in 120 FPS interpolation. When the provider cannot report its output, **Submitted frames** shows how many frames the game sent to it. These readings refresh once per second with the menu open and do not measure simulation speed.

**Display → Auto-hide cursor** is on by default. In fullscreen, the pointer hides after two seconds of inactivity. Mouse activity, opening the F1 menu, or leaving fullscreen restores it.

</details>

<details>
<summary><strong>Menu themes, Home button and help</strong></summary>

Native is the default in-game menu theme. Neon pairs violet with teal, Glacier uses ice blue, and Ember pairs copper with burgundy. All three use the game’s panels and cursors. In-game notices follow the selected colors.

Open the menu with **Home/Guide**, **Back + Start**, **F1** or the wrench. If Home should stay with the system (on Steam it opens Steam's own menu, for example to quit the game), turn off **Controls → Home opens settings**; Back + Start still opens the menu. In **Settings → Interface → Menu theme**, use left and right to try the colors. The shoulder buttons (L/R or LB/RB) switch sections. B goes back one level. You can also choose a theme under **Settings → In-game settings → Image** in the launcher.

The main menu's **Info** button opens a local **How to Play** window covering controls, drifting, items, assists and modes. Close it with **Back to game** or Esc.

</details>

<details>
<summary><strong>Manage installed mods and presets in F1</strong></summary>

**Mods → Mod presets** saves order and enabled states in three local slots. Choose a slot, optionally enter a preset name and confirm **Save current setup**. A preset always includes the full list, even during a search. **Load preset** requires the same installed mod folder IDs. Adding or removing a mod prevents loading and leaves the current setup intact. Presets contain no mod files.

**F1 → Mods** lists installed mods in load order. Search by name, author or category. Open a mod and select its name to enable or disable it. Press left or right on **Load order** to move it in the full list, even when searching. When two enabled mods replace the same file, the later one wins. Save your progress and return to the list. For ordinary replacements, confirm **Restart the game to apply**. Changes to variants or extra courses require a full relaunch, as do changes to any mod or preset while extra courses are active. When you see **Relaunch required**, close the game and start it again from the launcher. Install or remove mods in **Play → Additional content** in the launcher.

</details>

## Updating, portable mode and uninstalling

**Data folder.** In the launcher, use **Support → Open data folder**. Installed Windows copies default to `%LOCALAPPDATA%\MK8-online\data`. See also [portable mode](#update-your-copy) and [Linux](LINUX.md#install).

### Back up first

Use **Play → Saves → Open active saves** to locate progress or **Open import backups** for the copies made before imports. Close the game and launcher before copying files. For a full backup, copy the active data folder, including `imports`, `dlc`, profiles and saves. Back up original game files and keys separately.

### Update your copy

- **Windows installer or Linux package** — Choose **Support → Check for updates → Update now**.
- **Windows portable** — Keep `portable.txt` and `portable/` beside `Launcher.exe`. For 0.8.1 or earlier, download the portable ZIP, close both windows and replace only `Launcher.exe`. From 0.9.0, use **Update now**.
- **RecompLauncher** — Update MK8-online in RecompLauncher. The built-in updater is disabled for managed installations.

If the launcher prompts you, use **Install → Prepare game → Update build**. You can play when it finishes. A compatible build can reuse previous work. Allow time for a full build when upgrading from 0.8.1.

<details>
<summary><strong>Move a Windows portable installation or change drives</strong></summary>

Saves and settings normally live in `portable/data/`. If you also use the Windows installer, it keeps separate data.

**Move or back up a portable copy.** Open the launcher once before moving it. In **Support → Portable mode**, choose **Open portable folder**. Close the game and launcher, then copy or move the whole folder, including `Launcher.exe`, `portable.txt`, and `portable/`. Restart from the new location to repair internal paths and the Python environment. The launcher keeps the previous metadata in `portable/.relocation-backups/`. Update any desktop or Steam shortcuts to point to the new executable. Files selected outside `portable/` stay at their original paths. If you use `--data-dir` outside the portable folder, back up that folder separately and keep the shortcut pointed to it.

Older Windows copies may keep shared files under both `imports` and `game-data`. Keep both folders. A copy tool that preserves hard links avoids duplicating those files on another drive.

</details>

<details>
<summary><strong>Launch a prepared game directly and manage tool storage</strong></summary>

**Direct play:** `Launcher.exe --play` starts an already prepared solo game without the launcher window. Add `--data-dir "D:\MK8\data"` to select existing data. It still validates files, Vulkan and resource locks, but does not install tools or build the game. Errors return a nonzero exit code. Use the launcher window for Steam rooms and online sign-in.

After an update, completing **Install → Prepare game → Tools** removes recognized obsolete tool versions once the active tools pass verification. Keep the active tools for repairs and rebuilds.

</details>

### Uninstall

**Windows installer** — Run `Uninstall.exe` beside `Launcher.exe`. Keep the default option to retain your data. Select the same folder when reinstalling.

**Portable ZIP** — After backing up, move the extracted folder aside. It contains the game data by default. There is no separate uninstaller.

**Linux or RecompLauncher** — Back up the data location above. Use the installation method that manages your copy to remove the program.

## Importing save data

**Importing replaces the entire save for the selected mode.** Close the game first.

1. Open **Play → Saves → Import save**. Extract ZIPs first and choose the 4.0.1 account folder that directly contains `userdata.dat`.
2. Choose **Regular game** or **CTGP Deluxe**. Confirm only after checking the destination. The launcher backs up an existing save, then imports progress and compatible ghosts and MKTV replays.
3. To undo an import, choose **Open import backups**. Import the backup folder into the same mode and check your progress before deleting any copies.

<details>
<summary><strong>Manual recovery and saves from emulators</strong></summary>

For manual recovery, close both windows. Move the current `save_0` aside before copying the backup as `save_0`. Look under `user-no-mii/save` for Regular or `user-no-mii/save-ctgp` for CTGP.

Imports accept the 4.0.1 save format. An emulator can write a different format when it runs an older game version. Before exporting from a game running 4.0.1, check that it shows the progress you want to import.

</details>

## Reporting a problem

**If the game freezes, leave it open.** Switch back to the launcher with **Alt+Tab** and choose **Support → Create report** before closing the game. The launcher tries to capture where the game stopped and creates a ZIP even if the game never responds.

1. Create the report before starting another game. For a problem between two PCs, collect a report from each.
2. **Review the ZIP before sharing.** It can include logs from previous sessions. The filter tries to hide your home folder and system username. Other paths and names can remain. Optional screenshots are unredacted. Remove private details and unwanted images. Never post game files, saves or keys.
3. [Open an issue](https://github.com/Vnnc1/MK8-online/issues/new) with your version, OS, CPU, GPU, steps, expected result and what happened. Attach the reviewed ZIP. **Support** can draft the issue. You decide when to send it.

### If you can reproduce the problem

Before launching, choose **Support → Debug mode** and select a profile for one run. When you see the problem, press **F10**, keep playing for five seconds, then create the report. You can mark three incidents per run. Screenshots are optional and off by default.

<details>
<summary><strong>Profiles, capture timing and automatic hitch logs</strong></summary>

Under **Support → Debug mode**, choose a profile before starting the game. **General** logs thread state during prolonged waits. **Performance** also logs video memory and texture usage. **Graphics** adds render target details during long shader waits. **Controls** counts controller reads and records which buttons Player 2 used in each interval.

For stutters on Windows, choose **Performance**. With the updated runtime it records memory totals. **Graphics** scans memory in detail every ten seconds and can cause a brief pause of its own.

Debug mode can affect performance. It applies to one launch. Choose **Disabled** to cancel. If the launcher asks for an update to use **F10**, prepare the game again once. Switching profiles requires no rebuild. Keep at least 4.25 GiB free.

1. To include a game window screenshot, check the option before playing. It defaults to off. Capturing an image may briefly pause the game and can show player names without redaction.
2. Press **F10** as soon as you notice the problem. The timeline includes up to 30 seconds of prior history (limited to 4,096 frames) and the following five seconds. The optional image shows the next presented frame. If the game stops presenting frames, use the launcher's hang report.
3. Keep playing for five seconds. Further presses during that interval are ignored. You can mark up to three incidents per launch.
4. Create the report before closing the launcher or starting another game. If you enabled screenshots, you can omit them from this ZIP without changing the next launch. Support shows the image count for the latest ZIP. Review it before sharing. It includes the profile used and hardware information. Debug mode does not record video, audio or input sequences, or upload the report automatically.

With the updated runtime, the first qualifying gap between frames over 100 ms and under two seconds on a course automatically creates `hitch.log`. The detector waits five seconds after course entry or a pause of at least two seconds. It skips the menu identified as Gu_Menu and active manual captures. This log uses the same timeline without an image and leaves all three F10 slots available. Use F10 for visual problems that do not affect frame timing.

</details>

## Troubleshooting

**The game won’t connect**

Update the game build and turn off extra course packs. To isolate a connection problem, also try with CTGP off. Try **Online Play** again. If you see **Continue in the launcher**, [choose an account](#connecting-during-play). If it still fails, report the service and, if known, whether the connection was direct or relayed.
**The game froze or closed unexpectedly**

If the window is still open, leave it open. [Create a report](#reporting-a-problem) before starting another game. If the launcher already saved a crash ZIP, look under **Support**.

**The launcher is blank on Ubuntu**

[Start it from a terminal](LINUX.md#launch) and keep the first error. If WebKitGTK is missing, install `libwebkit2gtk-4.1-0`. A blank launcher alone is no reason to rebuild the game.

**Preparation stopped**

Open **Install → Prepare game → Tools** and read the first error. Use **Try again** after correcting it. For a RomFS `MAX_PATH` error on an old version, update the launcher and retry with the same data folder. On Ubuntu, check [package installation](LINUX.md#ubuntu-2404-packages).

**The update or DLC seems to be missing**

Finish **Install → Prepare game → Update build** if prompted. For missing courses, check the [Booster Course Pass switch and log](#booster-course-pass-dlc).

**The game stutters or runs slowly**

A new effect can stutter the first time it appears. Try the same course again. If the slowdown persists, try [Medium](#graphics) and capture a performance report.

**My controller isn’t responding**

[Choose Player 1](#controllers) at the title screen. If it still fails, include the model and connection type in your report.

**My Steam friends are missing**

Check Steam integration, have both launchers open and see [Steam room setup](#steam-rooms-with-friends). The same steps cover a missing `SteamAPI_SteamFriends_v017`.

**Linux can’t find Python 3.12**

Check the internet connection for the private download. To use an installed interpreter, [set the Python path](LINUX.md#other-distributions-arch-cachyos-fedora) and reopen the launcher.
