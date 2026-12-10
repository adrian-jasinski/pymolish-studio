# 40 — pymolish in a web browser

[Roadmap](../../PLAN.md) · requested 2026-11-27

## Result 2026-12-10 — toolbar icons, wheel 4.106.0 (not deployed)

On the user's request ("add some icons to the action bar and the presets
feature to match the current version"), in `pymolish-wasm`, commit
`d8739d3`. No version here: the core is unchanged. The user pushed it the
same day; the Pages run 48536941746 failed with "release not found" and
left the live page as it was.

- **Icons:** Open, None, Undo, Redo, Zoom, Orient and Rock show only the
  desktop's line icon, 20 px, with the name as tooltip and accessible
  name; what a click selects and Presets have the icon beside their
  text; Get, Save and P, L, S, All keep words (the desktop has no icon
  for them). The drawings are the Lucide SVG files that the wheel already
  carries (`pymol_path/data/pmg_qt/icons/lucide`, 63 files): `ui.icon`
  reads them, the page holds no copy. They were SVG all along; the
  "export from Qt" of question 152 was not needed. An icon is blue under
  the pointer, and Rock's while the view rocks. Their place is kept
  while the wheel loads.
- **Presets:** the menu is `pymol.menu.presets` of the wheel, so the
  4.106.0 wheel brings the rows of 4.105.0 (wired cartoon, wired
  cylinders, contour cartoon with and without surface, the themes
  graphite and forest). The wheel is the one CI built for pull request 18
  (run 48507238513, 7.68 MB).

- **Structure at the start** (asked the same day: one that shows the
  presets for a ligand and for protein-protein interaction; commit
  `ca47458`): 1hpv in place of 1tii. HIV protease, two chains of 99
  residues with the inhibitor VX-478 (35 atoms) between them; it is in
  the wheel (`data/tut/1hpv.pdb`, 150 KB against 496 KB), so nothing is
  fetched. `npm test` then has 37 checks, and the 74 Presets rows run on
  it too. Not chosen: an entry fetched from the RCSB at the start (needs
  the network at every start), a file added to `pymolish-wasm`. The row
  "antibody and antigen" has no antibody to show on it.

- **Palette and Background** (asked the same day; commit `f7e50b8`): two
  icon-only buttons after Presets, with the desktop's icons. Palette
  lists the PyMOL order and the eleven palettes of `pymol.palettes`, each
  row with its first ten colors, and runs `palette <name>, recolor=1`.
  Background lists the thirteen rows of the desktop (five plain colors,
  two dark ones, six gradients) with their swatches. The row in use has a
  check mark. `npm test` then has 43 checks. The list of backgrounds is a
  copy of `BACKGROUNDS` in `pmg_qt/action_toolbar.py`, which imports Qt
  (marked `ponytail:` in `ui.py`, like `MENUS`). Left out: palettes of
  one's own, "Ray trace with this background", "Remember after restart".

Measured in this run (WSL2, headless Chrome 158 with software WebGL):
`npm test` passes, 36 checks in 27.6 s (two runs); every row of the
Presets menu that runs a command, 74 of them, ran and drew without an
error in the log; the gradient of the theme forest is drawn.

Left out: icons in the menus; the tooltips of Undo and Redo that name the
step, and their greying out; the menus of Zoom and Rock. `png` without a size still writes no file with the 4.106.0
wheel, and `MENUS` is still in a module that imports Qt, so `ui.py` keeps
its copy. Not checked: a GPU, other browsers, the deployed page. Deploying
waits for release v4.106.0 (the Pages workflow downloads the wheel from
it): merge pull request 18, then push `main` of `pymolish-wasm` or run
its Pages workflow again.

## Result 2026-12-04 — the page is live

