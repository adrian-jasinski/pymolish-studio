# Build from source and make the packages

[Docs home](README.md) · [Install a ready-made build](install.md)

This page is for people who want to change the code, need a system the
ready-made builds do not cover, or publish the packages. To use the
program, [install a ready-made build](install.md): it needs no compiler
and no Python.

**On this page:** [One command after cloning](#one-command-after-cloning) ·
[Manual installation](#manual-installation) ·
[Working on the code](#working-on-the-code) ·
[Generate the Windows installer](#generate-the-windows-installer) ·
[Publish to the PPA](#publish-to-the-ppa)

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

### What you need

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

### Linux (Ubuntu)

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
on minimal desktops; the script's package list names them. Under WSL,
see [On WSL](install.md#on-wsl).

### Windows and macOS

The native libraries come from conda-forge through
[pixi](https://pixi.sh); `pixi.toml` lists them. This is how CI builds.

```sh
pixi run -e py313 pip install --config-settings json=True .
pixi run -e py313 pymolish
```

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


## Generate the Windows installer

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

## Publish to the PPA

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

Next: [Contributing](../CONTRIBUTING.md).
