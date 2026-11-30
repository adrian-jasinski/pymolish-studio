# pymolish-studio — current roadmap

Updated 2026-11-30 at **4.99.0**. Slice **41a** shipped: Tasks in the
menu bar and the toolbar, and Predict Structure... with Boltz-2 run from
its own environment (4.99.0). Questions 140 and 141 are answered
with B: pymolish goes to the browser through WebAssembly, with a static
HTML and JavaScript page in the new repository `pymolish-wasm`. Slice
**40b** shipped the same day: the core builds as a Pyodide wheel (4.98.1,
CI job `build-Pyodide`), spheres, surfaces and labels draw in WebGL 2
(4.98.2), and the first page in `pymolish-wasm` loads, draws, rotates and
picks. What is left of step 40 is 40c, order 6. Answer 142 A authorizes
publication of the existing page through GitHub Pages; deployment is being prepared. Earlier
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
4.99.0:** the Tasks menu between Setting and Scene, the Tasks button after
Presets, and Predict Structure... with Boltz-2 2.2.1 in its own
environment; tried on the RTX 5070 Laptop GPU with ubiquitin, a dimer of
it without network and streptavidin with biotin. Next is 41b, LocalFold.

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
| 6 | **40c** — [Browser interface](docs/plans/40-web-browser.md#slices-if-chosen) | 40b shipped in 4.98.1 and 4.98.2 (one view, a command line). Next: the panels in HTML and JavaScript in `pymolish-wasm`, the Objects panel first; publication through GitHub Pages is approved by answer 142 A and is being prepared. | Each panel works on the static page with the pinned wheel; `npm test` in `pymolish-wasm` passes. |
| 7 | **41** — [Tasks: folding and structure preparation](docs/plans/41-tasks.md) | 41a shipped in 4.99.0 (Tasks menu and button, Boltz-2 prediction with alignment files, consented ColabFold search or none). Next 41b LocalFold through the browser, then 41c preparation core, 41d ESMFold, 41e OpenFold, 41f local MSA, 41g advanced preparation. | Each selected slice passes its input, consent, result-preservation and real-backend checks; unsupported chemistry/platforms are explicit. No scientific engine or new dependency is added by the plan. |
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
Publication is being prepared. Tasks is order 7: 41a (Boltz-2) shipped in
4.99.0; next LocalFold, preparation core, then the remaining engines and
advanced work. New preparation dependencies will be selected in their own
later slices; none was added by 41a.

[Answer 139 A](PLAN-DONE.md#decision-139) is recorded and built.
[Answer 137 A](PLAN-DONE.md#decision-137) is recorded
with signing skipped for now; question 138 (signing provider) is
**deferred**, not open: it comes back when the user asks for signing.
[Answers 128 and 129](PLAN-DONE.md#decisions-128-and-129) remain recorded.
Details are in [5d](docs/plans/05-builds-binaries.md#choices-before-implementation).

The following checks remain:

- `feature16` was merged through `1867d0cb` (PRs 14 and 15); CI run
  46011573049 passed every job, Windows py313 included. 4.98.0 (the
  Movie button), 4.98.1 to 4.98.2 (the browser build, with the new
  CI job `build-Pyodide`) and 4.99.0 (Tasks, 41a) are committed locally,
  not pushed;
  `pymolish-wasm` has two local commits, not pushed.
- Open the browser page in your own browser, on your GPU: in
  `~/code/pymolish-wasm` run `python3 -m http.server 8000` and open
  <http://localhost:8000/> (the 4.98.2 wheel is in its `wheels/`, not
  committed). Rotate 1tii, try `?pdb=` with an entry of yours, spheres,
  surface and labels; note the frame rate and anything missing. Here it
  ran only in headless Chrome with software WebGL. Try UI scale,
  right-button dragging and FXAA on Windows and macOS by hand.
- Download the Windows installer from CI or the release, run it on a
  clean Windows desktop (order 4): note the SmartScreen prompt, open a
  window, install a newer build over it, uninstall from Installed apps.
- Try the source installer on clean systems (order 5), including its
  optional extras, refusal/retry path and the printed launch command.
  Windows cmd preview was checked here, not a compiler installation;
  macOS/Fedora routes were simulated, not run on those systems.
- Try Tasks > Predict Structure... with your own Boltz-2: install it as in
  [docs/structures.md](docs/structures.md#predict-a-structure-with-boltz-2)
  (here it is in `~/.cache/pymolish-boltz/venv`, model files in
  `~/.boltz`, 7.6 GB), fold one of your proteins, try the consent window
  of the ColabFold search, Cancel, and quitting during a run. Tried here
  only on Linux (WSL2) with the RTX 5070 Laptop GPU. Restart your
  pymolish once: `.venv` was rebuilt at about 15:20 while it ran.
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
