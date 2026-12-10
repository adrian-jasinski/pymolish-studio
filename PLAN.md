# pymolish-studio — current roadmap

Updated 2026-12-09 at **4.106.0**. A request of that day: packages for
Debian and Ubuntu (5e, answers 154 and 155). The Linux bundle also comes
as a .deb on the Releases page, and `debian/` is a source package for a
Launchpad PPA, for Ubuntu 26.04 and 26.10. Nothing is uploaded: the
account `adekshlaq` has no key, no signed Code of Conduct and no PPA yet
(order 8). Question **156** is open: a conda package. Before it, 4.105.0, also a
request of that day and not a plan slice: S > cartoon and Presets > cartoon name "wired cartoon" and "wired
cylinders" apart, S > cartoon has "cylinders", "contour cartoon" comes
without and with surface, and the themes graphite and forest are new
(step 15 stays finished). Prepared ligands come as a group
with one object per ligand (42b, 4.104.0, the user's wish after trying
4.103.0). The user answered the last open questions that day: **149**
(alignments from the ColabFold server, or a local search in a database
whose folder is asked for and remembered), **151** (defaults as built) and
**152 A** (in the browser: state controls and Scenes, then Sequence); since
2026-12-09 question 156 is open. The user reported that the browser page, Prepare
Ligands... and Prepare Structure... work. Which commands of the pymolish
plugin are not here is listed in
[12-commands-not-ported.md](docs/plans/12-commands-not-ported.md).

The browser page is live since 2026-12-04 at
<https://adrian-jasinski.github.io/pymolish-wasm/> with the 4.103.0
wheel. It has its first interface (40c, first part, in `pymolish-wasm`,
no version here): a toolbar, the Objects panel with the A, S, H, L, C
menus of `pymol.menu`, and saving to the browser's downloads. Since
2026-12-10 `pymolish-wasm` also has the desktop's toolbar icons and the
4.106.0 wheel with its presets, and starts with 1hpv, which has a ligand
and two chains and has the Palette and Background buttons (commit `d8739d3`, pushed by
the user that day; `ca47458` and `f7e50b8`, local):
its Pages run 48536941746 failed with "release not found", so the live
page stays as it was until release v4.106.0 exists. Release
v4.103.0 still has no macOS bundle (checked 2026-12-07), and CI builds
none since 2026-12-10: the user had the macOS job removed, because GitHub
gave it no runner (commit `152212de`). Mac users build from source. Answered
questions have their own file since 2026-12-07:
[PLAN-ANSWERS.md](PLAN-ANSWERS.md).

Tasks > Prepare Ligands... (step 42, 4.103.0, a request of 2026-12-02 for
a task like LigPrep): SMILES or SDF files in; cleanup, charge states for
a pH, tautomers, stereoisomers and conformers; 3D structures with
hydrogens out, as a group of objects (4.104.0) and an SDF file. All of it
is RDKit, but the charge states: by **answer 150 B** they come from our
own table of 27 common groups with typical pKa values, not from a
prediction for the molecule. Step 42 is finished.

Tasks > Prepare Structure... came the day before
(41c, 4.102.0): inspect a loaded structure, choose what to keep, make a
repaired copy with a report; ligands and ions are carried over untouched.
In Predict Structure... the Program field lists every copy of the engine
found on this computer (4.101.0, a request). **Question 148** is answered
with A: OpenFold3 covers "OpenFold", 41e is done. **Question 149** is
answered (2026-12-07): the local alignment search (41f) is the next slice
of step 41; it could not be tried here so far.

Tasks > Predict Structure... has four
engines: Boltz-2 (41a, 4.99.0), and ESMFold v1, OpenFold3 and LocalFold in
the browser (41d, 41e, 41b, 4.100.0). Each installs into its own
environment on Python 3.13, as the user asked, from the window, from
`./install --engines=...` or `python -m pymol.tasks.install`. Questions 140 and 141 are answered
with B: pymolish goes to the browser through WebAssembly, with a static
HTML and JavaScript page in the new repository `pymolish-wasm`. Slice
**40b** shipped the same day: the core builds as a Pyodide wheel (4.98.1,
CI job `build-Pyodide`), spheres, surfaces and labels draw in WebGL 2
(4.98.2), and the first page in `pymolish-wasm` loads, draws, rotates and
picks. What is left of step 40 is the rest of 40c, order 6. Answer 142 A
authorized publication of the page through GitHub Pages; it is live
since 2026-12-04 at
<https://adrian-jasinski.github.io/pymolish-wasm/> (answer 153 A: the
landing page links to it with a button). Earlier
the same day the Movie button moved to the row under the object list
(step 32, finished again).

