# pymolish-studio — current roadmap

Updated 2026-12-03 at **4.103.0**. The browser page has its first
interface (40c, first part, in `pymolish-wasm`, no version here): a
toolbar, the Objects panel with the A, S, H, L, C menus of `pymol.menu`,
and saving to the browser's downloads. **Question 152** asks what comes
next there.

Tasks > Prepare Ligands... is new
(step 42, 4.103.0, a request of 2026-12-02 for a task like LigPrep): SMILES
or SDF files in; cleanup, charge states for a pH, tautomers, stereoisomers
and conformers; 3D structures with hydrogens out, as one object and an SDF
file. All of it is RDKit, but the charge states: by **answer 150 B** they
come from our own table of 27 common groups with typical pKa values, not
from a prediction for the molecule. Step 42 is finished. Of **question
151** the name is answered with A (Prepare Ligands..., as built); the form
of the result and the defaults are open and built as recommended.

Tasks > Prepare Structure... came the day before
(41c, 4.102.0): inspect a loaded structure, choose what to keep, make a
repaired copy with a report; ligands and ions are carried over untouched.
In Predict Structure... the Program field lists every copy of the engine
found on this computer (4.101.0, a request). **Question 148** is answered
with A: OpenFold3 covers "OpenFold", 41e is done. **Question 149** is
open: the local alignment search (41f) could not be tried here.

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
authorizes publication of the page through GitHub Pages; it is not
deployed: it waits for pull request 17 and the release it makes (answer
153 A, 2026-12-04: the landing page links to it with a button). Earlier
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
**41c shipped in 4.102.0**. Left: 41g, the advanced preparation, and 41f,
which waits for question 149.

| Read more | Contents |
| --- | --- |
| [Shipped state](PLAN-STATE.md) | Released versions and current capabilities. |
| [Decisions and finished work](PLAN-DONE.md) | Accepted choices, completed steps and their results. |
| [Background and deferred ideas](docs/plans/roadmap-background.md) | Review history, original draft corrections, settled-decision notes and work excluded from the current plan. |
| [User checks](docs/plans/roadmap-checks.md) | Detailed platform/account trials, manual checks and earlier observations. |

## Open work, in execution order

Orders 1 and 2 need other systems or accounts; proceed with order 3 when
those are unavailable. Step numbers and slice letters identify the detailed
plans and stay stable. Each implementation slice follows the version rules
in `AGENTS.md`; documentation alone takes no version.

