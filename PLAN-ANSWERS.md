# pymolish-studio — answered questions

[Back to the roadmap](PLAN.md) · [Finished work](PLAN-DONE.md) ·
[Shipped state](PLAN-STATE.md)

Every question the user has answered, newest first, with the state of what
the answer led to; and the choices made while building without asking, with
what it takes to change them. Open questions stay in "Waiting for the user"
of `PLAN.md`. Moved here from `PLAN-DONE.md` and `PLAN.md` on 2026-12-07;
the text of each answer is unchanged. "Open, order N" follows the roadmap of
2026-12-07. "Finished steps" and "Finished milestones of open steps" are
sections of `PLAN-DONE.md`.

## Decisions 154 and 155

Answered by the user on **2026-12-09**, on the request for a deb package
for Debian and Ubuntu users and a package to publish on a Launchpad PPA.
Asked because a PPA compiles from source without network and so uses the
Python and PySide6 of Ubuntu: Ubuntu 24.04 has Python 3.12, pymolish needs
3.13.

| No. | Decision | State |
| --- | --- | --- |
| 154 | **Both** packages: a `debian/` source package for the PPA, for Ubuntu 26.04 and newer, and a self-contained .deb made in CI from the PyInstaller bundle, on the Releases page, for the systems the PPA does not cover. The PPA package alone, or the bundle .deb alone, were not selected. | 4.106.0 (5e, [plan 5](docs/plans/05-builds-binaries.md)). The upload to a PPA is the user's: it needs their Launchpad account and key. |
| 155 | The PPA package **conflicts with `python3-pymol`** of the distribution: it installs `pymol`, `chempy` and `pmg_qt` into the system's Python, so scripts and plugins import them, and `apt` removes the distribution's pymol. A private directory under `/usr/lib/pymolish`, with both installable side by side, was not selected. | 4.106.0. |

Chosen while building, without a question: both packages are called
`pymolish`; the bundle's version ends in `~bundle`, which sorts below the
PPA's `~ppa<release>`, so `apt` prefers the PPA package; the source
package is native (`3.0 (native)`), with `debian/changelog` generated from
`layer0/Version.h`, so no file changes with each version; no tests run in
the package build; `python3-rdkit` and `python3-pdbfixer` are recommended,
not required. To change one: `debian/control`, `packaging/ppa.sh`,
`packaging/build_deb.sh`.

## Decisions 149, 151 and 152

Answered by the user on **2026-12-07**. With them no question is open.

| No. | Decision | State |
| --- | --- | --- |
| 149 | The user's own answer, none of A, B, C as written: "If the user want to search via web use web search via colab_fold service. If user want to use local search - ask him about the database localization or propose the command for downloading the database (inform about large amount of disk space needed for that). Save the path that user provides". So: the search on the ColabFold server stays as it is; a local search is added, which asks for the folder of the databases or shows the command that downloads them with the disk space they need, and remembers the folder. C (leave 41f out) was not selected. | The server search exists since 4.99.0 (41a). The local search (41f) is open, order 7, the next slice of step 41 ([plan 41](docs/plans/41-tasks.md)); it needs MMseqs2 runnable in the session. |
| 151, the result | Asked again on 2026-12-07, because "select recommended or built option" and the wish for separate objects did not agree: a new group per run with **one object per ligand**; its charge states, tautomers, stereoisomers and conformers are the states of that object. One object for everything (A, as built in 4.103.0), one object per structure (B) and a choice on the page were not selected. | 4.104.0 (42b). |
| 151, the defaults | **A**, as built: pH 7.0 ± 2.0, at most 32 structures per ligand, tautomers and stereoisomers on, one conformer. | 4.103.0, unchanged. |
| 152 | **A**: in the browser, state controls under the object list and the Scenes panel, then Sequence; one panel per commit. The two smaller choices as recommended: the toolbar keeps words, and a new wheel comes with the next core change that the page needs. B (the menu bar first) was not selected; C (publish first) had happened on 2026-12-04. Changed on 2026-12-10 on the user's request: the toolbar has the desktop's icons (its choice B), and the page moved to the 4.106.0 wheel for the presets of 4.105.0. | Open, order 6 ([plan 40](docs/plans/40-web-browser.md)). |

Reported by the user the same day, after trying 4.103.0: the live browser
page works, Prepare Ligands... works, Prepare Structure... works.

## Decision 153

Answered by the user on **2026-12-04** with **A**, on the request to
publish the browser interface as the main pymolish-studio site.

| No. | Decision | State |
| --- | --- | --- |
| 153 | The browser page stays at its own address, <https://adrian-jasinski.github.io/pymolish-wasm/>, deployed from `pymolish-wasm`; the landing page of pymolish-studio gets "Try it in the browser" as its first button. Serving the page from the pymolish-studio site, or as its front page, was not selected. The user merges pull request 17. | Done 2026-12-04: the button is on the landing page and the page is live with the 4.103.0 wheel ([plan 40](docs/plans/40-web-browser.md)). |

## Decision 150

Answered by the user on **2026-12-02** with **B**, for step 42 (ligand
preparation): the charge states for a pH come from our own short table of
common groups with typical pKa values, on RDKit, with no new dependency.
Built in 4.103.0 (`RULES` in `modules/pymol/tasks/ligprep.py`, 27 rows).
Not chosen: A, Dimorphite-DL 2.1.0 as an optional dependency (the
recommendation); C, Gypsum-DL; D, no pH states.

## Decision 151, the name

Answered by the user on **2026-12-03** with **A**: Tasks > Prepare
Ligands..., page Ligands, as built in 4.103.0 (not "Ligand Preparation").
The two other parts of question 151, the form of the result in the session
and the defaults, are open and built as recommended. (Both were answered
on 2026-12-07: see "Decisions 149, 151 and 152" above.)