<https://adrian-jasinski.github.io/pymolish-wasm/> serves the page with
the 4.103.0 wheel. Checked in this run: the Pages workflow of
`pymolish-wasm` passed (run 47337294026, its third attempt, after the
release existed); `BASE_URL=https://adrian-jasinski.github.io/pymolish-wasm/ npm test`
passes against the live page, 32 checks (headless Chrome, software WebGL);
the landing page shows "Try it in the browser"; the personal page
<https://adrian-jasinski.github.io/> has a card for it.

How the release came about, against the plan: pull request 17 was merged
by the user, but master's CI (run 47336539143) never finished, because
GitHub gave no macOS runner to `build-MacOS (py313)` in four tries of 15
minutes (a fifth was queued when this was written) ("capacity constraints" for macOS arm64 runners; every other job
passed). On the user's choice, release v4.103.0 was made by hand with the
release job's own commands from that run's artifacts: Linux bundle,
Windows ZIP and installer, three wheels, `SHA256SUMS`. **It has no macOS
bundle** until that job runs (`gh run rerun 47336539143 --failed`); the
release job then adds it and rewrites the checksums.

Not checked: the live page on a GPU or in another browser than Chrome.

## Answer 2026-12-04 — 153 A: a button on the landing page

The user asked to publish the interface on github.io as the main
pymolish-studio site, and whether a repository must be set up. Nothing
has to be set up: both repositories are public and have Pages on
(pymolish-studio serves `docs/` of master with the landing page
`docs/index.html`; pymolish-wasm deploys by its workflow).

- **A (chosen):** the page stays at
  <https://adrian-jasinski.github.io/pymolish-wasm/>; the landing page
  gets "Try it in the browser" as its first button (`docs/index.html`).
- **B:** the page under `/pymolish-studio/app/`: Pages of pymolish-studio
  would change from the `docs` folder to a workflow that assembles
  landing page, docs, page and wheel.
- **C:** the page as the front page itself; about 17 MB to download
  before anything shows (16.8 MB measured for 40b).

State on 2026-12-04, read from GitHub: pull request 16 is merged, master
is at 4.98.2, its CI failed in `test_footer_row` on Windows, so no release
has a wheel (newest v4.97.0) and the Pages workflow of pymolish-wasm
failed at the download (run 47332456360). `feature17` has the test fix
and a green run on every system (47126612156); pull request 17 brings it
to master, and the user merges it. Measured here: with the 4.103.0 wheel
of that run `npm test` passes, 32 checks, 4 runs of 4, after the test got
a pause before its click (2 of 3 runs failed without it: the click came
so soon after the drag that it could count as a double click).
`pymolish-wasm` names the 4.103.0 wheel in commit `ccd7b03` (local).
`png` without a size still writes no file with 4.103.0. Not done: the
merge, the release, the deployment, a look at the live page.

## Result 2026-12-03 — 40c, first part: toolbar, Objects panel, menus

No version: nothing that ships from this repository changed. Built in
`pymolish-wasm` (commit `5ba9a52`, local, not pushed) against the 4.98.2
wheel, on the user's request to build the interface.

The page is laid out like the desktop window:

- **Toolbar:** Open (file picker), PDB ID with Get (from the RCSB), Save
  (session, picture, mmCIF, PDB), what a click selects, P, L, S, All, None,
  Undo, Redo, Zoom, Orient, Rock, Presets. Words, no icons.
- **Objects panel:** one row per object and selection, members of a group
  indented; a click hides or shows, a double click zooms, Delete deletes
  (a group asks first); a filter by name; A, S, H, L, C.
- **Menus:** `pymol.menu` itself, from the wheel: the page's `ui.py` turns
  its rows into JSON and `app.js` draws them as nested popovers. Submenus
  that are functions are filled when opened. "rename" asks with the
  browser's own prompt (`menu.rename_hook`).
- **Keyboard:** every control is a native button, field or list; in a
  menu the arrow keys move, Right opens a submenu, Left leaves it, Esc
  closes.
- **Files out:** every file a command writes to the working directory
  (`save`, `png` with a size) goes to the browser's downloads; Save uses
  the same way.

Measured in this run (WSL2, headless Chrome with software WebGL):