| Order | Step | What is left | Exit condition |
| --- | --- | --- | --- |
| 1 | **27c** — [UI scale on Windows and macOS](docs/plans/27-ui-scale.md) | Push the branch, read the scale-test output in CI, and try a scale change by hand on each system. WSLg already uses the next-start fallback. | Both systems restore the live window within the target of two seconds, or are added to `theme.live_scale_blocker`. |
| 2 | **31 trial** — [Chat and agent tools](docs/plans/31-ai-agents.md) | Claude Code and ChatGPT work according to the user's 2026-11-26 report. Complete the [remaining provider, task and connector trials](docs/plans/roadmap-checks.md#completion-requirements-for-the-open-trials). | Five tasks recorded for one API-key provider and Claude Code; OpenRouter sign-in and conversation; one other system; one Codex connector call. |
| 3 | **38 rest** — [Documentation and demos](docs/plans/38-documentation.md) | Verify MP4 playback from GitHub posters after pushing; add a finished Chat turn picture/clip after order 2; complete the checklist's manual, platform and new-reader checks. | Clips play or fallback links are documented; the Chat picture is in `docs/assistant.md`; outstanding checks are recorded. |
| 4 | **5d trial** — [Windows installer](docs/plans/05-builds-binaries.md#5d--windows-installer-and-code-signing) | Installer built in 4.97.0; CI installs, upgrades, launches headless and uninstalls it on a runner. Try the downloaded installer by hand on a clean Windows desktop. Signing waits for question 138. | The downloaded installer installs, opens a real window, upgrades and uninstalls on clean Windows with protections on; checksums verify. The expected "unknown publisher" SmartScreen prompt is recorded, not hidden. |
| 5 | **39 trials** — [Install after cloning](docs/plans/39-source-install.md) | Scripts implemented in 4.96.1. Try complete installations on clean Debian/Ubuntu, Fedora, Windows x64 and Apple silicon, including the Linux Pixi fallback. | Record actual system-package installation, compiler/Pixi bootstrap, core/extras, rerun and a real Qt window on each system. Command simulations and a local Linux build already pass. |
| 6 | **40c** — [Browser interface](docs/plans/40-web-browser.md#slices-if-chosen) | 40b shipped in 4.98.1 and 4.98.2. First part of 40c built on 2026-12-03 in `pymolish-wasm` (toolbar, Objects panel, menus, downloads; local commit `5ba9a52`). Left: state controls, Scenes, Sequence, the menu bar and the other panels, in the order of question 152; `png` without a size in the core, with the next wheel. Publication (answers 142 A and 153 A) waits for pull request 17 and its release; the page is tested with the 4.103.0 wheel. | Each panel works on the static page with the pinned wheel; `npm test` in `pymolish-wasm` passes. |
| 7 | **41** — [Tasks: folding and structure preparation](docs/plans/41-tasks.md) | 41a in 4.99.0; 41b, 41d, 41e in 4.100.0; the engines found and listed in 4.101.0; 41c, the preparation core, in 4.102.0. Next 41g advanced preparation, one part per release (absent residues and caps, site-specific protonation, ligand states inside a complex (free ligands shipped as step 42 in 4.103.0), metals and covalent ligands, whole-complex relaxation; each needs its own dependency choice). 41f local alignment search waits for question 149: no database was downloaded, as the user asked, and running MMseqs2 was refused here. Engine and preparation trials on Windows and macOS are open. | Each selected slice passes its input, consent, result-preservation and real-backend checks; unsupported chemistry/platforms are explicit. No scientific engine or new dependency is added by the plan. |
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

Step 39 choices were answered on 2026-11-27: Linux system packages with
Pixi on Windows/macOS and as a Python fallback; core with an extras prompt.
Both recommended options are implemented in 4.96.1; no choice is pending.

[Answers 140 B and 141 B](PLAN-DONE.md#decisions-140-and-141) were given
on 2026-11-30 and 40b is built (4.98.1, 4.98.2).
[Answers 142–147 A](PLAN-DONE.md#decisions-142147) were also given on
2026-11-30: publish the browser page through GitHub Pages and follow all
recommended Tasks choices. **No question among 142–147 remains open.**
The page is not published yet (see the checks below).
[Answer 153 A](PLAN-DONE.md#decision-153) was given on 2026-12-04: the
page stays at its own address and the landing page gets a button. Tasks is order 7: 41a in 4.99.0, 41b, 41d
and 41e in 4.100.0, 41c in 4.102.0; next the advanced preparation (41g). New preparation dependencies
will be selected in their own later slices. The folding engines are not
dependencies of pymolish: they install, on request, into environments of
their own.

[Answer 148 A](PLAN-DONE.md#decision-148) was given on 2026-12-02:
OpenFold3 covers "OpenFold"; 41e is done.

**Question 149 (open), local alignment search (41f).** The user asked on
2026-12-02 to continue folding without downloading the databases. Only the
MMseqs2 program was downloaded (19 MB,
`~/.cache/pymolish-tools/mmseqs-download/mmseqs.tar.gz`, not unpacked);
the session's permission check refused to run it, so no search was tried
and nothing of 41f was built.

- **A (recommended):** a search with plain MMseqs2 in any database you make
  yourself with `mmseqs createdb` from a FASTA file: one alignment per
  chain, fed to Boltz-2 and OpenFold3 as files; chains of a complex are not
  paired. Needs MMseqs2 runnable here: allow the session to run it, or
  install it (`sudo apt install mmseqs2`, or bioconda).
- **B:** ColabFold's own search (`colabfold_search`) with its databases,
  paired for complexes. Its databases are about 1 TB by its documentation
  (an estimate, not measured), so it cannot be tried on this machine
  without the download you ruled out.
- **C:** leave 41f out; alignments stay files or the ColabFold server.

[Answer 150 B](PLAN-DONE.md#decision-150) was given on 2026-12-02 for step
42 (ligand preparation) and is built in 4.103.0: the charge states for a pH
come from our own table of common groups on RDKit, with no new dependency.

**Question 151, small choices of step 42.** The name is answered
(2026-12-03, **A**): Tasks > Prepare Ligands..., page Ligands, as built in
4.103.0. Two parts are **open**, built as recommended until you say
otherwise:

- The result in the session: **A (built)** one object with a state per
  structure, as `load` does with an SDF file. **B:** one object per
  structure. **C:** one object per ligand.
- Defaults: **A (built)** pH 7.0 ± 2.0, at most 32 structures per ligand,
  tautomers and stereoisomers on, one conformer. **B:** pH 7.4. **C:** a
  narrower pH range (fewer states).

**Question 152 (open), what comes next in the browser (40c).** The first
part is built; the [plan](docs/plans/40-web-browser.md#question-152--what-comes-next-in-40c)
has the detail.

- **A (recommended):** state controls under the object list and the
  Scenes panel, then Sequence; one panel per commit, on the 4.98.2 wheel.
- **B:** the menu bar of the desktop first (written again by hand: it is
  Qt code, not data).
- **C:** publish before more panels: push, release a wheel, turn Pages on.

Built as recommended until you say otherwise: the toolbar has words, not
icons; a new wheel comes with the next core change the page needs.

[Answer 139 A](PLAN-DONE.md#decision-139) is recorded and built.
[Answer 137 A](PLAN-DONE.md#decision-137) is recorded
with signing skipped for now; question 138 (signing provider) is
**deferred**, not open: it comes back when the user asks for signing.
[Answers 128 and 129](PLAN-DONE.md#decisions-128-and-129) remain recorded.
Details are in [5d](docs/plans/05-builds-binaries.md#choices-before-implementation).

The following checks remain:

- **Merge [pull request 17](https://github.com/adrian-jasinski/pymolish-studio/pull/17)**
  (`feature17` to master, 4.99.0 to 4.103.0; you chose to merge it
  yourself, 2026-12-04). It is what the browser page waits for: master
  is at 4.98.2 since pull request 16 was merged on 2026-12-04, but its
  CI failed in one Windows test (`test_footer_row`), so the release job
  did not run and the newest release is still v4.97.0. `feature17` has
  the fix; CI run 47126612156 on `1bc8c76d` passed every job on all
  three systems. After the merge: master's CI makes release v4.103.0
  with the wheel; then push `pymolish-wasm` (one local commit, `ccd7b03`,
  names the 4.103.0 wheel) and its Pages workflow deploys
  <https://adrian-jasinski.github.io/pymolish-wasm/>. That workflow
  failed on 2026-12-04 (run 47332456360) only because no release had the
  wheel. The landing page's new button points there and is a dead link
  between the merge and that deployment.
- Reload the browser page (<http://localhost:8000/>, served from
  `~/code/pymolish-wasm`; the 4.98.2 wheel is in its `wheels/`, not
  committed) and try the new interface on your GPU: the rows and the A,
  S, H, L, C menus, Presets, Open, Get with a PDB ID, Save, a menu with
  the keyboard alone, a narrow window, another browser than Chrome. Note
  the frame rate and anything missing. Here it ran only in headless
  Chrome 158 with software WebGL. Try UI scale,
  right-button dragging and FXAA on Windows and macOS by hand.
- Download the Windows installer from CI or the release, run it on a
  clean Windows desktop (order 4): note the SmartScreen prompt, open a
  window, install a newer build over it, uninstall from Installed apps.
- Try the source installer on clean systems (order 5), including its
  optional extras, refusal/retry path and the printed launch command.
  Windows cmd preview was checked here, not a compiler installation;
  macOS/Fedora routes were simulated, not run on those systems.
- `.venv` holds 4.102.0 (read on 2026-12-03); your pymolish ran from it
  during this run, so 4.103.0 was built and tested in a scratch
  environment: rebuild `.venv` to get it.
- Try Tasks > Prepare Ligands... on ligands of yours
  ([docs](docs/editing-analysis.md#prepare-ligands)): paste SMILES, add an
  SDF file, read the groups and states in the report and in `ligands.sdf`,
  step through the states of the object, try Cancel with several
  conformers. Look hardest at the charge states: the pKa values of the
  table were written from memory and not checked against a source. Here
  the page ran in the real window code without a screen (offscreen), not
  by mouse or keyboard, and not on Windows or macOS.
- Try Tasks > Prepare Structure... on a structure of yours
  ([docs](docs/editing-analysis.md#prepare-a-structure)): untick a ligand,
  choose a finding, prepare with and without Relax, read the report, Cancel
  a relaxation. Here it ran in the real window only on 1OKY, by keyboard.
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
- Read the [documentation](docs/README.md), test the video posters after
  the push, and choose which faults listed in [plan 38](docs/plans/38-documentation.md)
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