## Decision 148

Answered by the user on **2026-12-02** with **A**: OpenFold3 0.5.1
(4.100.0) covers the request for "OpenFold"; plan 41e is done. The
AlphaFold 2 OpenFold is not built.

## Decisions 142–147

Answered by the user on **2026-11-30**, all with **A**. Recorded at 4.98.2;
the first Tasks slice, 41a, shipped in 4.99.0 without a new dependency.

| No. | Decision | State |
| --- | --- | --- |
| 142 | Publish the existing browser page through GitHub Pages from `pymolish-wasm`, using the released wheel and testing before deployment. | Authorized; deployed 2026-12-04 at <https://adrian-jasinski.github.io/pymolish-wasm/> with the 4.103.0 wheel; its test passes against the live page ([plan 40](docs/plans/40-web-browser.md)). |
| 143 | Tasks lives in separate directories in this repository; model environments stay outside the app. | 4.99.0: `modules/pymol/tasks/`, `modules/pmg_qt/tasks/`, Boltz-2 in its own environment ([plan 41](docs/plans/41-tasks.md)). 4.100.0: the environments are made by pymolish's installer, still separate from the app's, on its Python 3.13 (user request 2026-12-01). |
| 144 | Panel **Structure Preparation**, menu **Prepare Structure...**. | 4.102.0 (41c): the menu row, and the page named Preparation in the Tasks window. |
| 145 | Boltz-2, LocalFold, preparation core, then the remaining engines and advanced work. | 41a in 4.99.0; on the user's request of 2026-12-01 the folding slices 41b, 41d, 41e came before 41c, all in 4.100.0; 41c in 4.102.0; 41g open, order 7; 41f waits for question 149. |
| 146 | LocalFold in the external browser with explicit input/result transfer first. | 4.100.0 (41b). |
| 147 | Preparation with current extras first; choose and validate optional PROPKA/PDB2PQR and advanced chemistry tools per later slice. | 41c in 4.102.0 with pdbfixer and openmm only; 41g open, order 7. No new dependency approved now. |

## Source-install choices (step 39)

Answered by the user on **2026-11-27**, both recommended options:

| Choice | State |
| --- | --- |
| System packages on Linux; existing Pixi on Windows/macOS and when Linux lacks suitable Python. | Implemented in 4.96.1. |
| Core by default, with a prompt for chemistry, structure repair and Chat extras. | Implemented in 4.96.1; explicit extras flags also supported. |

The plan was committed before implementation (`27a8ab62`), followed by
the installer (`2574f54c`). Native clean-machine trials remain open,
order 5; these are separate from the Windows bundle installer of 5d
(4.97.0).

## Decisions 140 and 141

Answered by the user on **2026-11-30**, both with **B**; recorded at
4.98.0, and 40b was built the same day (4.98.1, 4.98.2).