Step **5d** (4.97.0) ships an unsigned per-user
Windows installer (`pymolish-<version>-Windows-X64-setup.exe`, Inno Setup
6.7.1) beside the portable ZIP; CI builds it, installs, upgrades, launches
and uninstalls it. What is left of 5d is the clean-machine trial, order 4.

Before that, step **39a** (4.96.1) added source-install scripts;
the user's choices are recorded: Linux system packages, Pixi on Windows /
macOS and as a Python fallback, core with a prompt for extras. The local
build and suite passed (1257 passed, 206 skipped); clean-machine platform
trials remain in order 5. The existing neon palette (4.95.0) and one-row
footer (4.96.0) are now recorded in the shipped-state files too.

The user's request to implement 15q,
15r and 21g answered **question 139** with A (both slices). Shipped: the
glow, outline and smoothing in pictures of any size (15q, 4.92.0), the
glow in ray-traced pictures (15r, 4.93.0), undo of every step (21g,
4.94.0) and the removal of what only stood for the commercial build
(4.94.1). Steps 15 and 21 are finished. Answer **129 A** keeps Solid as
the default surface. The Windows installer request adds **5d**, order 4.
Question **137 A** is recorded: a per-user Inno Setup `.exe` plus the
portable ZIP, **unsigned for now**; signing (question 138) is deferred
until the user asks for it.
The installer was planned and built on 2026-11-27 (4.97.0); see the
note at the top of [plan 5](docs/plans/05-builds-binaries.md).

Keep Qt Widgets with PySide6. Follow [AGENTS.md](AGENTS.md): smaller,
faster, simpler, prettier.

**Tasks, step 41** ([plan](docs/plans/41-tasks.md)), order 7: the user
answered **143–147 A** (directories here, external model environments,
**Structure Preparation**, folding first, LocalFold through the browser,
current-extra preparation before advanced chemistry). **41a shipped in
4.99.0** (the Tasks menu and button, Boltz-2). On 2026-12-01 the user asked
for more folding engines, installable with Python 3.13, and for measured
speed: **41b, 41d and 41e shipped in 4.100.0** (LocalFold, ESMFold v1,
OpenFold3, the installer, the faster PAE picture). On 2026-12-02 the
user asked for the engines to be found automatically (4.101.0), for the
rest of folding without a database download, and for the preparation:
**41c shipped in 4.102.0**. Left: 41f, the local alignment search as
answer 149 describes it, then 41g, the advanced preparation.

| Read more | Contents |
| --- | --- |
| [Shipped state](PLAN-STATE.md) | Released versions and current capabilities. |
| [Answered questions](PLAN-ANSWERS.md) | Every answer of the user and every choice made while building, with its state. |
| [Finished work](PLAN-DONE.md) | Completed steps, shipped milestones and their results. |
| [Background and deferred ideas](docs/plans/roadmap-background.md) | Review history, original draft corrections, settled-decision notes and work excluded from the current plan. |
| [User checks](docs/plans/roadmap-checks.md) | Detailed platform/account trials, manual checks and earlier observations. |

## Open work, in execution order

Orders 1 and 2 need other systems or accounts; proceed with order 3 when
those are unavailable. Step numbers and slice letters identify the detailed
plans and stay stable. Each implementation slice follows the version rules
in `AGENTS.md`; documentation alone takes no version.