| What | Measured |
| --- | --- |
| Size of the page's code | `app.js` 377 lines, `ui.py` 175, `index.html` 123, `test/page.mjs` 230. |
| `npm test` | 32 checks pass in 22.5 s: 40b's six, then rows, hide, zoom, filter, menus by mouse and by keyboard alone, rename, Delete, quick select, presets with Undo, Zoom, the four downloads, Open, Get (1crn from the RCSB), a 480 px wide window. |
| Ray-traced picture, 810 × 520, 1tii cartoon | 3.34 s on one core. |

Found on the way:

- The log showed every line of the core twice (stdout and the feedback
  queue). The page now takes stdout only and empties the queue.
- `png file` without a size writes no file in the browser build (4.98.2);
  with a size, or with `ray=1`, it does. Save > Picture passes the size of
  the view. A fault of the core, **not fixed**: it needs a new wheel.
- The table of menu functions per row type is a copy of `MENUS` in
  `pmg_qt/object_panel.py`, which imports Qt (marked `ponytail:` in
  `ui.py`). A wheel with that table in a module without Qt removes the copy.
- The wheel's toolchain is no longer on this machine
  (`~/.cache/pymolish-wasm` and `~/.cache/pyodide-build` are gone). A new
  wheel needs it installed again, or the CI job `build-Pyodide`.

Left out: the menu bar; the Sequence, Scenes, Movie, Builder, 2D, Table,
Tasks and Chat panels; state controls; folding of groups, moving rows,
right-click menus; icons; the Background and Palette buttons, the menus
of Zoom and Rock, "more kinds" of quick select. Not measured: a GPU, the
download size with the new files, other browsers than Chrome 158.
Publication (answer 142 A) had not happened on 2026-12-03; the note of
2026-12-04 above has the state after that.

### Question 152 — what comes next in 40c

**Answered A on 2026-12-07**, with both smaller choices as recommended
(words on the toolbar; a new wheel with the next core change the page
needs). The user also reported that the live page works.

- **A (recommended):** what a viewer needs first: state controls under
  the object list (step, play) and the Scenes panel, then Sequence. One
  panel per commit in `pymolish-wasm`, on the 4.103.0 wheel since
  2026-12-04.
- **B:** the menu bar of the desktop first. It is Qt code, not data: each
  menu is written again by hand.
- **C:** publish before more panels: push both repositories, release a
  wheel, turn the Pages workflow on. No longer a choice: done on
  2026-12-04 (the note at the top).

Two smaller choices, built as recommended until you say otherwise:

- Toolbar: **A (built)** words. **B:** the desktop's icons (they are
  drawn in `pmg_qt/icons.py` with Qt; they would have to be exported as
  SVG first).
- A new wheel (fixes `png` without a size, ends the copied table):
  **A (recommended)** with the next core change that the page needs,
  built by CI. **B:** now, after installing the toolchain here again
  (about 2 GB when it was installed on 2026-11-30).

## Result 2026-11-30 — 40b at 4.98.1 and 4.98.2

Built: the core as a Pyodide wheel here, and a first page in
`pymolish-wasm` (one view and a command line). Measured in this run, on
this WSL2 machine, headless Chrome 158 with software WebGL 2
(SwiftShader), the 4.98.2 wheel served from localhost and Pyodide 314.0.8
from jsDelivr:

| What | Measured |
| --- | --- |
| Wheel | 7.63 MB: `_cmd` 3.3 MB packed (7.5 MB unpacked), `pymol_path` data 3.2 MB packed (icons, demo and test files), Python 1 MB. |
| Page, cache off | 16.8 MB: wheel 7.63, `pyodide.asm.wasm` 3.44, numpy 2.93, stdlib 2.51. Ready 3.5 s after opening. |
| One frame, 1tii cartoon, 900 × 650 | 9.8 ms median of 30 turned frames (7.2 ms fastest), software WebGL. 28 ms before the core's own command line was turned off. |
| Node (Pyodide 314, no WebGL) | Start 0.6 s; 1tii loaded, `dss`, mmCIF saved; ray trace 400 × 300 in 1.07 s on one core. |
| Draws | cartoon, sticks, lines, spheres, surface, labels, the pick marks; a click picks an atom; drag rotates, wheel moves the clipping planes. |

