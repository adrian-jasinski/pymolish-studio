# AGENTS.md — rules for AI agents working on pymolish-studio

pymolish-studio is a fork of open-source PyMOL (C++ core + Python API + Qt GUI).
Upstream is no longer merged (decided 2026-11-16): judge a change by this code base alone.
The goal of the fork: **smaller, faster, simpler, prettier**. Every change is
judged against those four words, in that order of ease: delete first, speed up
second, simplify third, beautify fourth.

## 1. Mindset: ponytail

Follow https://github.com/dietrichgebert/ponytail. Short form:

1. Does it need to exist? If speculative, skip it and say so in one line.
2. Stdlib / C++17 standard library does it? Use that.
3. Platform or already-linked library does it (Qt, numpy, OpenGL, GLM)? Use that.
4. Only then write the minimum code that works.

- Deletion beats addition. Boring beats clever.
- No abstraction with one user. No config for a value that never changes. No "for later" scaffolding.
- Shortest working diff wins. Fewest files touched.
- Mark deliberate shortcuts with a `ponytail:` comment naming the ceiling and the upgrade path.
- Non-trivial logic leaves one runnable check behind (a test in `testing/tests/` or a Catch2 case). Trivial one-liners need none.
- Output: code first, then at most three lines on what was skipped and when to add it.

## 2. Priorities (what to work on, in order)

### 2.1 Clean
- Remove dead code, unused features, legacy paths. Done in 4.1 to 4.4: Tk, GLUT, other Qt bindings, OpenVR, VTK-m, COLLADA, MMTF, RPC/HTTP, mpeg_encode. Kept on purpose: VMD plugins + netcdf, `xwin.py`, `povray.py`. Settings removed from `layer1/SettingInfo.h` must leave a `REC__( idx,  ),` placeholder: the table is positional.
- Before deleting a feature: `grep -rn` for every reference (Python, C++, `.pml`, tests, `data/`), delete all of them in the same PR, run the test suite.
- One removal per PR. Title it `remove: <thing>`. The commit body lists what was deleted and why nothing depends on it.

### 2.2 Dependencies
- Runtime Python deps: `numpy` and `PySide6`. Nothing else without an explicit reason written in the PR.
- Approved optional Python deps (2026-11-14), imported lazily, shipped in release bundles, extras for `pip`: `rdkit` (extra `chem`; SMILES, ligand `clean`), `pdbfixer` + `openmm` (extra `fix`; structure repair and relaxation). See `docs/plans/12-native-commands.md`, `13-structure-cleanup.md`.
- Native deps: OpenGL, GLEW, GLM, libpng, freetype; optional msgpack-c (BinaryCIF), netcdf (VMD plugins), nlohmann-json (glTF). Nothing else without a kept feature behind it.
- Never vendor a library when the system package or a header-only include does the job. Never add a dependency for something a few lines can do.
- Pin dev tools exactly in `pyproject.toml` `[project.optional-dependencies].dev`; keep runtime deps as floors (`>=`).
- Updating a library: bump, build, run tests, read the changelog for breaking changes, done. No wrapper layers "to isolate us from the library".

### 2.3 Speed
- Measure first. Use `testing/tests/performance/` or a `timeit`/`perf` run; put the before/after numbers in the PR.
- Order of attack: algorithmic fix > fewer allocations / copies > SIMD or OpenMP (`--use-openmp` already exists) > GPU.
- GPU means the shaders in `data/shaders/` and the CGO / Scene rendering path in `layer1/`. Prefer moving work into existing shaders over adding a compute framework. No CUDA / OpenCL / Vulkan without a measured 5x win on a real workload.
- Keep the GUI thread responsive: long work goes off-thread or into the existing C++ layer, never in a Python loop on the main thread.
- Don't micro-optimize code that isn't on a profile.

### 2.4 Simple and beautiful
- **Code:** small functions, clear names, no comment that repeats the code. C++ follows `.clang-format` (2-space, 80 col, Linux braces). Python: `ruff format` on files you touch (pinned in dev deps); a whole-tree reformat never rides along with another change (§5).
- **UI (Qt, `modules/pmg_qt/`):** one modern style, consistent spacing, native widgets over custom-painted ones, `.ui` forms over hand-built layouts when the form is non-trivial. Fewer menus, fewer dialogs, fewer toggles. Every new UI element must be reachable by keyboard.
- Prefer Qt's built-in features (QSS, QSettings, QAction shortcuts, QDockWidget) over new UI frameworks. No web views, no Electron, no QML unless the Qt widgets path is proven inadequate.

## 3. Repo map

| Path | What |
|---|---|
| `layer0/` … `layer5/` | C++ core, lowest to highest layer. `layer1/` = rendering (Scene, CGO, Ray, shaders, fonts). `layer3/` = Executive / high-level ops. `layer4/` = Python bindings, `layer5/` = main. |
| `layerGraphics/` | small graphics helpers |
| `ov/`, `contrib/` | vendored C libs (champ, pocketfft, uiuc molfile plugins) |
| `include/` | third-party headers |
| `data/shaders/` | GLSL, compiled into `ShaderText.cpp` by `create_shadertext.py` |
| `modules/pymol/` | Python API (`cmd`), one file per command family |
| `modules/pymol/Qt/` | PySide6 import point for the app and plugins |
| `modules/pmg_qt/` | Qt GUI (the only GUI we keep) |
| `modules/chempy/` | molecule data model |
| `testing/` | Python test framework; `testing/tests/api`, `/performance`, … |
| `layerCTest/` | Catch2 C++ tests (`--config-settings testing=True`) |
| `setup.py`, `_custom_build/`, `CMakeLists.txt` | build (setuptools + CMake). Build flags are in `setup.py` `parser.add_argument`. |

