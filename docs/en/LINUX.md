# Linux amd64 · 0.9.0 (experimental)

[Home](../../README.md) · **English** · [Português (Brasil)](../pt-BR/LINUX.md)

**Start here** — Download the [AppImage][appimage] and its [SHA-256 file][checksum] into the same folder. Keep their original names.

| Requirement | What you need |
| --- | --- |
| CPU and GPU | 64-bit Intel or AMD CPU and a GPU with a Vulkan 1.3 driver |
| System | glibc 2.39 or newer and WebKitGTK 4.1. We build on Ubuntu 24.04 LTS. |
| Older systems | For Ubuntu 22.04, Debian 12 or Mint 21, use Ubuntu 24.04 in [Distrobox](#steam-deck-ubuntu-via-distrobox). |

## Install

- **Ubuntu 24.04** — [Verify and open the AppImage](#launch). If WebKitGTK is missing, install `libwebkit2gtk-4.1-0` first. The launcher can request permission to install build tools later.
- **Steam Deck** — Start in Desktop Mode and follow the [Distrobox instructions](#steam-deck-ubuntu-via-distrobox). The first setup takes about 2 GB and 5–15 minutes.
- **Other distributions** — Check the [libraries for your distribution](#other-distributions-arch-cachyos-fedora), then [launch the AppImage](#launch).

Prefer the [tar.gz archive][tar]? Download its [checksum][tarsum] too and follow the [tar.gz steps](#tarball).

### Launch

Open a terminal in the download folder. If the checksum fails, stop and download both files again.

```sh
sha256sum -c MK8-online-0.9.0-linux-x86_64.AppImage.sha256 &&
chmod +x MK8-online-0.9.0-linux-x86_64.AppImage &&
./MK8-online-0.9.0-linux-x86_64.AppImage
```

Without FUSE:

```sh
./MK8-online-0.9.0-linux-x86_64.AppImage --appimage-extract-and-run
```

When setup opens, pick writable folders for the launcher and your data. If another AppImage with the same name has different contents, choose another program folder. You can reuse an identical file.

**Next** — [Prepare the game and create a Mii](GUIDE.md#install-and-play). Ubuntu may [ask for permission](#ubuntu-2404-packages) to install missing tools.

**Blank window or immediate exit?** Run the AppImage from a terminal and save the first error. If it names WebKitGTK, check the packages for your system below. For a container that blocks programs in /tmp, [change the temporary directory](#containers-with-a-noexec-tmp).

The default data folder is `$XDG_DATA_HOME/MK8-online` or `~/.local/share/MK8-online`. Keep the launcher and data in writable locations. For help, include the distribution, GPU, driver, game mode and [launcher report](GUIDE.md#reporting-a-problem).

### Steam Deck: Ubuntu via Distrobox

> [!NOTE]
> New in 0.7.1 and **still in testing**: the flow was checked on Linux with stand-ins for Distrobox, not on a physical Steam Deck. The game remains experimental. If something fails, report it with the terminal window's text and the **Support** report.

1. In Desktop Mode, [verify the download](#launch) and open the AppImage.
2. Accept creating the Ubuntu 24.04 environment. The terminal window shows the progress (about 2 GB, 5 to 15 minutes, once).
3. Follow [Install and play](GUIDE.md#install-and-play) to prepare the game and save a Mii. For an account-free first race in 0.9.0, open **Play** and choose **Start offline** from the arrow beside **Start game**. In the [development build](GUIDE.md#connecting-during-play), choose **Play → Start game**.
4. For later solo starts in Game Mode, open Steam in Desktop Mode and select **Add a Game → Add a Non-Steam Game → MK8-online — Play**. Use **MK8-online** to open the launcher instead.

<details>
<summary><strong>What Distrobox installs and how shortcuts work</strong></summary>

On Bazzite and other OSTree systems with Distrobox, the AppImage offers the Ubuntu environment even when the launcher can already open on the host. WebKitGTK lets the launcher open, but preparing the game also requires compilers.

Opening the package on an immutable system (SteamOS, Bazzite, Fedora Atomic) with Distrobox, AppRun:

- creates the `mk8-ubuntu` box from `docker.io/library/ubuntu:24.04` on the first open, after asking, with the launcher's libraries, the compilers and the Mesa Vulkan drivers (the same packages as the Ubuntu list above);
- installs missing packages during **Tools** using passwordless sudo inside the container;
- runs the launcher inside it on every open, including from the menu and Steam (`MK8_DISTROBOX` picks another box name, `MK8_NO_DISTROBOX=1` turns this off);
- adds two menu entries when the launcher is installed: **MK8-online** and **MK8-online — Play**, which starts Solo directly.

A box created by hand with the old instructions (`distrobox create --name mk8-ubuntu --image docker.io/library/ubuntu:24.04`) is used as it is.

</details>

### Ubuntu 24.04 packages

**Prepare game** can ask for desktop approval to install missing packages. Preparation resumes after the checks pass. If you cancel, try again when ready. If the prompt is unavailable or APT fails, run the command shown in the error and retry.

<details>
<summary><strong>Ubuntu packages for manual setup or building from source</strong></summary>

For a manual setup or a build from source, install the full list below. Keep your GPU’s Vulkan driver installed.

```sh
sudo apt update
sudo apt install build-essential clang lld llvm cmake pkg-config python3.12-venv curl ca-certificates \
  libarchive-tools zstd file libwebkit2gtk-4.1-dev libgtk-3-dev libayatana-appindicator3-dev \
  librsvg2-dev libdbus-1-dev libvulkan-dev libshaderc-dev libavcodec-dev libavformat-dev \
  libavutil-dev libswscale-dev libx11-dev libxext-dev libxfixes-dev libxrandr-dev libxcursor-dev \
  libxi-dev libxss-dev libxtst-dev libwayland-dev libxkbcommon-dev libasound2-dev libpulse-dev \
  libpipewire-0.3-dev libdecor-0-dev libudev-dev fonts-dejavu-core
```

If the tools step must build SDL, install CMake and the development packages for your display and audio backends in the build environment. The Ubuntu list above includes these packages. For other distributions, see [SDL's Linux build dependencies](https://wiki.libsdl.org/SDL3/README-linux#build-dependencies).

For the system font fallback, install DejaVu Sans in the environment where you run the game. The package is `fonts-dejavu-core` on Ubuntu and Debian, `ttf-dejavu` on Arch and CachyOS, and `dejavu-sans-fonts` on Fedora.

</details>

### Other distributions (Arch, CachyOS, Fedora)

On Fedora, install the launcher libraries with `sudo dnf install webkit2gtk4.1 bsdtar`. On immutable systems such as Bazzite and SteamOS, [use Distrobox](#steam-deck-ubuntu-via-distrobox) for both preparation and play. The game needs the libraries from its build environment.

<details>
<summary><strong>Arch and CachyOS build packages</strong></summary>

On Arch, the equivalent build packages are:

```sh
sudo pacman -S --needed base-devel clang lld llvm cmake ninja pkgconf curl vulkan-headers vulkan-icd-loader shaderc ffmpeg webkit2gtk-4.1 libx11 libxext libxrandr libxcursor libxi libxss wayland wayland-protocols libxkbcommon libdecor alsa-lib libpulse pipewire ttf-dejavu
```

</details>

<details>
<summary><strong>Python 3.12 detection and recovery</strong></summary>

The tools step needs a 64-bit **Python 3.12**. The launcher looks for `MK8_PYTHON312`, `python3.12`, a `python3` that is 3.12, and the pyenv, uv and asdf installs. If none is found, as on Debian 13, which ships only Python 3.13, it downloads a private CPython 3.12.16 from python-build-standalone (35 MB), checks its size and SHA-256, and keeps it under `local/` without changing the system. To point at a specific interpreter, start the launcher with `MK8_PYTHON312=/path/to/python3.12`.

Keep that Python installation available because the tools environment links to it. If setup leaves an incomplete environment, retry **Prepare game**. Setup preserves the old environment under `local/python-incomplete-*/` inside the active version directory and creates a fresh one.

</details>

### Tarball

From the download folder, verify and extract the archive on a filesystem that allows writing and execution. Use the same libraries as the AppImage.

```sh
sha256sum -c MK8-online-0.9.0-linux-x86_64.tar.gz.sha256 &&
tar -xzf MK8-online-0.9.0-linux-x86_64.tar.gz &&
./MK8-online/AppRun
```

After launch, follow [Install and play](GUIDE.md#install-and-play). If startup fails, keep the first terminal error.

### Containers with a noexec /tmp

<details>
<summary><strong>Fedora container and Steam Headless setup</strong></summary>

If the Steam Headless container lacks WebKitGTK, run this command as root **inside the Fedora container**. Then return to the desktop as your usual user.

```sh
dnf --repo=fedora --repo=updates install -y webkit2gtk4.1 bsdtar
```

From the container desktop, as your usual user, run the following in the download directory. Use a home directory on a filesystem that allows execution.

```sh
sha256sum -c MK8-online-0.9.0-linux-x86_64.AppImage.sha256 &&
chmod +x MK8-online-0.9.0-linux-x86_64.AppImage &&
mkdir -p -m 700 "$HOME/tmp" &&
TMPDIR="$HOME/tmp" APPIMAGE_EXTRACT_AND_RUN=1 ./MK8-online-0.9.0-linux-x86_64.AppImage
```

[Previous container test on 0.6.3](https://github.com/PlugNChug/MK8-online/actions/runs/46038695417)

</details>

[AppImage documentation](https://docs.appimage.org/user-guide/run-appimages.html) · [Linux 0.9.0 source](https://github.com/Vnnc1/MK8-online/tree/v0.9.0) · [Linux port by mitch030504](https://github.com/Vnnc1/MK8-online/pull/83)

[appimage]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-linux-x86_64.AppImage
[checksum]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-linux-x86_64.AppImage.sha256
[tar]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-linux-x86_64.tar.gz
[tarsum]: https://github.com/Vnnc1/MK8-online/releases/download/v0.9.0/MK8-online-0.9.0-linux-x86_64.tar.gz.sha256