| No. | Decision | State |
| --- | --- | --- |
| 140 | WebAssembly in the browser: the core runs in Pyodide, a static page (no server), the interface rewritten in HTML and JavaScript. Streaming the desktop window (A) and "A then B" were not selected. | 40b in 4.98.1 and 4.98.2; 40c first part built 2026-12-03 in `pymolish-wasm`, the rest open, order 6 ([plan 40](docs/plans/40-web-browser.md)). |
| 141 | Split: the core's browser build (`__EMSCRIPTEN__` paths, ES shaders, the wasm wheel in CI) stays in this repository; the page lives in the user's new repository [pymolish-wasm](https://github.com/adrian-jasinski/pymolish-wasm). Everything in one repository was not selected. | Built that way in 40b (4.98.1, 4.98.2). |

## Decision 139

Answered by the user on **2026-11-26** by asking to implement "15q, 15r —
Glow in saved pictures" as planned: **A**, both slices.

| No. | Decision | State |
| --- | --- | --- |
| 139 | Both: the post-process for pictures of any size (15q), then the halo in ray-traced pictures (15r). B (15q only) and C (15r only) were not selected. | 4.92.0 and 4.93.0. |

## Decision 137

Answered by the user on **2026-11-26**: "A, recommended ... Skip Signing
for now - we add that later". A planning update at 4.90.0; nothing built,
nothing measured.

| No. | Decision | State |
| --- | --- | --- |
| 137 | Per-user Inno Setup `.exe` plus the portable ZIP. Inno Setup is agreed as a pinned CI build tool. Signing is skipped for now; MSIX through the Store (B) was not selected. | 4.97.0; clean-desktop trial open, order 4 ([5d](docs/plans/05-builds-binaries.md#5d--windows-installer-and-code-signing)). |
| 138 | Signing provider. | Deferred until the user asks for signing; not an open question. |

## Decisions 128 and 129

Answered by the user on **2026-11-26**, both with **A, recommended**.
This is a planning update at 4.90.0; no feature shipped and no new
measurement was made. [Review history and background](docs/plans/roadmap-background.md)
and [detailed user checks](docs/plans/roadmap-checks.md) now live outside
the main roadmap.

| No. | Decision | State |
| --- | --- | --- |
| 128 | Keep the existing glow setting and add "glow" / "no glow" to the light menu, as for fog, for the viewport only. Leaving it setting-only, extending it to ray/sized images, and removing it were not selected. | The setting shipped in 4.88.0; the [menu follow-up](docs/plans/15-presets.md#question-128-a-glow-menu-follow-up) in 4.91.0. |
| 129 | "Solid" stays the default after the surface worker; "Solid (grid)" stays optional. Neither a size-dependent default nor grid everywhere was selected. | Decision complete; existing behavior retained, no code change or version. [Plan 1](docs/plans/01-performance-gpu.md). |

## Earlier decisions and implementation record

**Built 2026-11-26, 4.83.0 to 4.89.0:** orders 3 to 9 of the planning
update below, in that order: 15m, 34d with 15n, 15o, 32c, 15b, 15p and the
surface worker of 1b. Steps 32 and 34 are finished again; step 15 has every
original slice built; answer 128 A added the glow menu follow-up in 4.91.0.
Step 1 keeps its two measured items. The current open orders are:
27c 1, the trial of 31 2, glow in saved pictures (15q, 15r) 3, general
undo 4, the rest of the documentation (step 38) 5, Windows installer,
unsigned for now (5d) 6; the glow menu shipped in 4.91.0. Since
2026-11-27 (4.94.1) the open orders are 27c 1, the trial of 31 2, step 38
3 and 5d 4.
The rows are under "Finished
milestones of open steps"; the decisions and choices follow here.

Decided by the user on 2026-11-26, in the request that started the run
("for questions 123, 124 and 125 use recommended options"):

| No. | Decision | State |
| --- | --- | --- |
| 123 | A: four new entries, space filling, illustrated atoms, licorice and bond shell; the row "illustration" is called "contour cartoon". B was the first two only. | 4.83.0. `space_filling`, `illustrated_atoms`, `licorice`, `bond_shell` in `preset.py`; `preset.illustration` keeps its name. |
| 124 | A: transparency for whole objects, one value for the balls and bonds of ball and stick. B was atoms and residues with half bonds. | 4.84.0. `ball_and_stick_transparency` (setting 801, object and state level); `preset.transparency`; `menu.transparency`. |
| 125 | A: the groups cartoon, atoms and bonds, surface, binding, then transparency; light, theme and floor under a caption. B was two groups only. | 4.85.0. `menu.presets`. |
| 126 | A: the documentation is Markdown in this repository, with a docs home and task and command indexes. B was a separate website with full-text search. Answered in the run that built step 38. | Built 2026-11-26 at 4.90.0, no version. `docs/README.md` and the pages it links. |
| 127 | A: short videos opened from static posters. B was inline GIF loops. Answered in the same run. | Built 2026-11-26. Four MP4 files in `docs/media/`, posters `docs/img/demo-*.jpg`. 2026-12-09: they did not show on GitHub (the user) and were taken out; six clips were made for YouTube, the links are open, order 3. |

Reported by the user in the same message, not checked here: the drag with
the right button of 4.70.0 works; the Chat tab works with Claude Code and
with ChatGPT, signed in and with "Run without asking"; the old pymolish
plugin is removed from `~/.pymol/startup`. The system on which the drag was
tried, and what was asked in the Chat tab, were not said.

Chosen while building 4.83.0 to 4.89.0, without asking. Say so if another
one is wanted:

| No. | Choice | Built | To change it |
| --- | --- | --- | --- |
| 130 | "Illustrated atoms" is spheres in the light "flat": of the three lights with an outline that were tried on 1oky, comic has outlines that are too heavy and figure is too dark. "Bond shell" has its surface at transparency 0.5: at 0.25 the lines inside do not show, at 0.75 the surface hardly does. The labels are in small letters, like every other row of the menu. | 4.83.0. | `illustrated_atoms` and `bond_shell` in `preset.py`; the labels in `menu.presets`. |
| 131 | A row of the Transparency menu clears the value that a preset had set on the atoms of the object (glass, the surface looks) and sets it on the object, so that it shows everywhere. A preset takes the rows back by unsetting the four settings on its objects: new for `sphere_transparency`, `transparency` and `ball_and_stick_transparency`, where a user's own value on an object now ends with the next preset, as it did for the cartoon. `ball_and_stick_transparency` has no atom level. | 4.84.0. | `transparency` and `_prepare` in `preset.py`; the level `ostate` in `SettingInfo.h`. |
| 132 | Inside their group "wire", "spring" and "cylinders" lost the word "cartoon"; "theme" became "theme (colors and background)"; "surface look" is the first four rows of "surface", above glass, balls in glass and bond shell. | 4.85.0. | `menu.presets`. |
| 133 | The footer buttons are 32 px high with icons of 20 px, the sizes the plan named as a trial. Two rows are two plain rows, not a grid: a column of a grid would have made "Chat" as wide as the mouse mode above it. The name of the mouse mode is no longer shortened in a narrow panel. | 4.86.0. | `Footer` in `object_panel.py` (`ICON`, `HEIGHT`). |
| 134 | The outline follows `ray_trace_mode` and is on by default (`viewport_outline`): no look had to change, scenes and sessions carry it, and the viewport shows what the ray tracer will draw. A session or script that set `ray_trace_mode` for ray tracing now has the outline in the viewport too. The line falls on the far side of a step in depth, is as wide as the viewport is high divided by 500 (1 to 3 pixels), and has the ray tracer's color. Labels are not written into the depth while it is drawn. | 4.87.0. | `outlineMode` in `ShaderMgr.cpp`; the numbers in `fxaa.fs` (`line`, `level`). |
| 135 | The halo of "glow" is laid on background pixels only, mixed toward the color of what is drawn (so it shows on white too), from a blur at a quarter of the size that reaches about a twelfth of the viewport's height. One setting, the strength. | 4.88.0. | `glow.fs`, the last block of `fxaa.fs`, `Enable_GlowShader`. |
| 136 | A surface goes to the background from 5000 atoms; the status is two lines in the log, not a progress bar; a build that is no longer wanted runs to its end; the coloring of the vertices and the first upload stay on the GUI thread (the 1.2 s that are left on 1aon). On by default. | 4.89.0. | `cSurfaceBuildMinAtoms` in `RepSurface.h`; `async_surface`. |

One number is wrong in the git log: the commit message of 4.88.0
(`ba51b668`) calls the question about the glow "126". The documentation
plan had taken 126 and 127 an hour before; the question is 128.

**Planning update 2026-11-26 at 4.82.0:** no milestone shipped. Steps 32
and 34 reopen for 32c (larger labeled footer buttons) and 34d (independent
ball-and-stick transparency); their earlier completed scopes remain
recorded below. Step 15 adds 15m–15p for the reference-image recipes,
transparency menu, grouping and glow experiment. Current open orders:
15m 3, 34d/15n 4, 15o 5, 32c 6, 15b 7, 15p 8, surface worker 9,
general undo 10. Dated descriptions of past runs retain historical orders.

Decided by the user during this planning update, and built later that day:

| No. | Decision | State |
| --- | --- | --- |
| 121 | Larger icons with Viewing, SEQ, Chat, Wizard and Cmd labels beside them; two rows when narrow. Larger icons without the extra labels, and a wider single-row panel, were not selected. | [32c](docs/plans/32-footer-icons-movie-button.md), built in 4.86.0. |
| 122 | Existing rendering recipes first, then a measured experiment for true neon/glow. A settings-only endpoint was not selected. | [15m and 15p](docs/plans/15-presets.md), built in 4.83.0 and 4.88.0; answer 128 A added the viewport-only menu entry in 4.91.0. |

**Planning update 2026-11-23 at 4.43.0:** no milestone shipped. Step 11 is
reopened for CPK (11c); its existing palette releases remain recorded below.
New steps 33–36 and follow-ups 22f/24d/27d are open in `PLAN.md`. The unbuilt
step 31 was rewritten for in-app chat and live discovery of fork commands.
Earlier choices superseded by the new request are identified there; the
historical release record is preserved.

**Built 2026-11-23, 4.43.1 to 4.51.0:** the ten milestones 27d, 24d, 35a,
28b with 22d and 22e, 22f, 35b, 34a with 34b, 34c, 11c and 36a; their rows
are the first ten of "Finished milestones of open steps". Steps 22, 28, 34,
35 and 36 moved to "Finished steps", and step 11 is closed again.

**Built 2026-11-24, 4.60.1 to 4.65.0:** the repair of Rock > Random, 31b,
15e, the rest of step 19 and the three items of 21f; their rows are the
first seven of "Finished milestones of open steps". Step 19 moved to
"Finished steps". Open orders below were renumbered: 27c 1, the trial of 31
2, the grid surface 3, 25b 4, 15b 5, the surface worker 6, 21g 7.

**Built 2026-11-24, 4.66.0:** 31d, the sign-in of the Chat tab in the
browser; its row is the second of "Finished milestones of open steps". The
open orders keep their numbers; the trial of 31 (order 2) now also covers a
real sign-in.

**Built 2026-11-24, 4.67.0:** the Sequence tab and the AI assistant button
in the row under the object list, from a request of that day and not from
a plan; its row is the first of "Finished milestones of open steps", under
step 33. Steps 32 and 33 stay finished; the open orders keep their numbers.

**Built 2026-11-24, 4.68.0:** the provider "Claude Code" of the Chat tab,
a Claude account through the installed Claude Code; its row is the first of
"Finished milestones of open steps", under step 31. The open orders keep
their numbers; the trial of 31 (order 2) now also covers this provider.

**Built 2026-11-25 and 2026-11-26, 4.81.0 and 4.82.0:** 25b, the grid
surface as a menu row with its cavity settings and the four surface
looks; their two rows are the first of "Finished milestones of open
steps". Step 25 moved to "Finished steps". The open orders moved up by
one: 15b 3, the surface worker 4, 21g 5.

**Built 2026-11-25, 4.76.0:** the grid surface experiment of 1b; its row
is the first of "Finished milestones of open steps". Question 105 was
answered the same day: keep it as an option (A, recorded below).
The open orders moved up by one: 25b 3,
15b 4, the surface worker 5, 21g 6.

**Built 2026-11-25, 4.68.1 to 4.75.0:** all of step 37 (37a to 37g) and
23b; their eight rows are the first of "Finished milestones of open
steps". Steps 23 and 37 moved to "Finished steps". The open orders were
renumbered: 27c 1, the trial of 31 2, the grid surface 3, 25b 4, 15b 5,
the surface worker 6, 21g 7.

Chosen while building 4.68.1 to 4.75.0, without asking, each the smaller
option. Say so if another one is wanted:

| No. | Choice | Built | To change it |
| --- | --- | --- | --- |
| 98 | A startup plugin named "pymolish" is not loaded at all. The other way, loading it and refusing only the command names that are built in, keeps its other commands, and needs a list of the built-in names in the plugin loader. | 4.68.1. | `PluginInfo.load` in `modules/pymol/plugins/__init__.py`. |
| 99 | Delete acts on the current row of the list (the framed one: clicked last, or reached with the arrow keys), not on the rows marked with Ctrl+click for copying. After a delete no row is current, so a second press does nothing. | 4.69.0. | `ObjectPanel.delete` in `object_panel.py`. |
| 100 | Moving rows: on a group the middle half of the row means "into" (all of the row below its top quarter while the group is open, since its members follow); under the last row means the end of the top level; the moved row becomes the current one. With the keys: Alt and the arrows. | 4.70.0. | `_drop` and `move_current` in `object_panel.py`. |
| 101 | The colors added to the ten palettes are computed: an OKLCH grid inside each palette's own range of lightness and chroma, a contrast of 3 to its background, the farthest from all colors already there first, then ordered so that neighbors differ. The other way was to take more colors from each source; most sources have no more. | 4.71.0. | The lines after "added" in `PALETTES` of `modules/pymol/palettes.py`. |
| 102 | The five buttons under the object list stand at the left and the spare width is at the right. The other way: the three icon buttons at the right edge. | 4.73.0. | `footer.addStretch` in `pymol_qt_gui.py`. |
| 103 | The three lists of the Sequence tab have a word before each (Mode, Labels, Gaps) and no key of their own: Tab reaches them. | 4.74.0. | `Options` in `sequence_tab.py`. |
| 104 | A−, A+ and Reset change the text by one point per click, between 6 and 40 points, and keep the difference to the start size of each tab, so every widget keeps its font and its distance to the others. | 4.75.0. | `TabFontButtons` in `pymol_qt_gui.py`; the keys `fonts/<tab>` in the settings. |

Decided by the user on 2026-11-25, in the run of 4.81.0 and 4.82.0 (25b,
the surface looks):

| Question | Decision | State |
| --- | --- | --- |
| 115 | Option A, recommended: a row of "surface look" shows the surface of the protein itself, with the ligands as balls and sticks, in a submenu of its own in the Presets menu. B was the plan as written: four more rows in the light menu that change the material of whatever is shown. | 4.82.0. `surface` and `SURFACES` in `modules/pymol/preset.py`; the submenu in `menu.presets`. |

Chosen while building 4.81.0 and 4.82.0, without asking. Say so if
another one is wanted:

| No. | Choice | Built | To change it |
| --- | --- | --- | --- |
| 116 | Candy glass and frosted use the grid surface with a probe of 3 A, as clay does; answer 105 named clay only. At that probe the surface of dots has triangles one can see under a highlight (1aon: 195,556 triangles, measured in 4.76.0, against 668,588 now). Glossy stays on today's surface. | 4.82.0. | `_round` in `SURFACES`, `preset.py`. |
| 117 | A surface look sets its light for the whole scene, through `look`, and the round shape on the objects of the preset; transparency on the atoms, as "glass" does. The next preset takes all of it back, a row of the light menu only the light. The rows hide the cartoon and set no colors. | 4.82.0. | `preset.surface`; the three parts of an entry of `SURFACES`. |
| 118 | `cavity_cull` on the grid goes by volume: a closed cavity under 2.5 A3 per count is not drawn, 25 A3 at the default of 10. One water makes a cavity of 12 to 16 A3. Of the values tried this came closest to the dots: 2rh1 keeps 5 closed cavities (the dots 7), 4hhb 9 (the dots 8). It is on by default, as for the dots, so a grid surface shows fewer small cavities than in 4.76.0 to 4.80.0. | 4.81.0. | `CULL_VOLUME` in `SurfaceJobRunGrid`, `layer2/RepSurface.cpp`. |
| 119 | The cavity modes on the grid decide on a second, coarse grid (cells of 2 A at the default radius of 7 A) where the large probe fits, and keep the rims of a pocket as the dots do. They draw 71 % (2rh1) and 74 % (4hhb) of the area the dots draw, in the same places. | 4.81.0. | `GridPockets` in `layer2/RepSurface.cpp`; the cell is `radius / 3.5`. |
| 120 | "Solvent Accessible" works on the grid too, though answer 105 named carving and cavities only: the row sits next to "Solid (grid)" in the same menu. Trimming is not followed: a grid makes no folds. Carving worked already and only got a test. | 4.81.0. | The branch `I->surfaceSolvent` in `SurfaceJobRunGrid`. |

Decided by the user on 2026-11-25, in the run of 4.80.0, on the request
"add OAuth option to other chats like OpenAI like current claude code
option". The Chat tab had the sign-in to ChatGPT since 4.66.0, as an
entry of its own.

| Question | Decision | State |
| --- | --- | --- |
| 112 | Option C: no new provider; the entry "OpenAI" gets the button "Continue with ChatGPT" next to its key field and the entry "ChatGPT" goes away. Recommended was A, a provider "Codex" that runs the conversation through the installed Codex and its own sign-in, as "Claude Code" does; B was A and the same for the Gemini CLI. | 4.80.0. `_plan` and `_route` in `modules/pmg_qt/chat_panel.py`. A and B are not built; they are listed under the small things in [PLAN.md](PLAN.md). |

Chosen while building 4.80.0, without asking, each the smaller option.
Say so if another one is wanted. Choice 76 (the sign-in row "for ChatGPT
and OpenRouter only") now reads: for OpenAI and OpenRouter.

| No. | Choice | Built | To change it |
| --- | --- | --- | --- |
| 113 | While signed in to ChatGPT the plan is used and the key field is hidden, also when `OPENAI_API_KEY` is set; "Sign out" brings the key back. The other way: a switch between plan and key. | 4.80.0. | `_route` and the line `self.key.setVisible` in `chat_panel.py`. |
| 114 | "ChatGPT" stays the name of the route in `assistant.ROUTES`, of the keychain entry and of the setting `chat/model/ChatGPT`, so a sign-in kept before 4.80.0 and its model carry over, and the models of the plan and of the key are remembered apart. A saved choice of "ChatGPT" opens "OpenAI". | 4.80.0. | The list of the box `provider` in `chat_panel.py` leaves that one name out. |

Decided by the user on 2026-11-25, in the run of 4.79.0 (the switch
"Run without asking"). They change decision 43 (a question before file,
network and destructive actions, and before Python) and replace the
switch of 108: the question is the default at every start, and the user
can turn it off for the run.

| Question | Decision | State |
| --- | --- | --- |
| 109 | Option B: the switch covers the reviewed commands and Python (with "Trusted Python" ticked). Recommended was A, commands only, since text the model reads can then run code unseen. | 4.79.0. `Executor.unasked` in `modules/pymol/agent.py`; to go back to A, take `not self.unasked and` out of the `python` branch of `Executor.call`. |
| 110 | Option A, recommended: "Run without asking" replaces "Download without asking". B kept both boxes. | 4.79.0. `Executor.downloads` and `DOWNLOADS` are deleted. |
| 111 | Option A, recommended: off at every start. B kept the tick in the settings. | 4.79.0. The check box `unasked` in `chat_panel.py` is not read from `QSettings`. |

Decided by the user on 2026-11-25, in the run of 4.77.0 (the UniProt
commands in the Chat tab). Decision 43 (a question before file, network
and destructive actions) holds for everything else.

| Question | Decision | State |
| --- | --- | --- |
| 107 | Option A, recommended: a UniProt download of up to ten entries is waited for by the chat; more, or all, load in the background and the model is told so. B was at most ten per action, C no limit with a blocked window. | 4.77.0. `_policy` in `modules/pymol/agent.py` sets `async_`. |
| 108 | Option B: the list of entries asks nothing, a download asks once per call, and a switch "Download without asking" in the Chat tab, off at every start, turns that question off for `fetch` and the three UniProt and fold downloads. Recommended was A, the same without the switch; C asked for the list too. | 4.77.0. `Executor.downloads`, `DOWNLOADS` in `agent.py`; the check box in `chat_panel.py`. |

Decided by the user on 2026-11-25, after the run of step 8 (4.76.1 to
4.76.14).

| Question | Decision | State |
| --- | --- | --- |
| 106 | Option C, "finish here": step 8 ends with what is built. The VLA macros, raw `new` / `delete`, the `ok_assert` chains and `ov/` stay as they are. Recommended was A (go on with what ends in a deletion). | Step 8 closed at 4.76.14; nothing to build. To reopen: the counts and the reasons per file are in [docs/plans/08-cpp-modernization.md](docs/plans/08-cpp-modernization.md). |

Decided by the user on 2026-11-25, after the grid surface experiment
(4.76.0). This records the choice; no new feature shipped.

| Question | Decision | State |
| --- | --- | --- |
| 105 — Does the grid surface stay, and for what? | Option A, recommended: keep it beside today's surface, which remains the default; add "Solid (grid)" in Setting > Surface and support carving and cavities. Use the grid with a probe of about 3 A for the rounded clay surface. Reconsider the default after the surface worker. | Grid surface available as `surface_type 7` since 4.76.0. Menu row, cavities and the solvent surface in 4.81.0 (carving worked already); clay and two more looks on it in 4.82.0. The worker is built (4.89.0); answer 129 A keeps Solid as the default. B (default above a size) and C (remove it) were not selected. |

Decided by the user on 2026-11-25, choices 91–97 from the GUI request of
2026-11-24, and built the same day.

| Question | Decision | State |
| --- | --- | --- |
| 91 | Delete key only (option B): bind keyboard Del to the selected object/group in the focused Objects list, keep the existing menu action, and add no new button. Objects are deleted without confirmation. | 37b. 4.69.0. |
| 92 | Confirm deletion of the group and all its members, including nested groups; show the scope before applying. | 37b. 4.69.0. |
| 93 | Recommended option A: hold the right mouse button on a row, drag and release to drop; a click without dragging still opens the context menu. Ordinary left-click visibility stays. | 23b. 4.70.0. |
| 94 | Recommended option A: extend all named built-ins to 30 colors by appending colors, preserving existing entries/order. Leave legacy “PyMOL default” and saved user palettes as they are; preview only the first 10 colors. | 37c. 4.71.0; 37d (dragging in the dialog) 4.72.0. |
| 95 | Mouse icon plus compact mode name, such as “Viewing” or “Editing”; full name in the tooltip. Also reduce the button's spare width and excess horizontal padding, sizing it to its content. Supersedes the expanding/shortened-label behavior of choice 84. | 37e. 4.73.0. |
| 96 | Recommended option A: A− / A+ and Reset at the right of the tab strip adjust the active tab's content; remember each tab's size separately. Tab-title fonts follow the application theme. | 37g. 4.75.0. |
| 97 | Option B: a row of Mode/Labels/Gaps dropdowns and an alignment button inside the Sequence tab. | 37f. 4.74.0. |

Chosen while building 4.68.0. Two options were offered first (this
provider, or nothing new), and brand marks or the plain icon; the answer
was "the solution for login can be icon or button; add OAuth
verification". Say so if another one is wanted:

| No. | Choice | Built | To change it |
| --- | --- | --- | --- |
| 86 | A Claude account is used through the Claude Code installed on the computer, as a provider of its own. A sign-in of pymolish to Claude.ai is not allowed by Anthropic (read again on 2026-11-24), and its Claude Platform OAuth (beta) links the API billing of an organization to a server product, which needs an identity provider. | 4.68.0. | `"Claude Code"` in `assistant.ROUTES`; `_claude_code` in `assistant.py`. |
| 87 | "Continue with Claude Code" starts Claude Code's own `auth login`; the row shows what its `auth status` reports. No Sign out: it would sign Claude Code out in every terminal. No "Stay signed in": nothing of the account is kept by pymolish. | 4.68.0. | `claude_login`, `claude_status` in `signin.py`; `_show_access` in `chat_panel.py`. |
| 88 | In the Chat tab Claude Code has the tool of pymolish only: its shell, file and web tools, its other MCP servers and the user's settings files are off, so the reviews, confirmations, Stop and Undo of the tab hold. Who wants Claude Code with all its tools uses the agent connector (31b) from a terminal. | 4.68.0. | The arguments `--restricted`, `--tools ""`, `--strict-mcp-config` in `_claude_code`. |
| 89 | A later turn resumes Claude Code's session, so Claude Code keeps a transcript in its own folder. The other way, no transcript, needs one Claude Code that stays running for the whole conversation. | 4.68.0. | `--resume` in `_claude_code`; `--no-session-persistence` with `--input-format stream-json`. |
| 90 | The button keeps the plain sign-in icon of the other two sign-ins. The marks of Claude, OpenAI and OpenRouter were not added: their rules for use were not read. | 4.68.0. | `"sign in"` in `icons.py`. |

Chosen while building 4.67.0, without asking, each as the request read. Say
so if another one is wanted:

| No. | Choice | Built | To change it |
| --- | --- | --- | --- |
| 81 | The Sequence tab always lists the sequence; `seq_view` only puts it into the viewport as well, so both places can be on. The other way was one switch and a preference for the place. An object with `seq_view` off for itself is in neither place. | 4.67.0. | `SeqInViewport` in `layer1/Seq.cpp` and `listed` in `SeekerUpdate`. |
| 82 | A click on SEQ opens the tab (the preferred place); "Show in viewport" and "Sequence alignment" are in the menu of its arrow, and Display > Sequence became "Sequence in Viewport". SEQ no longer shows a state. | 4.67.0. | The `seq` button in `pymol_qt_gui.py`. |
| 83 | The tab is drawn on the background color of the viewport with its label color, not in the colors of the theme: the colors of the residues are chosen for that background. | 4.67.0. | `CmdSeqRows` in `layer4/Cmd.cpp` sends the colors, `paintEvent` in `sequence_tab.py` uses them. |
| 84 | The mouse mode button gives up width down to that of SEQ, and Qt shortens its name in the middle ("3-…ng"); the names were not abbreviated. | 4.67.0. | Superseded by choice 95 on 2026-11-25: 37e, built in 4.73.0. `mouse.setMinimumWidth` in `pymol_qt_gui.py`. |
| 85 | The robot keeps Lucide's `bot`, drawn like the other four icons of the row (16 px, lines of 1.5, blue while the agent connector is on); no new drawing. | 4.67.0. | `"ai assistant"` in `icons.py`. |

Decided by the user on 2026-11-24, asked before 4.66.0 was built:

| Question | Decision | State |
| --- | --- | --- |
| 74 | Which sign-in in the browser the Chat tab gets, of the three that the providers allow: OpenRouter (recommended) and the ChatGPT plan. Not chosen: a sign-in to an API account at Anthropic through its `ant` tool. | 4.66.0, both. A real sign-in is open, order 2. |
| 75 | How long a sign-in lasts: both, this run only or kept in the keychain of the operating system. The new optional package `keyring` was named in the question. Replaces answer 48 for sign-ins; a typed API key is still kept for the run only. | 4.66.0: the box "Stay signed in", off at first. |

Chosen while building 4.66.0, each the smaller option. Say so if another
one is wanted:

| No. | Choice | Built | To change it |
| --- | --- | --- | --- |
| 76 | The sign-in has a row of its own under the provider row, shown for ChatGPT and OpenRouter only: with it in the first row the window would have to grow. The button reads "Continue with ChatGPT", as OpenAI's guideline asks, and so for OpenRouter. Its icon is Lucide's `log-in`; OpenAI's logo is not used. | 4.66.0. | `_show_access` in `chat_panel.py`. |
| 77 | The keychain holds one entry per provider: the OpenRouter key, or the ChatGPT refresh token (Windows keeps 1280 characters per entry). The registration of pymolish at ChatGPT, the e-mail and a random name of this installation are in the ordinary settings: they are not secrets. | 4.66.0. | The comment marked `ponytail:` above `kept` in `signin.py`. |
| 78 | Without "Stay signed in" an OpenRouter key is asked to expire after one day (the user can change that on OpenRouter's page): a key that nobody keeps should not live on. | 4.66.0. | `expiring` in `signin.openrouter`. |
| 79 | The provider and the model of each provider are remembered between runs, for the two providers with an API key too. The keychain and the network are not touched before the Chat tab is shown. | 4.66.0. | `chat/provider` and `chat/model/...` in `chat_panel.py`. |
| 80 | The signature of ChatGPT's ID token is not checked: the token comes straight from OpenAI's server over TLS and only its e-mail is shown. | 4.66.0. | The comment marked `ponytail:` in `signin.chatgpt`. |

Decided by the user on 2026-11-24: "select the recommended option for those
unanswered questions". That settles every question that was built with its
recommendation and still waited for a word:

| Question | Decision (the recommended option) | State |
| --- | --- | --- |
| 33 to 35 | The palette from the brand colors is named `halo`, has the twelve colors with the five of the brand book as published, and does not name the brand. | 4.41.0. |
| 36 | The icon of the Table button is `sheet`. | Step 30, 4.36.0 to 4.40.0. |
| 37 | The contact area of "protein-protein interaction" is orange. | Step 30, 4.36.0 to 4.40.0. |
| 38 | "remove crystallization additives" is one row, sugars and NAD(P) included. | Step 30, 4.36.0 to 4.40.0. |
| 39 | No preset leaves the preset menu. | Step 30, 4.36.0 to 4.40.0. |
| 40 | Undo of a preset takes back everything done after it, until 21g builds one stack. | 4.40.0; replaced by the stack of 21g in 4.94.0. |
| 41 | Shared tools, then the chat, then the connector. | 4.58.0 and 4.61.0. |
| 43 | Reviewed operations; a concrete confirmation for destructive, file and network actions; a separate trusted Python mode. | 4.58.0; the connector uses the same executor (4.61.0). |
| 44 | A Chat tab in the command area. | 4.58.0. |
| 45 | The toolbar button is `bot`, "AI assistant"; measured first: 1297 px of content in a 1305 px window at 150 %, nothing in the overflow menu. | 4.61.0. |
| 46 | The assistant is present but off until used; nothing listens and no request leaves before the user turns it on. | 4.58.0, 4.61.0. |
| 47 | Setup helpers for the installed Codex and Claude Code, after a check against each. | 4.61.0: a setup line to copy for each. Checked with Claude Code 2.1.322 (it listed the tool and called it in the real window); Codex 0.163.0 listed the server but had no credits for a call. The Codex call is open, order 2. |
| 48 | Keys from the session or the environment only; nothing is stored. | 4.58.0. The connector's token follows the same rule (4.61.0). For a sign-in in the browser the user chose otherwise on 2026-11-24 (answer 75, 4.66.0). |
| 57 | A click on an empty star rates up to it, on a filled one down to the one before. | 4.46.0. |
| 58 | Ctrl+L stays zoom only; `ligand_next` has Ctrl+Shift+M and Ctrl+Shift+H. | 4.51.0. |
| 59 | Each half of a bond has the color of its atom's ball. | 4.48.0. |
| 60 | SEQ keeps the strip toggle; the alignment window is in its context menu and in Display > Panels. | 4.57.0. |
| 61 | On WSLg a change of the UI scale waits for the next start, with a message that says why. | 4.43.1. Other displays change at once; 27c open, order 1. |
| 62 | A session may hold three things PyMOL does not know: the key `pymolish`, a seventh item in the record of a scene, and the key `pymolish_unique_settings`. | Built 2026-11-23, in 4.43.1 to 4.51.0. Since 4.63.0 the key `pymolish` also holds the shot list; since 4.64.0 the setting `bg_image_filename` may hold the picture as text, which PyMOL 3.2.0a reads. |
| 63 | A loaded structure opens with its ligands as `ball_and_stick`. | 4.49.0. |
| 64 | The CPK table stays as written, 28 elements. | 4.50.0. Comparing it with the RasMol manual is still on the user's list. |
| 65 | A scene is picked for Update, Rename and Delete with a right click or the arrow keys. | 4.44.0. |

Chosen while building 4.60.1 to 4.65.0, each the smaller or the recommended
option, under the same word of the user. Say so if another one is wanted:

| No. | Choice | Built | To change it |
| --- | --- | --- | --- |
| 66 | Rock > Random: "change directions by random amount of rotation from 15-180 degrees" was read as: spin a random 15 to 180 degrees about one axis, then about another one, either way round. | 4.60.1. | `RANDOM_DEG` and `_random_turn` in `action_toolbar.py`. |
| 67 | The connector: command `agent_server`, port 9257, MCP over Streamable HTTP with the standard library (no SDK), token from `PYMOLISH_AGENT_TOKEN` or new each run. | 4.61.0. | The other names considered: `mcp`, `connector`. A kept token needs the storage design of question 48. |
| 68 | The setup helper copies a line for the user to run; it does not run it and does not edit a client's file. | 4.61.0. | A button that runs `claude mcp add` after a confirmation. |
| 69 | 15e, fog: a "fog" / "no fog" row in the light menu, on top of any look (the plan offered this or a look with fog). Names: "balls in glass", "cartoon cylinders". Balls in glass draws `ball_and_stick` in the atoms' colors, not grey spheres: presets do not recolor. | 4.62.0. | One row in `menu.presets`; `preset.balls_in_glass`. |
| 70 | 15e, shade of the look "soft": `ambient_occlusion_scale` 16, chosen by eye on 1oky against 12, 20 and the default 25 (black blotches). | 4.62.0. | One number in `preset.LOOKS`. |
| 71 | 15e, color steps in the viewport: nothing built. The look "comic" already draws them there (`ray_trace_mode_3` in `anaglyph_header.fs`); a new setting was written, measured to change nothing, and taken out. | 4.62.0. | - |
| 72 | Step 19: the strip got a ruler of seconds for the playhead, so that a drag on a block can move it. State Sweep stays under Movie > Program: the Timeline has no shot of its kind. | 4.63.0. | A shot "state sweep" in `shots.py`. |
| 73 | 21f: FXAA is off when the program starts, because only WSLg was tried; the menu is one check row; the setting stops at 1 (no SMAA). | 4.65.0. | Default 1 in `SettingInfo.h`, once seen on Windows and macOS. |

Decided by the user on 2026-11-23:

| Question | Decision | State |
| --- | --- | --- |
| 53 | The reported freeze is the toolbar UI-scale change from 150 % to 120 %. | 27d, built in 4.43.1: reproduced on WSLg, where the scale now waits for the next start. 27c open, order 1. |
| 54 | The first sequence-window release includes loaded structure chains plus FASTA import/alignment, with secondary structure from loaded coordinates. | 33a–c, built together in 4.57.0 with optional local MAFFT (answer 55). |
| 56 | Standard CPK atom colors within selected residues. | 11c, built in 4.50.0 (`color_cpk`). |
| 55 (2026-11-24) | Optional local MAFFT executable. | 4.57.0; separately installed, Linux 7.505 tested. |
| 42 (2026-11-24) | Optional official OpenAI/Anthropic SDKs. | 4.58.0, the extra `ai`; installed footprint of SDKs and dependencies measured at about 27 MB. The live trial of step 31 is open, order 2. |

Built with the recommended answer on 2026-11-23, and decided so by the user
on 2026-11-24 (table above):

| Question | Built | Version |
| --- | --- | --- |
| 57 | A click on an empty star rates up to it, on a filled one down to the one before. | 4.46.0 |
| 58 | Ctrl+L stays zoom only; the new action has Ctrl+Shift+M and Ctrl+Shift+H, which can be changed in the shortcut editor. | 4.51.0 |
| 59 | Each half of a bond has the color of its atom's ball. | 4.48.0 |
