# Install pymolish-studio

Download ready-to-run applications from the
[Releases page](https://github.com/adrian-jasinski/pymolish-studio/releases)
or build from source when you want to change the code or need a system the
bundles do not cover.

## Windows installer

On Windows 10/11 x64, download `pymolish-<version>-Windows-X64-setup.exe`
and `SHA256SUMS` from the same release. In PowerShell, check the downloaded
file and compare the hash with its line in `SHA256SUMS`:

```powershell
Get-FileHash .\pymolish-<version>-Windows-X64-setup.exe -Algorithm SHA256
```

Replace `<version>` with the downloaded version. Double-click the installer
and follow the wizard. It installs for your Windows account, normally in
`%LOCALAPPDATA%\Programs\pymolish-studio`, and adds **pymolish-studio** to
Start and **Settings > Apps > Installed apps**. Python, Qt and the `chem`
and `fix` libraries are included; installation needs no network connection,
administrator or compiler. The first installer release is **4.97.0**.

Close pymolish after saving your work, then run a newer installer to update.
It remembers the installation directory and removes obsolete bundled files.
Uninstall through **Installed apps**; your added sessions, user plugins and
settings remain. Keep your work in Documents or another personal folder;
bundled application files are replaced during updates.

These previews are **unsigned**. Windows may show an **unknown publisher**
or SmartScreen warning; a checksum checks the download, not publisher trust.
Signing is deferred. If Windows or an organization policy blocks the file,
record the exact message and report it; do not disable security protection.
Clean-machine download and desktop trials are tracked in
[plan 5d](plans/05-builds-binaries.md#checks-and-completion).

For portable use, download `pymolish-Windows-X64.zip`, extract the whole
folder and run `pymolish.exe` beside `_internal`. It does not register an
uninstaller or Start entry. The wheel is for an existing Python environment.

### Generate the installer on Windows

After the Windows wheel is built and installed with the existing `dev`,
`chem` and `fix` extras, run from the repository root:

```powershell
pixi run -e py313 pyinstaller --noconfirm packaging/pyinstaller.spec
.\packaging\build_windows_installer.ps1
```

The script verifies that the bundle's version matches `layer0/Version.h`,
downloads SHA-256-verified Inno Setup 6.7.1 into `build/windows-installer`,
installs this build tool there for your account and compiles the `.exe` in
`dist`. The target computer needs none of these build tools. The Windows
CI job does this after its existing Qt/ICU workaround, runs an installation,
upgrade, installed-launch and uninstall check, and uploads the installer
as a required artifact. The release job includes it in `SHA256SUMS`.

To repeat that check on an unused Windows test account (it refuses an
existing installation):

```powershell
pixi run -e py313 python testing/tests/system/windows_installer.py dist/pymolish-<version>-Windows-X64-setup.exe build/windows-installer/InnoSetup-6.7.1/ISCC.exe
```

## Debian and Ubuntu

There are two packages, both called `pymolish`. Each adds the command
`pymolish` and a menu entry; `sudo apt remove pymolish` removes either.
The first release with them is **4.106.0**.

### The .deb of the Releases page

For x64 systems the PPA does not cover. Download
`pymolish-<version>-amd64.deb` and install it:

```sh
sudo apt install ./pymolish-<version>-amd64.deb
```

It is the Linux bundle in `/opt/pymolish`: Python, Qt and the `chem` and
`fix` libraries are included, and it leaves the `pymol` package of the
distribution alone. Install a newer file to update. It is built on Ubuntu
22.04 and needs a C library at least that new (Ubuntu 22.04, Debian 12).
Checked: installation, start and removal in an Ubuntu 26.04 container; the
other systems are untried.

### The PPA, for Ubuntu 26.04 and 26.10

```sh
sudo add-apt-repository ppa:adekshlaq/pymolish
sudo apt install pymolish
```

Updates then arrive with the system's. This package is compiled by
Launchpad and uses the Python, numpy and Qt of Ubuntu, so it needs Python
3.13 or newer: Ubuntu 24.04 and older use the `.deb` above. It provides the
Python modules `pymol`, `chempy` and `pmg_qt`, as the `pymol` package of
Ubuntu does, so `apt` removes that one.

What differs from the bundle, because the libraries are Ubuntu's:

- Qt is PySide6 6.10 on Ubuntu 26.04 and 6.11 on 26.10; pymolish is
  developed with 6.12. The test suite passes on both.
- `python3-rdkit`, `python3-pdbfixer` and `libopenmm-plugins` come as
  recommended packages, for `load_smiles`, `fix_structure` and `minimize`.
  PDBFixer is 1.9 there, not 1.12: it does not fetch the ligand
  definitions that 1.12 uses to give ligands their hydrogens.

### Publish to the PPA

The PPA is <https://launchpad.net/~adekshlaq/+archive/ubuntu/pymolish>.
An upload is a source package signed with an OpenPGP key that Launchpad
knows; the password of the account is not used.

Once, on the computer that uploads:

1. `sudo apt install dput gnupg podman`
2. Make a key and send it to the key server of Ubuntu. Use the name and
   e-mail address of `git config user.name` and `user.email`: the package
   is signed for them.

   ```sh
   gpg --full-generate-key
   gpg --fingerprint
   gpg --keyserver keyserver.ubuntu.com --send-keys <fingerprint without spaces>
   ```

3. Register the fingerprint at
   <https://launchpad.net/~adekshlaq/+editpgpkeys>. Launchpad sends an
   encrypted e-mail: save its text, `gpg --decrypt` it, open the link.
4. Sign the Ubuntu Code of Conduct, which a PPA requires: download it at
   <https://launchpad.net/codeofconduct>, run
   `gpg --clearsign UbuntuCodeofConduct-2.0.txt` and paste the `.asc` file
   into the form there.
5. Create the PPA at <https://launchpad.net/~adekshlaq/+activate-ppa> with
   the URL name `pymolish`.

For a release, from a clean checkout of the commit to publish, once per
series (`resolute` is 26.04, `stonking` 26.10):

```sh
packaging/test_deb.sh resolute
packaging/ppa.sh resolute
dput ppa:adekshlaq/pymolish build/ppa/pymolish_<version>~ppa26.04.1_source.changes
```

`test_deb.sh` builds the package in a clean container of the series,
installs it and runs the suite. `ppa.sh` writes the signed source package of
`HEAD`; `debian/changelog` is generated from `layer0/Version.h`. If `gpg`
finds no key for the name of `git config`, set `DEB_SIGN_KEYID` to the
fingerprint. Launchpad compiles the upload and sends the result by e-mail.
It takes a version only once: `PPA_REV=2 packaging/ppa.sh resolute` makes the next
one. The series are listed in `packaging/ppa.sh`; add one after
`test_deb.sh` passed on it.

The `.deb` of the Releases page is made by `packaging/build_deb.sh` from
`dist/pymolish` in the Linux CI job.

## Build from source

The build compiles the C++ core with CMake and installs the Python package
with `pip`. It takes a few minutes the first time.

## One command after cloning

```sh
git clone https://github.com/adrian-jasinski/pymolish-studio.git
cd pymolish-studio
./install
```

On Windows, the last command is `.\install.cmd` in PowerShell or
`install.cmd` in cmd. No Python installation is needed beforehand there.

The script lists missing system packages and asks before installing them.
Run it as your normal user: only Linux system-package commands use `sudo`.
It then offers the existing chemistry, structure-repair and Chat libraries,
installs the app, checks dependencies and the headless core and Qt imports,
and prints the launch command. It does not open a window during setup.

| System | How it installs |
| --- | --- |
| Debian / Ubuntu | apt for the compiler, native libraries and Qt runtime libraries. Python 3.13+ with headers, `venv` and `ensurepip` uses `.venv-install`; otherwise Pixi supplies Python and native libraries on x64. |
| Fedora | The same flow, with dnf package names. |
| macOS, Apple silicon | Pixi supplies Python and native libraries. If Apple Command Line Tools are missing, the script offers to open `xcode-select --install`; finish that installer and rerun. |
| Windows x64 | Pixi supplies Python and native libraries. Missing Pixi or Visual Studio C++ Build Tools can be installed with winget. Finish prerequisite setup, open a new terminal when instructed, and rerun. Existing Visual Studio without C++ needs its **Desktop development with C++** workload added in Visual Studio Installer. |

Pixi is already used by this project's builds. On Unix, if it is missing,
the script offers to run the [official Pixi installer](https://pixi.prefix.dev/latest/installation/)
into `~/.pixi/bin`, without editing shell profiles. If a dependency cannot
be installed automatically, the script stops with instructions. Intel Macs,
Windows ARM and other Linux distributions use the manual instructions
below; the current Pixi manifest does not cover those architectures.

The Linux command routes and failure handling have automated checks.
Windows command preview has also run in cmd.exe; complete clean-machine
installation on Windows/macOS and native Fedora trials remain to be done.

Preview makes no changes or downloads:

```sh
./install --dry-run
```

For unattended required setup and explicitly chosen extras:

```sh
./install --yes --extras=chem,fix,ai
./install --yes --extras=          # core only
```

Windows uses a quoted extras argument because cmd splits commas and equals:

```powershell
.\install.cmd --dry-run
.\install.cmd --yes --extras "chem,fix,ai"
.\install.cmd --yes --extras ""
```

`--yes` accepts required setup; it does not select optional libraries.
`chem` adds SMILES and ligand cleaning, `fix` adds structure repair and
relaxation, and `ai` adds Chat provider libraries. Nothing installs a provider
CLI, signs you in or configures an account. MAFFT remains separate below.

Rerun the same command after a failed setup or a `git pull`. Existing local
environments are reused. A failure never counts as a successful install;
fix the reported error before retrying. A Linux/macOS build running out of
memory can use `JOBS=2 ./install`. Network access and free disk space for
the compiler, environment and build are required; sizes vary by system.

Launch with the exact command printed at the end. Typically, from this
folder it is `.venv-install/bin/pymolish` on the Linux virtualenv route,
or `pixi run -e py313 pymolish` on the Pixi route (use `~/.pixi/bin/pixi`
if the bootstrap installed Pixi outside PATH). Keep the checkout in place:
these environments belong to it. No desktop shortcuts are created.

## Manual installation

## What you need

| Needed | For |
| --- | --- |
| C++17 compiler (gcc 8 or newer), Python 3.13 or newer with `pip` | the build; `pip` fetches CMake itself |
| OpenGL, GLEW, GLM, libpng, FreeType | drawing, pictures, text |
| PySide6, numpy | the window and arrays; `pip` installs them |

| Optional | For | Switch |
| --- | --- | --- |
| msgpack-c 2.1.5 or newer | BinaryCIF files | `use-msgpackc=no` builds without it |
| netCDF | trajectory formats of the VMD plugins | `vmd-plugins=no` builds without it |
| nlohmann-json 3.10 or newer | glTF and GLB export | off unless `json=True` |
| Catch2 | C++ tests | off unless `testing=True` |

Give a switch to `pip` as `--config-settings name=value`.

## Linux (Ubuntu)

These are the packages the CI build installs; add `build-essential` if you
have no compiler.

```sh
sudo apt-get install libfreetype6-dev libglew-dev libglm-dev libpng-dev \
    libmsgpack-dev libnetcdf-dev nlohmann-json3-dev catch2

python3.13 -m venv .venv && . .venv/bin/activate
pip install --config-settings json=True .
pymolish
```

Install Python 3.13 or newer, with its development headers and venv support,
first. The default `python3` on an older distribution may be too old.
The automatic installer also supplies the Qt/X11 runtime libraries needed
on minimal desktops; the script's package list names them.

### On WSL

Under WSL (Windows Subsystem for Linux) pymolish draws on the graphics card
of Windows by itself (4.19.15). It does so by setting `GALLIUM_DRIVER=d3d12`
for Mesa when the variable is not set. Two variables change that:

| To | Set before starting |
| --- | --- |
| Use the faster card of a laptop with two (Mesa takes the integrated one) | `MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA` (part of the card's name) |
| Draw on the CPU as before, for example when the window stays black | `GALLIUM_DRIVER=llvmpipe` |

## Windows and macOS

The native libraries come from conda-forge through
[pixi](https://pixi.sh); `pixi.toml` lists them. This is how CI builds.

```sh
pixi run -e py313 pip install --config-settings json=True .
pixi run -e py313 pymolish
```

## Optional sequence alignment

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

## Working on the code

An editable install: Python edits under `modules/` take effect on the next
start. After a C++ or shader edit run the same command again; CMake rebuilds
only what changed.

```sh
pip install cmake numpy setuptools
pip install --no-build-isolation --config-settings testing=True -e '.[dev]'
```

| Task | Command |
| --- | --- |
| Run all tests, no window | `pymolish -ckqy testing/testing.py --run all` |
| Run one test file | `pymolish -ckqy testing/testing.py --run testing/tests/api/<file>.py` |
| Compare speed with upstream PyMOL 3, see [benchmark.md](benchmark.md) | `pymolish -ckqy testing/compare.py -- gui` |
| Build a bundle into `dist/pymolish/` | `pyinstaller --noconfirm packaging/pyinstaller.spec` |

Useful when a build misbehaves:

- `--config-settings jobs=N` or `JOBS=N` limits parallel compile jobs.
- `PREFIX_PATH` is a colon-separated list of directories to search for
  headers and libraries, for example `$HOME/msgpack-c:/opt/local`.
- `CXX`, `CXXFLAGS` and `LDFLAGS` choose the compiler and its flags.
- `export CMAKE_CXX_COMPILER_LAUNCHER=ccache` uses ccache.

Next: [Contributing](../CONTRIBUTING.md).
