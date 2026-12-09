# Install pymolish-studio

[Docs home](README.md) · Written for version 4.106.0.

You do not need Python, a compiler or an administrator password. Download
one file for your computer, start it, and you are done in a few minutes.

**On this page:** [Which file](#which-file-do-i-need) ·
[Windows](#windows) · [macOS](#macos) · [Linux](#linux) ·
[First start](#first-start) · [Optional extras](#optional-extras) ·
[If something goes wrong](#if-something-goes-wrong) ·
[Build from source](#build-from-source)

## Which file do I need

All files are on the
[Releases page](https://github.com/adrian-jasinski/pymolish-studio/releases).
Open the newest release and look under **Assets**.

| Your computer | Download | Then |
| --- | --- | --- |
| Windows 10 or 11, 64-bit | `pymolish-<version>-Windows-X64-setup.exe` | [Run the installer](#windows) |
| Ubuntu or Debian | `pymolish-<version>-amd64.deb` | [Install the package](#ubuntu-and-debian) |
| Any other 64-bit Linux | `pymolish-Linux-X64.tar.gz` | [Unpack and run](#any-other-linux) |
| Mac with an Apple chip (M1 or newer) | `pymolish-macOS-ARM64.tar.gz` | [Unpack and allow it once](#macos) |

`<version>` stands for the number of the release, for example `4.106.0`.
Everything the program needs is inside the file: Python, the window toolkit
and the chemistry libraries.

> **These are preview builds and they are not signed yet.** Signing is a
> paid certificate that tells Windows and macOS who made a program. Without
> it both systems show a warning the first time you start pymolish. The
> sections below show what the warning looks like and which button lets
> the program through. You allow this one program; you do not switch any
> protection off.

## Windows

### Install

1. On the [Releases page](https://github.com/adrian-jasinski/pymolish-studio/releases),
   click `pymolish-<version>-Windows-X64-setup.exe`.
2. Your browser may say the file "isn't commonly downloaded". Choose
   **Keep**. In Edge: the three dots next to the download > **Keep** >
   **Show more** > **Keep anyway**.
3. Double-click the downloaded file. Windows shows a blue box,
   **"Windows protected your PC"**. Click **More info**, then
   **Run anyway**.
4. Follow the wizard (Next, Install, Finish). It installs for your Windows
   account only, so it asks for no administrator password.
5. Start **pymolish-studio** from the Start menu.

About the blue box in step 3:

- It appears because the installer is not signed yet, so Windows cannot
  name its publisher ("Unknown publisher"). Windows shows it for every new
  program without a certificate; it is not a virus finding.
- **Run anyway** lets this one file run. Leave Microsoft Defender and
  SmartScreen switched on.
- No **Run anyway** button, or the file is deleted after the download?
  Then a rule of your organization blocks unsigned programs, which is
  common on work computers. Ask your IT support to allow it; there is no
  setting for you to change.
- Want to be sure the download is the file we published? See
  [Check the download](#check-the-download).

The installer puts the program in
`%LOCALAPPDATA%\Programs\pymolish-studio` and adds **pymolish-studio** to
the Start menu and to **Settings > Apps > Installed apps**. It needs no
internet connection. The first release with an installer is 4.97.0.

### Update and uninstall

| To | Do |
| --- | --- |
| Update | Save your work, close pymolish, then run the installer of the newer release. It finds the old installation and replaces it. |
| Uninstall | **Settings > Apps > Installed apps > pymolish-studio > Uninstall**. |

Your sessions, settings and plugins stay in both cases. Keep your own files
in Documents or another folder of yours, not in the program folder: an
update replaces what is there.

### Without installing: the portable ZIP

Download `pymolish-Windows-X64.zip`, right-click it > **Extract All...**,
and double-click `pymolish.exe` in the extracted folder. Keep the folder
`_internal` next to it. Windows shows the same blue box the first time.
Nothing is added to the Start menu; delete the folder to remove it.

### Check the download

Optional. A checksum proves that the file was not damaged or changed on the
way. It does not replace a signature.

1. Download `SHA256SUMS` from the same release and open it in Notepad.
2. Open PowerShell in your Downloads folder and run:

   ```powershell
   Get-FileHash .\pymolish-<version>-Windows-X64-setup.exe -Algorithm SHA256
   ```

3. The long code it prints must be the one next to the file's name in
   `SHA256SUMS`. If it differs, delete the file and download it again.

## macOS

For Macs with an Apple chip (M1 or newer). There is no build for Intel
Macs; they need to [build from source](build.md#manual-installation).

1. Download `pymolish-macOS-ARM64.tar.gz` from the
   [Releases page](https://github.com/adrian-jasinski/pymolish-studio/releases).
2. Open **Terminal** (press Cmd-Space, type `Terminal`, press Return) and
   paste these three lines:

   ```sh
   cd ~/Downloads
   tar -xzf pymolish-macOS-ARM64.tar.gz
   xattr -dr com.apple.quarantine pymolish
   ```

   The second line unpacks the download into a folder `pymolish`. The
   third takes away the mark "downloaded from the internet" from that
   folder. Without it macOS refuses to start the program, because it is
   not signed by an Apple developer account yet.
3. Start it:

   ```sh
   ~/Downloads/pymolish/pymolish
   ```

You can move the folder `pymolish` anywhere, for example into
Applications; start the file `pymolish` inside it.

If macOS still says **"Apple could not verify 'pymolish' is free of
malware"**: click **Done** (not "Move to Trash"), open **System Settings >
Privacy & Security**, scroll down to **Security** and click
**Open Anyway** next to the line about pymolish. Then start it again.

Two things to know:

- These steps follow how macOS treats unsigned downloads. The project has
  not tried them on a Mac yet. If they do not work for you,
  [tell us](https://github.com/adrian-jasinski/pymolish-studio/issues) what
  macOS said.
- A release can lack the Mac file when the build service had no Mac free
  (v4.103.0 had none, checked 2026-12-07). Then
  [build from source](build.md#one-command-after-cloning): one command.

To update, delete the folder and repeat the steps with the newer file.

## Linux

### Ubuntu and Debian

Download `pymolish-<version>-amd64.deb`, open a terminal in the download
folder and run:

```sh
sudo apt install ./pymolish-<version>-amd64.deb
```

Then start **pymolish** from the applications menu, or type `pymolish`.

| To | Do |
| --- | --- |
| Update | Install the `.deb` of the newer release the same way. |
| Uninstall | `sudo apt remove pymolish` |

The package needs Ubuntu 22.04, Debian 12 or newer. It installs into
`/opt/pymolish` and leaves the `pymol` package of your distribution alone.
The first release with it is 4.106.0. Checked: installation, start and
removal in an Ubuntu 26.04 container; other versions are untried.

**Ubuntu 26.04 and 26.10** can instead add the project's package source
(a PPA), so that updates arrive with the system's:

```sh
sudo add-apt-repository ppa:adekshlaq/pymolish
sudo apt install pymolish
```

This package uses the Python and Qt of Ubuntu instead of bringing its own.
What differs because of that:

- It replaces the `pymol` package of Ubuntu: `apt` removes that one.
- Qt is the version of Ubuntu (PySide6 6.10 on 26.04, 6.11 on 26.10);
  pymolish is developed with 6.12. The test suite passes on both.
- Building molecules from SMILES and repairing structures use
  `python3-rdkit`, `python3-pdbfixer` and `libopenmm-plugins`, which come
  as recommended packages. PDBFixer is 1.9 there, not 1.12: ligands get no
  hydrogens from it.

Ubuntu 24.04 and older use the `.deb` above.

### Any other Linux

```sh
tar -xzf pymolish-Linux-X64.tar.gz
./pymolish/pymolish
```

Nothing is installed: the folder `pymolish` is the program. Delete it to
remove it. It needs a 64-bit system at least as new as Ubuntu 22.04.

### On WSL

Under WSL (Windows Subsystem for Linux) pymolish draws on the graphics card
of Windows by itself (4.19.15). It does so by setting `GALLIUM_DRIVER=d3d12`
for Mesa when the variable is not set. Two variables change that:

| To | Set before starting |
| --- | --- |
| Use the faster card of a laptop with two (Mesa takes the integrated one) | `MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA` (part of the card's name) |
| Draw on the CPU as before, for example when the window stays black | `GALLIUM_DRIVER=llvmpipe` |

## First start

A quick check that everything works. You need an internet connection for
step 1.

1. Choose **File > Get PDB...**, type `1oky` and press **Download**. A
   protein appears in the middle of the window.
2. Press **Presets** in the toolbar and choose **cartoon > contour
   cartoon**. The protein turns into an outlined drawing.
3. Drag with the left mouse button to turn it.

Next: [Getting started](getting-started.md) goes from here to a saved
picture in about ten minutes.

## Optional extras

The program works without these. Each adds one feature.

| For | You need | How to get it |
| --- | --- | --- |
| Aligning sequences | MAFFT | [Below](#optional-sequence-alignment) |
| Saving a movie as a video file | ffmpeg | Ubuntu/Debian: `sudo apt install ffmpeg`. macOS: `brew install ffmpeg`. Windows: `winget install Gyan.FFmpeg`. Details: [Save a movie](scenes-movies.md#save-a-movie). |
| Predicting a structure | A prediction program on this computer (Boltz-2, ESMFold or OpenFold 3; about 4 GB and more) | [Predict a structure](structures.md#predict-a-structure) says how to get one. The **Install...** button of the Tasks window works in a build from source, not in the ready-made builds. |
| The Chat tab | An account with an AI provider | [AI assistant](assistant.md) |

### Optional sequence alignment

The sequence window works without MAFFT; its **Align sequences** action and
`sequence_align` command require a local MAFFT installation. No sequences
are uploaded. On Debian/Ubuntu, install `mafft` from the system package
manager. For macOS and Windows, use the
[official downloads](https://mafft.ddbj.nig.ac.jp/alignment/software/).
Keep the Windows distribution together and choose its `mafft.bat` entry
point with the window's **MAFFT…** button. On any platform, an executable
on PATH is discovered automatically; the chooser overrides it.

MAFFT is not bundled or downloaded by pymolish. The Linux integration was
tested with MAFFT 7.505; Windows batch launch and macOS still need native
platform checks. MAFFT's core uses a BSD-style license; separately offered
extensions have other terms and are neither needed nor distributed here.

## If something goes wrong

| What you see | What to do |
| --- | --- |
| Windows: a blue box "Windows protected your PC" | **More info** > **Run anyway**. See [Windows](#install). |
| Windows: no "Run anyway", or the file disappears | Your organization blocks unsigned programs. Ask your IT support. |
| macOS: "Apple could not verify..." or "is damaged" | Run the `xattr` line of the [macOS steps](#macos) on the folder, then start it again. |
| Linux: `GLIBC_2.xx not found` | The system is older than Ubuntu 22.04. [Build from source](build.md). |
| The window opens but stays black | [Troubleshooting](troubleshooting.md#starting) |

Anything else: [Troubleshooting](troubleshooting.md), or
[report it](https://github.com/adrian-jasinski/pymolish-studio/issues) with
the exact text of the message.

## Build from source

Only needed to change the code, or on a system without a ready-made build
(Intel Mac, Windows on ARM, older Linux). One command after cloning:

```sh
git clone https://github.com/adrian-jasinski/pymolish-studio.git
cd pymolish-studio
./install
```

On Windows the last line is `.\install.cmd`. Requirements, options, the
manual installation and how the packages are made:
[Build from source](build.md).

The wheels (`.whl`) on the Releases page are for an existing Python
environment of the version in the file name (`cp313` is Python 3.13):
`pip install <file>.whl`.