How, under `__EMSCRIPTEN__` only unless said:

- `setup.py`: target `emscripten`, no OpenMP, VMD plugins or `/usr`;
  libpng and freetype from Emscripten's ports, built relocatable by
  `embuilder --pic` (Pyodide side modules do not link ports by
  themselves); Python headers left to pywasmcross; port libraries as
  linker flags because pywasmcross reads the link libraries with
  `llvm-readobj`. Built with `pyodide build --exports pyinit` (pinned
  pyodide-build 0.39.4).
- `os_gl.h`: no GLEW (Pyodide's main module has no `libglew.js`); the
  GLEW feature flags as WebGL 2 constants.
- `WebGLStubs.h/.cpp`: 56 GL calls WebGL 2 lacks are renamed to stand-ins
  that do nothing and say so once in the console (or pass on only
  WebGL 2's capabilities, for `glEnable`/`glDisable`). A call left for
  Pyodide would abort, and any unknown enum leaves `GL_INVALID_ENUM`,
  which the next `CheckGLErrorOK` (in `genBuffer`) takes for its own
  failure: whole representations then vanished. The same reason removed
  the `GL_STEREO`, `GL_DOUBLEBUFFER` and pixel-store queries.
- Shaders: the existing `PURE_OPENGL_ES_2`/`PYMOL_WEBGL_IOS` branches,
  turned into GLSL ES 3.00 word by word in `glShaderSource1String`. No
  volume program (volumes draw in immediate mode).
- Spheres: `GL_QUADS` as two triangles each from one index buffer.
  Labels: the shader path (needs no geometry shader). Surfaces: never on
  a thread.
- All platforms: the surface transparency sort takes
  `SceneGetModelViewMatrixPtr` instead of `glGetFloatv(GL_MODELVIEW_MATRIX)`
  (desktops always load GL's matrix from there).

Checks left behind: `testing/pyodide/smoke.mjs` (CI, Node) here, and
`npm test` in `pymolish-wasm` (headless Chrome: start-up, drawing, drag,
pick, spheres, surface).

Not done or not measured: frame rate on a GPU (headless Chrome here gets
none; order 6 has the user's check); volumes, and everything drawn in
immediate mode (the console names the skipped calls); a smaller wheel
for the browser (3.2 MB of data it does not need); `fetch` inside PyMOL
(no network in Pyodide; the page fetches `?pdb=` itself); the public
page (question 142). Differs from the slice text: no gl4es, JavaScript
without TypeScript or a build step, and the command line already in 40b
as the test tool.

## Answer 2026-11-30 — 142 A: publish through GitHub Pages

The user answered **A, yes**. Publish the existing page from `pymolish-wasm`
through GitHub Pages, using the pinned wheel from this repository's release
and running `npm test` before deployment. Publication is authorized; work
on the remaining browser panels (40c) is a separate milestone.

Deployment is being prepared. The result and public URL will be recorded
here after verification; this decision alone does not mean the page is live.

### Question 142 — alternatives considered

**142 — Publish the page?**

- **A (recommended):** GitHub Pages from `pymolish-wasm`. A workflow
  there, on a push to `main`, downloads the wheel named in `app.js` from
  the pymolish-studio release, runs `npm test` and deploys the folder.
  Needs this repository pushed (the release gets the wheel from
  `build-Pyodide`) and Pages turned on in the settings of
  `pymolish-wasm`.
- **B:** no public page until 40c has panels; run it locally.

## Answers 2026-11-30 — 140 B, 141 B

The user chose **B**, WebAssembly, "with static interface (rewritten for
HTML/js)", and the new repository [pymolish-wasm](https://github.com/adrian-jasinski/pymolish-wasm).
Read as: a static page, no server; plain HTML and JavaScript, no
TypeScript or npm build step (my reading of "HTML/js"); the core's
browser build stays here (141 as recommended for B). Next slice: 40b.

## Result 2026-11-27 — research only, no version

Nothing is built. This page compares the ways to run pymolish in a browser
with an interface like the desktop window, and asks two questions
(140, 141). Measured in this run, on `feature16` at 4.97.0:

- The Qt window is **12,072 lines of Python in 23 files** of
  `modules/pmg_qt/` (largest: `pymol_qt_gui.py` 1,596, `builder.py` 1,555,
  `object_panel.py` 958).
- The old OpenGL panel drawn by the C++ core is gone (step 17). A browser
  build of the core alone therefore shows a bare viewport: every panel,
  menu and dialog would have to be built again.
- The core still uses desktop OpenGL outside shaders: **110 `glBegin`
  calls** and **55 fixed-function calls** (`glMatrixMode`, `glLightfv`,
  `glPushMatrix`) in `layer*/`. Shaders are `#version 120`; the bezier
  shaders are `#version 400` tessellation, which WebGL 2 does not have.
  Only 4 `PURE_OPENGL_ES_2` mentions remain (in `ShaderMgr.cpp`).

Not checked: no build was tried, no streaming server was run, no latency
or download size was measured. Numbers below that are not in this list are
estimates and say so.

## What "native-like" needs

The same panels, menus, keyboard shortcuts, command line, mouse modes,
plugins and file formats as the desktop window, and rotation that does not
lag. No option gives all of that; the two real options trade them.

## Options

### A — Stream the real window (recommended first)

The unchanged Linux build runs in a container on a server; the browser
shows its window and sends mouse and keyboard back.

- **How:** [Selkies](https://github.com/selkies-project/selkies) (MPL-2.0;
  WebRTC or WebSocket, GPU or software encoding, two-way clipboard). The
  [linuxserver.io Selkies base image](https://docs.linuxserver.io/selkies/)
  wraps one desktop app; the Dockerfile is an estimated 10 to 20 lines that
  install the existing Linux bundle and start it. Alternatives: KasmVNC,
  [Xpra HTML5](https://github.com/Xpra-org/xpra-html5) (older and slower in
  its own 2019 measurements).
- **Native feel:** identical. It *is* the desktop window: every panel,
  dialog, plugin, the Chat tab and Claude Code, rdkit and openmm.
- **Costs:** a server per active user (CPU software rendering is enough for
  small structures; large surfaces need a GPU); network latency on every
  rotation; files live on the server (upload/download through the browser);
  some shortcuts (Ctrl+W, Ctrl+T) belong to the browser unless the tab is
  full-screen or an installed web app.
- **Effort:** estimate 1 to 3 days for a working container, one CI job to
  build the image from the bundle CI already makes.

### B — Run pymolish inside the browser (WebAssembly)

The C++ core and the Python `cmd` layer compile to WebAssembly and run in
[Pyodide](https://pyodide.org); drawing goes through WebGL 2.

- **Proof it can work:** [PyMOL-Wasm](https://github.com/yakomaxa/PyMOL-Wasm)
  (58 stars, last commit 2026-08-31, [demo](https://yakomaxa.github.io/PyMOL-Wasm/)).
  PyMOL 2.6 built with Emscripten and exodide, loaded by Pyodide, old
  OpenGL translated by [gl4es](https://github.com/ptitSeb/gl4es), driven
  by a plain HTML page. Its README lists crashes (`show cell`,
  `set orthoscopic`), wrong picking after a resize, a size limit for large
  structures; the modified PyMOL source is not published. It shows the
  route and why a fork of the core outside the core's repository rots.
- **New since then:** Pyodide 314 (June 2026) and PEP 783 let Emscripten
  wheels (`pyemscripten_2026_0_wasm32`, Python 3.14) be published on PyPI
  and installed at run time, so the core can ship as an ordinary wheel.
- **The blocker is the window, not the core:** PySide6 does not run in the
  browser. Qt calls it "on the backburner" ([PYSIDE-962](https://bugreports.qt.io/browse/PYSIDE-962));
  the only 2026 sign is a "preliminary discussion" with QuantStack
  ([Qt for Python notes](https://wiki.qt.io/Qt_for_Python_DevelopmentNotes)).
  So the 12,072 lines of Qt are rewritten in HTML/TypeScript. It can look
  close to the desktop, but it is a second interface to keep in step with
  the first.
- **Core work:** shaders to GLSL ES 3.00 (the shader preprocessor already
  exists), the 110 `glBegin` and 55 fixed-function calls replaced or
  shimmed with gl4es, threads off (ray tracing and surfaces single-
  threaded), files through the browser's file system. No tessellation
  shaders, no Claude Code or other subprocesses, no openmm; rdkit only if
  its Pyodide build works with ours.
- **Native feel:** rotation is instant and it works offline from a static
  page (GitHub Pages, no server cost), but every panel is a copy.
- **Effort:** estimate 2 to 4 weeks for a viewport that loads, draws and
  rotates a PDB; estimate several months for an interface near the desktop.

### Not chosen

| Option | Why not |
| --- | --- |
| Qt for WebAssembly (C++ Qt) | Our window is Python (PySide6); this needs it rewritten in C++. |
| Qt WebGL streaming plugin | Qt 5 only; not in Qt 6. |
| Qt VNC platform plugin + noVNC | No OpenGL, so no viewport. |
| Core on a server, new HTML UI that shows its pictures | Needs a server *and* a rewritten UI: the costs of A and B together. |
| Switch to a web viewer ([Mol*](https://molstar.org), [Patinae / PyMOL-RS](https://zmactep.github.io/pymol-rs/), Rust + WebGPU, claims the PyMOL command set) | Not pymolish; none of our panels, presets or sessions. Worth watching as a reference for B. |

## Same repository or a separate one

- **A — in this repository.** It is packaging of the same build, like the
  Windows installer (5d): one `packaging/web/Dockerfile`, one CI job, the
  image tagged with the version. A separate repository would copy the
  release pipeline to hold two files.
- **B — split.** The core changes (`__EMSCRIPTEN__` paths, ES shaders, a
  CI job that builds the wasm wheel) stay **here**: they touch `layer0` to
  `layer4`, and a separate fork of the core goes stale (PyMOL-Wasm is
  frozen at 2.6). The browser interface (HTML/TypeScript, npm) goes to a
  **separate repository** that pins a wheel version: npm would break the
  dependency rule of this repository (`AGENTS.md` 2.2), and the web page
  has its own release pace.

## Slices (if chosen)

- **40a** — container with Selkies and the Linux bundle; CI builds the
  image. Check: open a PDB, rotate, a dialog, copy and paste, upload and
  download a file; measure latency on LAN and from outside.
- **40b** — wasm proof of the core: `pymolish` wheel built for Pyodide,
  one page that loads a PDB, shows cartoon and rotates. Measure download
  size and frame rate. Stop here if it is not usable. **Done 2026-11-30
  (4.98.1, 4.98.2)**, see the result at the top.
- **40c** — the browser interface in a separate repository, panel by
  panel, starting with the command line and the Objects panel. **First
  part done 2026-12-03** (toolbar, Objects panel, menus), see the result
  at the top; the rest follows question 152.

## Questions

- **140 — Which route?** **A** stream the desktop window (recommended:
  identical interface, days of work, answers whether people use it in a
  browser). **B** WebAssembly in the browser (no server, instant rotation,
  months, a second interface). **A then B:** A now, 40b as a proof later.
- **141 — Where does it live?** For A: in this repository (recommended).
  For B: core build here, browser interface in a new repository
  (recommended), or everything here (npm in this repository).