| Order | Step | What is left | Exit condition |
| --- | --- | --- | --- |
| 1 | **27c** — [UI scale on Windows and macOS](docs/plans/27-ui-scale.md) | Push the branch, read the scale-test output in CI (Windows; macOS has no CI job since 2026-12-10), and try a scale change by hand on each system. WSLg already uses the next-start fallback. | Both systems restore the live window within the target of two seconds, or are added to `theme.live_scale_blocker`. |
| 2 | **31 trial** — [Chat and agent tools](docs/plans/31-ai-agents.md) | Claude Code and ChatGPT work according to the user's 2026-11-26 report. Complete the [remaining provider, task and connector trials](docs/plans/roadmap-checks.md#completion-requirements-for-the-open-trials). | Five tasks recorded for one API-key provider and Claude Code; OpenRouter sign-in and conversation; one other system; one Codex connector call. |
| 3 | **38 rest** — [Documentation and demos](docs/plans/38-documentation.md) | The MP4 files did not show on GitHub and left the repository on 2026-12-09; six new clips (19 to 31 s, listed in [docs/media/README.md](docs/media/README.md#clips)) wait in `~/pymol_movies/` for the user to put them on YouTube. With the links: link each clip from its guide, the README and the website. Add a finished Chat turn picture/clip after order 2; complete the checklist's manual, platform and new-reader checks. | Each of the six clips opens from its guide by a YouTube link; the Chat picture is in `docs/assistant.md`; outstanding checks are recorded. |
| 4 | **5d trial** — [Windows installer](docs/plans/05-builds-binaries.md#5d--windows-installer-and-code-signing) | Installer built in 4.97.0; CI installs, upgrades, launches headless and uninstalls it on a runner. Try the downloaded installer by hand on a clean Windows desktop. Signing waits for question 138. | The downloaded installer installs, opens a real window, upgrades and uninstalls on clean Windows with protections on; checksums verify. The expected "unknown publisher" SmartScreen prompt is recorded, not hidden. |
| 5 | **39 trials** — [Install after cloning](docs/plans/39-source-install.md) | Scripts implemented in 4.96.1. Try complete installations on clean Debian/Ubuntu, Fedora, Windows x64 and Apple silicon, including the Linux Pixi fallback. | Record actual system-package installation, compiler/Pixi bootstrap, core/extras, rerun and a real Qt window on each system. Command simulations and a local Linux build already pass. |
| 6 | **40c** — [Browser interface](docs/plans/40-web-browser.md#slices-if-chosen) | 40b shipped in 4.98.1 and 4.98.2. First part of 40c built on 2026-12-03 in `pymolish-wasm` (toolbar, Objects panel, menus, downloads; commit `5ba9a52`, pushed). Left, in the order of answer 152 A (2026-12-07): state controls under the object list, the Scenes panel, Sequence, then the menu bar and the other panels, one panel per commit; `png` without a size in the core (not fixed in 4.106.0). The toolbar has the desktop's icons since 2026-12-10, on the 4.106.0 wheel, and the page starts with 1hpv and it has the Palette and Background buttons (commit `d8739d3`, pushed; `ca47458` and `f7e50b8`, local; Pages run 48536941746 failed: the workflow needs release v4.106.0). Published 2026-12-04 with the 4.103.0 wheel (answers 142 A and 153 A). | Each panel works on the static page with the pinned wheel; `npm test` in `pymolish-wasm` passes. |
| 7 | **41** — [Tasks: folding and structure preparation](docs/plans/41-tasks.md) | 41a in 4.99.0; 41b, 41d, 41e in 4.100.0; the engines found and listed in 4.101.0; 41c, the preparation core, in 4.102.0. Next 41f, the local alignment search (answer 149, 2026-12-07): the alignment list of Predict Structure... gets a local search beside the ColabFold server; it asks for the database folder, or shows the command that downloads the databases with the disk space they need, and remembers the folder. Building it needs MMseqs2 runnable in the session, which was refused on 2026-12-02. Then 41g advanced preparation, one part per release (absent residues and caps, site-specific protonation, ligand states inside a complex (free ligands shipped as step 42 in 4.103.0), metals and covalent ligands, whole-complex relaxation; each needs its own dependency choice). Engine and preparation trials on Windows and macOS are open. | Each selected slice passes its input, consent, result-preservation and real-backend checks; unsupported chemistry/platforms are explicit. No scientific engine or new dependency is added by the plan. |
| 8 | **5e upload and trials** — [Debian and Ubuntu packages](docs/plans/05-builds-binaries.md#5e--packages-for-debian-and-ubuntu) | Both packages built in 4.106.0 and tried in containers only. The user registers a key, signs the Code of Conduct, creates `ppa:adekshlaq/pymolish` and uploads the source packages ([how](docs/build.md#publish-to-the-ppa)); the docs already name that PPA. The .deb of the Releases page appears with the first master CI run that has the "Pack .deb" step. | Launchpad builds the package for 26.04 and 26.10; `apt install pymolish` from the PPA and the .deb of the release each open a real window on a desktop. |
| any time | **1b** — [Measured performance work](docs/plans/01-performance-gpu.md) | Profile surface triangulation and sticks/lines drawn as triangles on a quiet machine; driver comparisons also need Windows/macOS. | Each change has before/after measurements. |

The remaining documentation, the Windows installer trial and the
source-install trials are orders 3, 4 and 5; they wait for a push or a
clean machine, so the browser work (order 6) can go ahead here. Answer 129 needs no code change: Solid stays the
default and Solid (grid) remains optional.

The Windows request reopens step 5 after its completed bundle work; 5c
stays shelved. An installer alone cannot establish Windows trust: until
signing is added, SmartScreen will show an "unknown publisher" prompt for
the downloaded installer. No plan can guarantee that SmartScreen, Defender
or a managed-device policy will never block a build.

## Waiting for the user

**Question 156 is open** (2026-12-09), on the user's "consider publishing
on conda" with the account `adrian-jasinski` at anaconda.org:

- **156 — a conda package?** Checked that day: conda-forge has PySide6
  6.12.1, PDBFixer 1.12 and OpenMM 8.6.1, the versions pymolish is
  developed with, for Linux, Windows and macOS, and `pixi.toml` already
  takes the native libraries from there. The channel `adrian-jasinski`
  exists and is empty. conda-forge's `pymol-open-source` holds the same
  Python modules, so the two cannot share an environment.
  - **A (recommended):** a recipe in this repository, built with
    rattler-build in the CI build jobs (Linux and Windows; macOS has
    no job since 2026-12-10) and uploaded to the channel
    `adrian-jasinski` when master changes. Needs an API token of
    anaconda.org as a repository secret, which only the user can make.
    Install: `conda install -c adrian-jasinski -c conda-forge pymolish`.
    One feature slice (5f).
  - **B:** a conda-forge feedstock. Installs from conda-forge alone and
    conda-forge builds it, but the recipe is reviewed first and every
    release is a pull request there.
  - **C:** no conda package; the wheels, bundles and Debian packages stay
    the ways to install.

Answered questions are in
[PLAN-ANSWERS.md](PLAN-ANSWERS.md), newest first; the last were
[154 and 155](PLAN-ANSWERS.md#decisions-154-and-155) on
2026-12-09. Question 138 (signing provider) is **deferred**, not open:
it comes back when the user asks for signing
([5d](docs/plans/05-builds-binaries.md#choices-before-implementation)).

One thing is needed from you before 41f can be built: MMseqs2 that the
session may run. Only the program was downloaded on 2026-12-02 (19 MB,
`~/.cache/pymolish-tools/mmseqs-download/mmseqs.tar.gz`, not unpacked)
and the permission check refused to run it. Allow it, or install it
(`sudo apt install mmseqs2`, or bioconda).

The following checks remain:

- The browser page is live since 2026-12-04:
  <https://adrian-jasinski.github.io/pymolish-wasm/>, with the 4.103.0
  wheel; the landing page and your personal page link to it. Pull request
  17 is merged (master at 4.103.0). **Release v4.103.0 has no macOS
  bundle** (checked 2026-12-07: seven files, none for macOS). GitHub gave
  no macOS runner to `build-MacOS (py313)`, so you chose to publish the
  release by hand from what master's CI run 47336539143 had built (Linux,
  Windows ZIP and installer, three wheels, checksums). That run ended on
  2026-12-04 after six attempts as failed: the job was cancelled and the
  release job skipped. On 2026-12-10 you had the macOS job taken out of
  CI (commit `152212de`): releases from the next one on hold no macOS
  bundle, and the README, the install guide and the landing page send Mac
  users to the one-command build (`b55f495b`); the last release with a
  Mac file is v4.97.0 (read from the Releases page that day). To build
  macOS in CI again, revert those two commits. The landing page changes
  when master has them.
- Publish the PPA (order 8). Your Launchpad account `adekshlaq` has no
  OpenPGP key, no signed Code of Conduct and no PPA (read from Launchpad
  on 2026-12-09), and this machine has no key (`gpg --list-secret-keys`
  is empty) and no `dput`. Do the five steps of
  [Publish to the PPA](docs/build.md#publish-to-the-ppa) once, in your
  browser and terminal; then the three commands there for `resolute` and
  for `stonking`, or ask for them to be run. The password of the account
  is not needed for an upload and was not read or used.
- After the push below, download the .deb from the CI run or the release
  and install it on a desktop of yours (`sudo apt install ./pymolish-<version>-amd64.deb`):
  it was tried here only in an Ubuntu 26.04 container without a screen,
  with a bundle of an old local build.
- Branch `feature18` is pushed and pull request 18 is open (checked
  2026-12-10; the commits of that day are local, among them `152212de`,
  which removes the macOS job): it holds the
  plan commits, 4.104.0, 4.105.0 and 4.106.0 on top of master's merge of
  pull request 17. Its CI run 48507238513 had passed every job but the
  two macOS ones, which waited for a runner. Push the branch: the next
  run has no macOS job. Then merge it: master's CI
  and release v4.106.0 come only after that.
- Then push `main` of `pymolish-wasm` (two commits are local: `ca47458`,
  1hpv at the start; `f7e50b8`, Palette and Background). You pushed
  `d8739d3` (toolbar icons, wheel 4.106.0) and your `0a6b54a` on
  2026-12-10: the Pages run 48536941746 failed with "release not found",
  because the workflow takes the wheel from release v4.106.0. The live
  page was left as it is. Look at the icons first if you like: put the wheel in
  `wheels/` and serve the folder (README of `pymolish-wasm`).
- Look at the themes graphite and forest and at "wired cylinders" in the
  window: 4.105.0 was checked headless only (ray-traced pictures, which
  show no background gradient).
- Try UI scale, right-button dragging and FXAA on Windows and macOS by
  hand. (The live browser page works, by your report of 2026-12-07; the
  frame rate and other browsers than yours are not recorded.)
- Read [the list](docs/plans/12-commands-not-ported.md) of the plugin's
  commands that are not here (21 with nothing in their place) and say
  which you use.
- Download the Windows installer from CI or the release, run it on a
  clean Windows desktop (order 4): note the SmartScreen prompt, open a
  window, install a newer build over it, uninstall from Installed apps.
- Try the source installer on clean systems (order 5), including its
  optional extras, refusal/retry path and the printed launch command.
  Windows cmd preview was checked here, not a compiler installation;
  macOS/Fedora routes were simulated, not run on those systems.
- Prepare Ligands... works, by your report of 2026-12-07. New in 4.104.0
  and tried here only in the window code without a screen: the result is
  a group with one object per ligand, the first shown and the others
  switched off. Look at it once with ligands of yours
  ([docs](docs/editing-analysis.md#prepare-ligands)). The pKa values of
  the table are still not checked against a source.
- In Predict Structure... open the Program list: it should show the three
  engines installed here; with an engine of your own in a conda environment
  it should show that one too (tried here only with a stand-in on `PATH`).
- Try Tasks > Predict Structure... with each engine
  ([docs](docs/structures.md#predict-a-structure)): fold one of your
  proteins, try the consent window, Cancel and quitting during a run. The
  three engines are installed here in `~/.local/share/pymolish-studio/engines`
  (about 22 GB) with model files in `~/.boltz`, `~/.cache/huggingface` and
  `~/.openfold3` (about 18 GB); `~/.cache/pymolish-boltz` keeps only
  logs and trial runs of mine (small) and can go. Try LocalFold in your own browser
  with your GPU, then Import Result...: here it ran only in headless Chrome
  on the CPU. Try `install.cmd --engines "boltz"` on Windows. `.venv` was
  rebuilt several times on 2026-12-01 while no pymolish ran.
- Try the new Undo in your own window: a few typed lines and menu rows,
  a drag of atoms in Editing mode, then Undo/Redo and their tooltips
  (checked here only by a script in the real window under WSLg, without
  a mouse drag). Save a picture with glow on (Draw (fast) and Ray) on
  your GPU.
- Complete the account and task trials for order 2; record commands,
  errors, time, tokens and the system used.
- Put the six clips of `~/pymol_movies/` on YouTube and send the links
  (order 3).
- Read the [documentation](docs/README.md) and choose which faults listed in [plan 38](docs/plans/38-documentation.md)
  should become repair tasks.
- Review the recent presets, footer, surface and glow changes in your own
  window, including Presets > light > glow on your GPU (tried only on the
  integrated AMD GPU under WSLg). The [detailed checklist](docs/plans/roadmap-checks.md) keeps the
  individual checks, CPK comparison and optional reference-picture cleanup.

## Working rules

- One implementation slice per session/PR; start from its linked plan.
- Follow [AGENTS.md](AGENTS.md) for versioning, checks and plan upkeep.
- Keep file formats, supported commands and plugin loading working; report
  checks that could not run. [Full completion criteria](docs/plans/roadmap-background.md#shared-completion-criteria).
- Deferred ideas stay outside the current work until requested. MAFFT stays
  separately installed; provider SDKs stay in the lazy `ai` extra; builds
  stay on GitHub Actions (5c remains shelved).
