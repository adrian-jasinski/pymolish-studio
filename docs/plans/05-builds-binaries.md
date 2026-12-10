# 5 — Fast builds and downloadable test binaries

[Roadmap](../../PLAN.md) · 5a/5b complete; 5c shelved; 5d installer shipped (4.97.0), desktop trial open; 5e Debian and Ubuntu packages shipped (4.106.0), upload open

> **2026-12-10, no version:** the `build-MacOS` job left CI on the user's
> request (commit `152212de`): GitHub gave it no runner in master's run
> 47336539143 (six attempts) and in run 48507238513 of pull request 18,
> and the release job waits for every build job. Releases hold no macOS
> bundle from then on; the last one with it is v4.97.0. Kept: `osx-arm64`
> in `pixi.toml` and the macOS route of `./install`, for a build on a Mac. Not measured: a run of the new workflow
> (not pushed in that run). Text below that names three bundles or the
> macOS job describes the state before that day.

> **2026-12-09, 4.106.0:** [5e](#5e--packages-for-debian-and-ubuntu) is
> built: a .deb of the Linux bundle and a `debian/` source package for a
> Launchpad PPA. Measured in clean containers with the packages of the
> distribution: on Ubuntu 26.04 (Python 3.14, PySide6
> 6.10.2) and 26.10 (PySide6 6.11.2) the package builds and installs and
> the suite ends with 1308 passed, 210 skipped, 1 failed. The failure,
> `test_docs_home_reaches_every_page`, comes from the README commit
> `274359a9` of the same day, not from the package. The bundle .deb
> installs, starts and is removed in an Ubuntu 26.04 container. The
> source package is 34.8 MB and takes 16 s to write here. Left out: an upload (no Launchpad account or key here),
> a real window, the .deb of a CI bundle (tried with an old local bundle),
> Debian itself, arm64, file associations, tests in the package build.

> **2026-11-27, 4.97.0:** steps 1 to 6 below are built. Measured in CI run
> 45978675595 (Windows py313): Inno Setup compile 59.0 s; install into a
> path with spaces and non-ASCII characters, upgrade from a 0.0.1 build,
> headless launch with file-format round trips and uninstall took about
> 14 s and passed every assertion. The check's own cleanup then raced
> Inno's temporary uninstaller; fixed in `cd3ee158`, rerun pending.
> Left out: installer size (not logged), a real window and SmartScreen on
> a clean desktop (roadmap order 4), signing (question 138).

## Implementation plan recorded 2026-11-27

Starting at **4.96.1**, implement the already accepted answer **137 A**:
an offline, unsigned, per-user Windows x64 installer alongside the ZIP.
The alternative (137 B, Store/MSIX) and signing remain deferred. No new
decision is needed. The installer is a new user-facing delivery feature,
so this slice takes **4.97.0**.

1. Add `packaging/windows.iss` and `packaging/build_windows_installer.ps1`.
   Reuse `dist/pymolish`; derive the version from `layer0/Version.h` and
   produce `dist/pymolish-<version>-Windows-X64-setup.exe`. Pin Inno Setup
   **6.7.1**, download its official release and check SHA-256 before using
   it. It is an approved build tool, not a Python/runtime dependency.
2. Use the standard wizard, a stable AppId, the user's local Programs
   directory, a Start-menu entry and Windows' Installed apps uninstaller.
   Include all bundled libraries, resources and unchanged notices. Preserve
   the install directory on upgrade. Use Restart Manager for in-use files;
   never force-close an unsaved session. An installed file manifest removes
   only obsolete payload paths during upgrade, leaving added user files.
3. Add Windows executable version/product metadata from the same header;
   disable UPX for Windows. Keep the existing console/CLI behavior and ZIP.
4. Build and smoke-test the installer after the existing Windows bundle
   step. Require it in artifact delivery, release upload and `SHA256SUMS`.
   Keep both Python test jobs and the ICU workaround.
5. Leave runnable checks under `testing/tests/system/` for install into a
   path with spaces/non-ASCII characters, installed headless startup outside
   the checkout with Python environment variables cleared, upgrade,
   uninstall, registry/shortcut state and user-file preservation. Check
   compiler/download failures and version metadata where possible.
6. Document download, install, update, removal, portable use and local
   generation. Commit implementation and measured results separately from
   this plan; reconcile all roadmap files. Native desktop/clean-machine
   checks remain explicit if this environment cannot run them.

No size or timing result is claimed before building. No signing, MSI,
file associations, PATH edits, desktop shortcut or auto-updater in this slice.
The existing completion checklist below still applies to desktop trials;
signature checks wait for question 138.

**Shorten the edit/build/test loop, then provide applications testers can launch
without Python.** An installable wheel and a standalone application are separate
deliverables. Build speed, launch speed and download size also need separate data.

## Status 2026-11-26

At **4.90.0**, the user's request adds [5d](#5d--windows-installer-and-code-signing),
order 4: a Windows installer and trusted signatures for the downloaded
installer and the installed executable. This is a documentation-only update;
no version, build, signing trial, size or timing measurement. The workflow
and packaging spec were inspected; no remote CI/release status was checked.
Later the same day the user answered **137 A** and skipped signing for
now: build the unsigned per-user Inno Setup installer; 138 is deferred.
Builds stay on GitHub Actions; the earlier status entries and baseline
below are historical.

## Status 2026-11-08

5a done: build-loop timings, editable install validated, `--jobs` fix. See [docs/baseline.md](../baseline.md).

5b done in 4.4.0: `packaging/pyinstaller.spec` (PyInstaller one-folder, data under `pymol/pymol_path`), wheel + bundle uploaded as CI artifacts from the Python 3.13 job on Linux, Windows and macOS (arm64 Miniforge now). Verified locally on Linux: bundle runs headless and with the GUI from another directory; see baseline for sizes. Windows and macOS bundles are unverified until CI runs; signing and installers not started.

4.5.1: bundles are archived (`.tar.gz` Linux/macOS, `.zip` Windows) and a push to `master` publishes them with the wheels on a GitHub pre-release tagged `v<version>`; the workflow also runs on `workflow_dispatch`. Downloads: the repository's Releases page.

4.5.3: CI runs only for pushes/PRs to `master`, on Python 3.13 and 3.14. Windows and macOS get their native libraries through pixi (`pixi.toml`, conda-forge only; the upstream `schrodinger` channel and the msgpack-c git clone are gone; catch2 is `2.13.*` because 2.13.3 has no osx-arm64 build). Linux keeps apt. Releases carry a `SHA256SUMS` file. Note: this fork has recorded zero Actions runs so far; Actions must be enabled once in the repository's Actions tab before any of this executes.

2026-11-16: 5c proposed below (builds without GitHub Actions). CI was red on one test, not on size; the test is fixed in 4.12.7, not yet confirmed by a CI run. Nothing in the workflow was changed.

## Original baseline and risks to verify (2026-11-08)

- [Build backend](../../_custom_build/backend.py) supports wheels and editable
  builds; [setup.py](../../setup.py) invokes CMake per extension and already uses
  parallel compilation. Do not add a second build backend to obtain these basics.
- `--jobs`/`JOBS` are declared, but `build_cmake` constructs its non-Windows build
  parallelism from `os.cpu_count()`. Trace and make the limit effective before
  assuming the documented setting limits memory use.
- Generated shader content avoids writes when unchanged. Build-info generation
  embeds the current time unless `SOURCE_DATE_EPOCH` is set; measure whether this
  invalidates incremental work before changing its behavior.
- [CI](../../.github/workflows/build.yml) defines 12 OS/Python combinations;
  Linux sets `DEBUG=1`. These tests are not release-performance measurements.
- The macOS job uses `macos-latest` but downloads an x86_64 Miniforge installer.
  Make runner, interpreter, native libraries and output architecture explicit
  before claiming an arm64 artifact; do not infer actual architecture from a label.
- Installation copies resources outside ordinary Python modules. Check
  `PYMOL_PATH`, `.ui` files, data, fonts, icons and shared libraries in the actual
  wheel/bundle, not just from a source checkout.

## 5a — Baseline and local iteration first

1. Record cold release build, unchanged rebuild, one C++ source rebuild, shader
   edit rebuild, Python-only edit and test times on a named machine. Include peak
   memory and output sizes. The draft's sub-minute rebuild is a target to evaluate,
   not an established result.
2. Document the existing build/test commands with prerequisites. For an already
   provisioned development environment, validate the editable route:

   ```sh
   python -m pip install --verbose --no-build-isolation --config-settings testing=True --editable '.[dev]'
   pymolish -ckqy testing/testing.py --run all
   ```

   Confirm the custom backend's editable behavior before adopting this as the
   recommended loop. Build prerequisites must already be installed for
   no-build-isolation; unset `DEBUG` for release timing (`DEBUG=0` is still truthy
   in the current build script).

3. Reuse build directories for compatible local builds. Verify Python edits do
   not rebuild C++; make the existing job limit effective and test a bounded
   parallel build on a memory-constrained machine.
4. Evaluate ccache on supported Make/Ninja toolchains. Prefer the standard CMake
   compiler-launcher setting, with a tiny explicit pass-through only if required.
   The launcher environment variable requires CMake 3.17, while current metadata
   permits 3.13.3; do not silently assume it works at the floor. Windows Visual
   Studio needs separate generator/cache validation. [CMake launcher docs](https://cmake.org/cmake/help/latest/envvar/CMAKE_LANG_COMPILER_LAUNCHER.html)
5. Measure cache hit rate and rebuild time. If build timestamps cause avoidable
   work, use an explicit source epoch for reproducible artifacts while preserving
   accurate commit/version metadata. Do not introduce stale generated output.

No mandatory `uv`, Make wrapper, Ninja, or new compiler is required initially.
Add tooling only if measurement shows it reduces work enough to justify upkeep.

## 5b — Wheels and the first application bundle

### Wheels first

- Build a wheel with the existing backend and install it into a clean environment
  outside the checkout. Verify imports, launch, protected formats and data paths.
- Initially use one Python version, provisionally 3.12, for preview artifacts;
  keep the full supported Python test matrix. Python-extension wheels remain
  interpreter/ABI-specific; one wheel is not universal.
- Use existing native OS jobs first. Consider `cibuildwheel` only when publishing
  portable wheels across targets warrants its extra tooling; it builds/tests
  platform wheels but does not freeze a standalone GUI app.
  [cibuildwheel](https://cibuildwheel.pypa.io/en/stable/)
- For broadly distributed Linux wheels, define the compatibility baseline and
  validate/repair shared libraries. For all platforms, inspect dependent native
  libraries rather than relying on the builder's environment.

### Standalone application

1. Evaluate **PyInstaller one-folder** as the first packaging experiment, built
   from the tested wheel in a lean runtime environment. It bundles Python and
   dependencies, and output is platform-specific. One-folder is easier to inspect
   than a self-extracting one-file app. [PyInstaller operating model](https://pyinstaller.org/en/stable/operating-mode.html)
2. Compare Qt's existing `pyside6-deploy` if PyInstaller cannot package this app
   cleanly. It uses Nuitka and is not a dependency-free shortcut; compare build
   time, startup, size and plugin behavior before choosing.
   [Qt deployment tool](https://doc.qt.io/qtforpython-6/deployment/deployment-pyside6-deploy.html)
3. Prove one target end-to-end, then expand. Initial targets are Linux x86_64,
   Windows x86_64 and macOS arm64 after architecture alignment. The first local
   proof can be Linux; Windows `.exe` delivery is an explicit early milestone.
4. Ship Windows as a ZIP containing the executable and required files, Linux as
   an archive with launcher, and macOS as a `.app` archive. A Windows `.exe` in
   one-folder mode needs its neighboring files. Installers and DMGs can follow.
5. Include Qt platform/image plugins, PyMOL extension libraries, numpy, forms and
   required resources/notices. Test dynamic imports and supported user plugin
   discovery explicitly. Exclude dev tools only when import/resource checks pass.
6. Keep a wheel-based environment available for plugins requiring extra native
   packages. Define the first frozen bundle's supported external-plugin scope;
   do not claim arbitrary pip-installed extensions will work in it.

PyInstaller or other new tooling is a proposed dev dependency, not installed by
this plan. Choose an available exact pin and follow the repository dependency
rule when implementing. Keep packaging requirements out of core runtime deps.

## CI and artifact delivery

- Preserve Linux/Windows/macOS and Python 3.13–3.14 tests on source PRs. Add cache
  keys scoped to OS, architecture, compiler, Python ABI and dependency/build
  options; never reuse incompatible objects just to improve a hit rate.
- Separate fast preview artifacts from full release packaging. Build previews
  for relevant successful changes or manual requests; avoid regenerating native
  artifacts for documentation-only changes. Inspect actual cost before changing
  required test coverage.
- Name artifacts with commit, OS, architecture and build mode. Include concise
  launch instructions, checksums, supported optional features and known limits.
  Start with CI artifacts; release publishing is a separate release action.
- Pin retained native source fetches to immutable revisions. Keep test and
  performance configurations explicit; an accidental debug binary is not a
  representative performance preview.
- Before public releases, establish platform signing/notarization and installer
  handling as needed. For previews, identify unsigned status honestly; do not
  instruct testers to disable system protection globally.

## 5c — Release builds without GitHub Actions (proposal, 2026-11-16)

**Decided 2026-11-20: the builds stay on GitHub Actions for now.** The
proposal is shelved. Nothing was built for it; the text below stays as the
record of what was measured, for the day the question comes back.

Question: can the Windows and macOS bundles be built on the development
machine (Windows 11 x64 host, Ubuntu 24.04 in WSL2, 32 threads, 332 GB free on
`C:`) instead of on GitHub Actions? Short answer: Linux yes, Windows yes after
a one-time compiler install, macOS no.

### What was measured first

- Bundle size is not what stops Actions. The `workflow_dispatch` run of
  2026-11-13 built all three bundles there: Linux 111 MB, macOS 79 MB, Windows
  75 MB. With the `chem` and `fix` extras the Linux bundle built locally today
  is 419 MB unpacked and 142 MB as `.tar.gz`. A release file may be up to
  2 GiB, and a public repository pays nothing for minutes or artifact storage.
- Every run since 2026-11-14 fails in the **Test** step on Linux and Windows,
  on one test: `testLoadEmbedded` (`Error: embedded data 'wats' not found`).
  The bundle steps come after the tests, so no bundle is made. The macOS job
  passes and uploads its bundle on every run.
- Cause, fixed in 4.12.7: the C++ tests (`ctest.py`) replaced `cmd._parser`,
  and `load_embedded` then looked in the wrong parser. Test files run in
  file-system order: `ctest.py` came before `importing.py` on the Linux and
  Windows runners, after it on macOS and locally. A CI run has to confirm it.
- So Actions can make all three bundles again. The rest of this section is
  the route that does not depend on Actions.

### Where each target can be built

| Target | Where | Verdict | Why |
|---|---|---|---|
| Linux x86_64 | `podman` on this machine, image `ubuntu:22.04` | Works now | podman 4.9.3 is installed. The container keeps the glibc 2.35 baseline of the CI runner; a bundle built directly in WSL (glibc 2.39) does not start on older distributions. |
| Windows x86_64 | The Windows host of this machine, started from WSL | Works after a one-time install | WSL can run `pwsh.exe`. The host has git and winget but no MSVC, no pixi and no CMake. |
| macOS arm64 | Not on this machine | Not possible | See below. |

### Windows: build on the host, not in a container

One-time setup on the Windows side:

```powershell
# needs an administrator once; the account in use is a standard user
winget install Microsoft.VisualStudio.2022.BuildTools --override "--passive --wait --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"
# per user, no administrator
winget install prefix-dev.pixi
```

Each build, from WSL. The commands inside are the ones of the `build-Windows`
job in [build.yml](../../.github/workflows/build.yml), unchanged:

```sh
git clone --depth 1 "file://$PWD" /mnt/c/b/pymolish   # NTFS path: MSBuild is unreliable on \\wsl.localhost
cd /mnt/c/b/pymolish && pwsh.exe -NoProfile -Command '
  pixi run -e py313 pip wheel -v --no-deps -w dist --config-settings testing=True --config-settings json=True .
  $whl = (Get-ChildItem dist\*.whl | Select-Object -First 1).FullName
  pixi run -e py313 pip install "$whl[dev,chem,fix]"
  pixi run -e py313 pymolish -ckqy testing\testing.py --run all
  pixi run -e py313 pyinstaller --noconfirm packaging/pyinstaller.spec
  Compress-Archive -Path dist\pymolish -DestinationPath dist\pymolish-Windows-X64.zip'
```

Then start `dist\pymolish\pymolish.exe` from another directory: this is a real
desktop with a real GPU, which the CI runner is not. Publishing stays the
`gh release upload` line of the `release` job, run by hand from WSL.

Not verified: none of the above ran, because MSVC is not installed. Open
points for the first run: whether `create_buildinfo.py` is content with a
shallow clone, and long paths (hence the short `C:\b`).

Rejected for Windows:

- **Windows containers.** They need the Windows Containers feature and an
  administrator, a base image of several GB, and MSVC inside the image anyway.
  The host already is Windows; a container adds work and removes nothing.
  podman in WSL runs Linux containers only: a container shares the kernel of
  its host.
- **Cross-compiling in a Linux container** (MinGW or clang-cl, plus Wine).
  PyInstaller does not cross-freeze: it must run on the system it targets.
  Running it under Wine with PySide6 is unsupported and would ship a binary
  that no test ever ran natively.
- **MinGW through pixi, without an administrator.** `setup.py` has a MinGW
  branch, so this may work, but it yields a different binary from the MSVC one
  CI tests. Try it only if nobody can install the Build Tools.

### macOS: why not on this machine

1. **No macOS containers exist.** A container uses the kernel of its host;
   there is no macOS kernel on a Windows or Linux machine. The "macOS in
   Docker" projects are virtual machines in disguise.
2. **A macOS virtual machine is not an option either.** Apple's license allows
   macOS only on Apple hardware, and the target is arm64: Apple-silicon macOS
   does not boot in a VM on an x86 processor.
3. **Cross-compiling is half a solution.** The C++ extension could in theory
   be built with a cross toolchain and Apple's SDK (same license limit), but
   PyInstaller still has to run on macOS to make the bundle, and nothing built
   here could be started here. An untested bundle fails the acceptance rule at
   the end of this plan.

Ways to get the macOS bundle, cheapest first:

1. Keep only the `build-MacOS` job on GitHub Actions. It is green today, takes
   2 to 6 minutes and produces an 81 MB bundle.
2. A real Mac (owned or borrowed): install pixi, run the three commands of the
   `build-MacOS` job. Signing and notarization also need a Mac.
3. A rented Mac by the hour (for example AWS EC2 Mac, MacStadium, Scaleway).
   Costs money; only worth it if 1 and 2 are both ruled out.

### Proposed order

1. Push and let CI confirm the 4.12.7 fix. If all three bundles come back,
   the local route below is optional.
2. If local: get the Build Tools installed, run the Windows block once by
   hand, fix what breaks, then put both blocks into one script
   `packaging/build_local.sh` (Linux in podman, Windows on the host). No script
   before the commands have run once.
3. macOS stays on Actions until a Mac is available.

## 5d — Windows installer and code signing

**Requested 2026-11-26; not implemented.** Reuse the Windows build and
PyInstaller one-folder bundle. Deliver an installer that installs, upgrades
and uninstalls pymolish, with a verifiable publisher and working signatures
on the app as well as the installer. Keep the portable ZIP available.

### What exists

- [build.yml](../../.github/workflows/build.yml) tests `py313` and `py314` on
  Windows; only `py313` produces the bundle and ZIP. No installer or signing
  step exists. Preserve both test jobs and the current Qt/ICU workaround.
- [pyinstaller.spec](../../packaging/pyinstaller.spec) collects the executable,
  Python, Qt plugins, native libraries, resources and license texts in
  `dist/pymolish`. The executable needs that whole folder. It has an icon
  but no Windows version resource configured; UPX is not explicitly disabled.
- The release job publishes archives and wheels, labels them unsigned and
  writes `SHA256SUMS`. Its upload/checksum lists omit `.exe`; uploads currently
  replace same-name assets on an existing version.

### What Windows checks

An installer is packaging, not a trust grant. Authenticode identifies the
publisher and detects changes to signed files. SmartScreen also evaluates
download reputation: a newly signed build can still warn, including one
signed with an EV certificate. Microsoft Store distribution is an alternative
for avoiding those download prompts; it does not make a GitHub download
automatically trusted. [Microsoft signing options](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options).

Defender antivirus detections, Smart App Control and organization policies
are separate from SmartScreen and UAC elevation. Signing does not override
them. Smart App Control checks binaries as they load, so test DLLs and Python
extensions as well as installation and uninstallation.
[Microsoft's test guidance](https://learn.microsoft.com/en-us/windows/apps/develop/smart-app-control/test-your-app-with-smart-app-control).
The target is installation and launch with protection enabled, without a
manual unblock, exclusion or disabled security setting. Record any remaining
warning accurately; do not promise universal acceptance.

### Choices before implementation

**Answered 2026-11-26: 137 A, signing skipped for now ("we add that
later").** Build 5d unsigned: steps 1, the metadata/UPX part of 2, 5
without the signature checks, and 6, with the checks below minus the
signature items. Steps 2 (signing), 3 and 4 and every signature check wait
for question 138, which is deferred until the user asks for signing. The
unsigned installer will show SmartScreen's "unknown publisher" prompt;
document that in `docs/install.md` and record it, do not hide it.

**137 — Delivery route:**

- **A, recommended: Inno Setup `.exe`, per-user, plus the portable ZIP.**
  Wrap the existing bundle in an offline installer. Start-menu shortcut,
  Installed apps entry, upgrade and uninstall; no administrator requirement
  for the normal install. Inno Setup is a proposed build tool: agree to it
  before adding it, pin its version and verify its download in CI. No new
  runtime Python dependency.
- **B: MSIX distributed through Microsoft Store.** Microsoft handles MSIX
  signing after certification. Prefer this if avoiding SmartScreen prompts
  matters more than direct GitHub installation. First prove frozen Python,
  Qt/OpenGL, external plugins, writable settings and CLI integrations under
  MSIX; include Store enrollment and certification. Rework this slice if B
  is selected rather than building both installer systems.

**138 — Signing for A:**

| Option | Fit and prerequisites |
| --- | --- |
| **A — Azure Artifact Signing, recommended if eligible** | Managed public-trust signing with GitHub OIDC; requires an Azure subscription and verified publisher identity. Organizations in the EU are eligible geographically; individual developers currently must be in the US or Canada. A Polish individual must not be assumed eligible. Confirm the actual applicant and current price before provisioning. [Eligibility](https://learn.microsoft.com/en-us/azure/artifact-signing/quickstart). |
| **B — Publicly trusted CA with CI-compatible signing** | Fallback if Azure is unavailable; confirm individual/organization eligibility, cost and cloud/HSM or token integration. Do not pay for EV on the assumption it removes SmartScreen warnings. No self-signed certificate for public downloads. |
| **C — SignPath Foundation OSS application** | Free if accepted; publisher is the Foundation, with manual release approvals and limits on signing third-party binaries. Check this fork, bundled licenses/assets and native-library coverage against the terms before relying on it. Acceptance and support for signing the installer/uninstaller are prerequisites. [Conditions](https://signpath.org/terms). |

Needed from the user when signing is taken up: 138 A/B/C, publisher's
legal name, individual or organization, country, and signing budget. These are
choices for implementation, not a reason to stop writing this plan. No
account purchase or certificate enrollment is part of this planning update.

### Implementation after the choices

1. **Package the existing folder.** Add `packaging/windows.iss` for A.
   Use a stable application ID and derive installer/file versions from
   `layer0/Version.h`. Install under the user's local Programs directory;
   use `PrivilegesRequired=lowest`, standard keyboard-accessible wizard
   controls and a Start-menu shortcut. Keep application files together and
   retain the existing notices unchanged. Handle an app still running during
   upgrade; remove obsolete installer-owned files without deleting user
   sessions, plugins, `.pymolrc` or settings. No auto-updater, PATH edits or
   file associations in this slice.
   [Inno privilege settings](https://jrsoftware.org/ishelp/topic_setup_privilegesrequired.htm).
2. **Prepare and sign the payload.** Add Windows product/publisher/version
   metadata to the executable before signing. Explicitly disable UPX in the
   Windows EXE and COLLECT stages; keep one-folder packaging. Inventory
   shipped `.exe`, `.dll` and `.pyd` files: preserve valid vendor signatures,
   sign project binaries and resolve unsigned dependencies with the selected
   provider. Do not silently skip blocked libraries or assume a signed
   installer covers them. Sign final bytes with SHA-256 and an RFC 3161
   timestamp; fail on a missing or invalid timestamp/signature.
   [SignTool](https://learn.microsoft.com/en-us/windows/win32/seccrypto/signtool).
3. **Sign the installer and uninstaller.** Use Inno's `SignTool` integration
   with `SignedUninstaller=yes`, covering temporary setup copies too.
   Merely signing the outer setup after compilation leaves an installation
   path that security software can block. Prove this integration with the
   chosen provider before treating it as available.
   [Inno signing](https://jrsoftware.org/ishelp/topic_setup_signtool.htm).
4. **Integrate trusted release signing.** Build an unsigned installer for PR
   smoke tests with no signing credentials. Signing runs only for trusted
   release commits, behind a restricted GitHub environment; use OIDC where
   supported, otherwise protected provider credentials, never private keys
   in the repository or logs. Sign the payload before creating both the ZIP
   and installer. Required signing failures stop publication of the Windows
   release; no silent fallback to unsigned files.
5. **Verify and publish final bytes.** Require the installer asset explicitly,
   for example `pymolish-<version>-Windows-X64-setup.exe`, alongside the ZIP
   and wheel. Verify Authenticode chains, publisher and timestamps using
   `signtool verify /pa /all /v /tw` and reject warnings/missing timestamps;
   check the installed files too. Extend artifact upload, release upload and
   `SHA256SUMS` to include the installer, with hashes computed after signing.
   Re-download and verify those exact assets. Do not re-sign or replace a
   published signed Windows version on a documentation-only rerun; changed
   release bytes require a new version. State signing status per artifact
   and platform instead of calling every download signed.
6. **Document the actual installation.** Update `README.md`, `docs/install.md`
   and `docs/troubleshooting.md` with the installer, publisher check, portable
   alternative and observed security results. For an incorrect Defender
   detection, retain the final file/hash and submit it through Microsoft's
   [software-developer submission](https://www.microsoft.com/en-us/wdsi/filesubmission);
   record the result and retest. No security-disable instructions.

### Checks and completion

- Keep the Windows Python suite. Add a runnable Windows packaging smoke check
  under `testing/tests/`: unattended install, installed headless launch from
  another directory, upgrade and uninstall, with exit codes checked and user
  data preserved. Exercise the check in CI; verify that tampering with a
  signed test copy fails verification and a missing installer fails delivery.
- On clean Windows 11 x64 without Python or a compiler, use a standard user
  and download the final release through a browser, retaining Mark-of-the-Web.
  Keep Defender and SmartScreen enabled; also test a machine with Smart App
  Control enforcing. Test the installer and ZIP independently, not just files
  copied from a CI workspace. Record OS/security versions, protection modes,
  file hashes, publisher, prompts and detection names.
- Install with spaces/non-ASCII paths; launch from Start; open a real Qt/OpenGL
  window; load/save PDB, mmCIF, SDF/MOL and PSE; export PNG. Exercise bundled
  `chem`/`fix` libraries and supported plugins, then upgrade and uninstall.
  Record unsupported external-plugin signatures separately. Test keyboard
  navigation and cancellation. Measure download/installed size and install
  and first-launch time here; no performance numbers are claimed in advance.
- Completion requires verified signed artifacts and successful protected
  download/install/launch/upgrade/uninstall trials. A local signature check
  or a clean antivirus scan alone is insufficient. If a reputation warning
  remains, record the packaging as built but keep the no-warning trial open;
  seek review or reconsider 137 B. Never call an untested download unblocked.

No macOS signing/notarization, Windows ARM build or MSI in this slice. At
shipment apply the repository version rules and reconcile this plan and the
three roadmap files with the measured results and any remaining limitation.

## 5e — Packages for Debian and Ubuntu

Requested 2026-12-09: "a deb package to be installed for Debian and Ubuntu
users" and a package "to be published on Ubuntu Launchpad PPA". Answers
154 and 155 ([PLAN-ANSWERS.md](../../PLAN-ANSWERS.md#decisions-154-and-155)).

Two packages, because one cannot do both jobs. Launchpad compiles from
source without network, so a PPA package runs on the Python and PySide6 of
Ubuntu. Checked on 2026-12-09 in the Ubuntu archive:

| Series | Python | PySide6 | numpy | PPA package |
| --- | --- | --- | --- | --- |
| noble, 24.04 | 3.12 | none | 1.26 | no: pymolish needs Python 3.13 |
| questing, 25.10 | 3.13 | 6.9.2 | 2.2 | not tried |
| resolute, 26.04 | 3.14 | 6.10.2 | 2.3 | yes |
| stonking, 26.10 | 3.14 | 6.11.2 | 2.4 | yes |

`pyproject.toml` still asks for PySide6 6.12, the version pymolish is
developed with; no series has it. The package depends on 6.10 because
the suite passes there, see the note at the top. The account's state on
Launchpad that day (`adekshlaq`): no OpenPGP key, Code of Conduct not
signed, no PPA; so nothing was uploaded.

- **The .deb of the Releases page.** `packaging/build_deb.sh` wraps
  `dist/pymolish` of the Linux CI job: `/opt/pymolish`, a link
  `/usr/bin/pymolish`, a menu entry and the icon. Version
  `<version>~bundle`, file `pymolish-<version>-amd64.deb` (GitHub rewrites
  a `~` in a file name). The CI job installs it and compares the version
  it reports. Built on Ubuntu 22.04, so that is the oldest system.
- **The PPA package.** `debian/` with debhelper and pybuild; native format,
  `debian/changelog` written by `packaging/ppa.sh` from `layer0/Version.h`
  of `HEAD`, version `<version>~ppa<release>.1`. It depends on the split
  PySide6 packages, recommends `python3-rdkit`, `python3-pdbfixer` and
  `libopenmm-plugins`, and conflicts with `python3-pymol`.
  `packaging/test_deb.sh` builds it in a container of the series, installs
  it and runs the suite as a normal user.

Found on the way:

- The wheel holds the launcher twice: the entry point of `pyproject.toml`
  and a script `setup.py` writes. `pip` overwrites one with the other;
  pybuild stops. The package build switches the second off
  (`debian/distutils.cfg`). Deleting it from `setup.py` is a removal of
  its own (on Windows it is `pymolish.bat`, a different name).
- Ubuntu's OpenMM is 8.1.2 and its PDBFixer 1.9, below the 8.2 and 1.12
  of the `fix` extra. The CPU platform, which `minimize` asks for, is in
  `libopenmm-plugins`, which nothing pulls in: hence the recommendation.
- PySide6 6.10 ends the Python object of a submenu with that of its
  action. The program holds the action; one test did not and was changed.
- PDBFixer 1.9 has no `_downloadCCDDefinition`: it fetches no ligand
  definitions. The test of that is skipped there.

### 5f — a conda package (question 156, open)

Asked by the user on 2026-12-09 ("consider publishing on conda", channel
`adrian-jasinski` at anaconda.org). Checked that day at anaconda.org:
conda-forge has PySide6 6.12.1, PDBFixer 1.12, OpenMM 8.6.1 and
rattler-build 0.81.0; the channel exists and has no package;
`pymol-open-source` 3.1.0 of conda-forge holds the same modules. The
options are in "Waiting for the user" of the roadmap. Nothing is built.

Open (roadmap order 8): the key, the Code of Conduct, the PPA and the
upload, which are the user's; a real window from each package. Not planned: Debian's own archive, a signed
apt repository of our own for the bundle, file associations.

## Additional ideas and acceptance

- **Version visible in the app:** reuse the existing About/version path to show
  the artifact's commit so feedback is attributable to the correct build.
- **Small smoke fixture:** bundle or otherwise supply a permitted local example
  for launch, rotation, selection, PNG export and PSE reopen without a download.
- **Artifact comparison:** report compressed size and startup time alongside
  build time before adding one-file packaging or more compiler optimization.
- **Reproducible feedback:** include the tested OS/GPU/Qt details and a short
  workflow checklist with each preview, without adding telemetry.

A milestone passes only after the downloaded artifact runs from a different
directory on a clean target machine without Python or the source checkout. Test
spaces/non-ASCII paths, file dialogs, a real GL context, supported plugins and
protected formats. Headless CI smoke checks supplement real desktop checks.
Building a wheel alone does not complete the executable-delivery request.