Note: `layer1/FontTTF.h` and `FontTTF2.h` are embedded font data, not code.

## 4. Build and test

```sh
# dev build, incremental, with C++ tests
pip install --verbose --no-build-isolation --config-settings testing=True '.[dev]'

# run the whole Python suite (headless)
pymolish -ckqy testing/testing.py --run all

# run one test file
pymolish -ckqy testing/testing.py --run testing/tests/api/<file>.py

# format
clang-format -i <changed .cpp/.h>
ruff format <the .py files you changed>
```

CI (`.github/workflows/build.yml`) builds Linux (apt) / Windows (native deps from `pixi.toml`, conda-forge) on Python 3.13–3.14 and runs the suite; macOS is not built in CI since 2026-12-10 (GitHub gave no macOS runner); a push to `master` publishes bundles on GitHub Releases. A PR that breaks CI is not done.

## 5. Change rules

- Never change behavior of a public `cmd.*` API without saying so in the PR and updating `ChangeLog`. Removal of a command is allowed (see 2.1) but must be deliberate, not a side effect.
- Keep file formats readable and writable: PDB, mmCIF, SDF/MOL, PSE, PNG export. Everything else may be cut.
- Don't reformat files you didn't otherwise change. Formatting-only PRs are separate and say so.
- Don't touch `AUTHORS`, copyright headers, or the Schrodinger notice inside `LICENSE`: that text stays byte for byte. Text may be added above it (`docs/plans/10-readme-license.md`); nothing in it may be changed or removed.
- Don't commit build output (`build/`, `generated/`, `*.pyc`).
- Commit messages: `<type>(<scope>): <summary>` with type in `remove | perf | simplify | ui | fix | deps | ci | docs`. Example: `remove(gui): drop Tk GUI and Pmw support`.
- Commit after each completed task. No AI attribution trailers in commit messages. Never force-push `master`.
- Keep the plans true (rule of 2026-11-20). At the end of every run that ships a feature (a version with a new `X`), bring `PLAN.md`, `PLAN-STATE.md`, `PLAN-DONE.md` and `PLAN-ANSWERS.md` up to date before the last message, in a `docs(plan)` commit of their own:
  - `PLAN.md`: take the shipped row out of the open-work table, or cut it down to what is left; renumber the order and fix every "order N" in the text; correct "Waiting for the user" and the user's to-do list against the facts (pull requests, what is pushed, files that are named).
  - `PLAN-STATE.md`: add the version to the shipped-state table and update the checked version and summary.
  - `PLAN-DONE.md`: one row per shipped milestone with date, version, what shipped and what differs from the plan; move a step to "Finished steps" when its last milestone ships.
  - `PLAN-ANSWERS.md` (since 2026-12-07): an answered question leaves "Waiting for the user" of `PLAN.md` for a section here, with the date, the answer and what was not chosen; in its tables, replace "to build" by the version or by "open" with its order.
  - The detailed plan in `docs/plans/`: a note at the top with the date, the version, what was measured and what was left out.
  - A number in these files (a width, a time, a count) is one that was measured in that run, or it says that it is an estimate.
- Version lives in `layer0/Version.h` (`_PyMOL_VERSION`). Scheme `4.X.Y` (rule of 2026-11-20, `docs/plans/29-versioning.md`). The `4` changes only when the user says so. `X` goes up by one, and `Y` back to 0, when a change ships that a user can see or use: a new or changed command, button, panel, menu, preset or file type, a feature taken away, or a change of public `cmd.*` behavior. One feature slice of a plan is one step of `X`, however many commits it took. `Y` goes up by one for every other change to the program: a fix, a speed-up, code cleanup, a dependency or build change. A commit that changes nothing that ships (plans, docs, CI, tests only) gets no version and no `ChangeLog` entry. By commit type: `ui`, and a `remove` of something usable, move `X`; `fix`, `perf`, `simplify`, `deps`, and a `remove` of dead code, move `Y`; `docs` and `ci` move nothing. Keep `_PyMOL_VERSION_int` in sync (`X.Y.Z` → `XYYYZZZ`); `get_version()` and PSE headers use it.

## 6. When unsure

- Pick the smaller change and say what you skipped.
- Always offer options or ask (rule of 2026-11-18). Where a request leaves a real choice open (what to build, how it looks or is named, what gets removed), propose two or three options with a recommendation, or ask a question, before building it. In a plan they go into the plan and into "Waiting for the user" of `PLAN.md`. This is for choices, not for permission: the last bullet still holds.
- If a removal might break a feature a user cares about, do the removal in a branch and list what disappears in the PR description. Scaling scope down is the user's call.
- Don't ask permission for reversible work that follows from these rules. Do ask before deleting data files, changing file-format output, or adding a dependency.
