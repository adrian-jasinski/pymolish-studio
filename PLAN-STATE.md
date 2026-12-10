# pymolish-studio — shipped state

[Back to the roadmap](PLAN.md).

**Shipped state, checked 2026-12-09: 4.106.0.** Packages for Debian and
Ubuntu (5e): the Linux bundle as a .deb for the Releases page, and a
`debian/` source package for the PPA `adekshlaq/pymolish`, for Ubuntu
26.04 and 26.10, which uses the Python and PySide6 of the distribution.
Not uploaded yet. Suite of the installed PPA package in a container of
each series: 1308 passed, 210 skipped, 1 failed (the docs home test,
from the README commit of that day). The suite was not run again on this
machine: no program code changed.

At 4.105.0, S > cartoon names its
styles apart (default, cylinders, wired cartoon, wired cylinders, spring)
and each sets wire and cylinders; Presets > cartoon has "wired cartoon",
"wired cylinders", "contour cartoon" without surface and "contour cartoon
with surface"; the themes graphite and forest are new. Suite: 1297
passed, 222 skipped.

At 4.104.0, prepared ligands are
loaded as a new group with one object per ligand; the charge states,
tautomers, stereoisomers and conformers of a ligand are the states of its
object, the first ligand is shown and the others are switched off (42b).
Suite: 1295 passed, 222 skipped.

At 4.103.0, Tasks > Prepare
Ligands... (step 42): a Ligands page that takes SMILES lines or the
molecules of SDF, MOL, MOL2, SMILES and CSV files and makes 3D structures
with hydrogens, loaded as one object with a state per structure (a group
of objects since 4.104.0) and written as `ligands.sdf` with a report. Per ligand: cleanup, largest fragment,
filters, charge states for a pH from a table of 27 common groups with
typical pKa values (not a prediction for the molecule), the drawn tautomer
and the ones RDKit ranks best, stereoisomers of what was left open, ETKDG
with MMFF94 or UFF, optional conformers. RDKit only, nothing downloaded.
Suite: 1291 passed, 226 skipped.

At 4.102.0, Tasks > Prepare
Structure... (41c): a Preparation page that inspects a loaded object
(parts to keep, findings that select their atoms) and makes a repaired
copy `<name>_prepared` with a report: PDBFixer for protein, nucleic acid
and water, optional OpenMM relaxation that keeps the hydrogens of the
chosen pH, ligands and ions carried over with their bond orders, no
download, the source never changed. In Predict Structure... the Program
field lists every copy of the engine found (installed environment, `PATH`,
conda environments; 4.101.0). Suite: 1269 passed, 226 skipped.

At 4.100.0, Tasks has four engines:
Boltz-2, ESMFold v1 (transformers), OpenFold3 0.5.1 and LocalFold in the
browser (import of its Download All zip). Each of the first three installs
into its own environment on Python 3.13 (Install... in the window,
`./install --engines`, `python -m pymol.tasks.install`); Boltz 2.2.1 runs
there with five pins moved. The PAE picture is built once per result.
Suite: 1258 passed, 226 skipped.

At 4.99.0, Tasks (41a): a Tasks menu
between Setting and Scene and a Tasks button after Presets open the Tasks
window. Predict Structure... folds proteins, complexes and proteins with
ligands with Boltz-2, installed by the user in its own environment and run
as a separate process; alignments from A3M/CSV files, from the ColabFold
server after a consent window, or none; Runs page with log, Cancel, scores,
PAE picture and the model loaded colored by pLDDT. Suite: 1251 passed,
226 skipped.

At 4.98.2 the core also builds as a
WebAssembly wheel for Pyodide (4.98.1): CI job `build-Pyodide` builds it,
tests it in Node and adds it to the release. In WebGL 2 it draws
cartoon, sticks, lines, spheres, surfaces and labels and picks atoms
(4.98.2); the page that uses it is in `pymolish-wasm` (plan 40b).
Desktop builds are unchanged; suite: 1238 passed, 226 skipped. Since
2026-12-03 that page has a toolbar, the Objects panel with the menus of
`pymol.menu` and saving to the browser's downloads (40c, first part; no
version here; its own test: 32 checks pass). Since 2026-12-04 it is
live at <https://adrian-jasinski.github.io/pymolish-wasm/> with the
4.103.0 wheel. On 2026-12-10 the page got the desktop's toolbar icons
and the 4.106.0 wheel, whose Presets menu has the rows of 4.105.0
and it starts with 1hpv (a ligand between two chains) in place of 1tii
and has the Palette and Background buttons of the desktop's toolbar
(`pymolish-wasm` commit `d8739d3`, pushed; `ca47458` and `f7e50b8`, local;
its test: 43 checks pass; the Pages run of the push failed for lack of the
release); the live page stays on 4.103.0 until release v4.106.0 exists.
Release v4.103.0 was published by hand without a macOS
bundle (no macOS runner on GitHub that day) and still has none on
2026-12-07. Since 2026-12-10 CI has no macOS job (commit `152212de`, on
the user's request): releases hold Linux and Windows files and the
wheels; the docs send Mac users to the build from source.

At 4.98.0, the Movie button is in the
row under the object list, after SEQ, no longer in the action toolbar; it
opens and closes the Timeline and is lit while the Timeline is open. The
row fills its width: the mouse mode button takes what the others leave.

At 4.97.0, Windows gets an unsigned
per-user installer, `pymolish-<version>-Windows-X64-setup.exe`, built with
Inno Setup 6.7.1 (pinned, SHA-256 checked) from the same bundle as the
ZIP: wizard, Start entry, upgrade in place that keeps user files and
removes obsolete bundled files, uninstall from Installed apps. CI compiled
it in 59.0 s and installed, upgraded, launched headless and uninstalled it
on a runner; the hand trial on a clean desktop is open (5d, order 4).

At 4.96.1, source-install scripts
detect the system, offer required dependencies and optional extras,
build locally and print the launch command. Linux build, dependency and
headless/Qt checks passed; suite: 1257 passed, 206 skipped. Windows cmd
preview passed; complete clean-machine installations remain open in
[step 39](docs/plans/39-source-install.md). The existing 4.95.0 neon
palette and 4.96.0 footer changes are recorded below.

On 2026-11-26/27, after
answer 139 A: 4.92.0 (15q), 4.93.0 (15r), 4.94.0 (21g) and 4.94.1 (the
commercial-build leftovers removed); steps 15 and 21 are finished. Before
that, at 4.91.0: Seven versions were built
that day from the planning update of the morning (15m to 15p, 32c, 34d and
the surface worker of 1b): 4.83.0 to 4.89.0; an eighth, 4.90.0, from a
request of the same day (the alignment window shows the secondary
structure only as the drawn track); 4.90.1 repaired three faults found
by CI on Windows and macOS. Questions 121 to 125 are answered and built;
128 and 129 were answered **A** on 2026-11-26. The glow menu entry of
answer 128 A shipped in 4.91.0; the glow in saved pictures (15q, 15r,
answer 139 A) followed in 4.92.0 and 4.93.0, which finished step 15. Solid
stays the default, with no code change. See [the decisions](PLAN-ANSWERS.md#decisions-128-and-129)
and [current work](PLAN.md). The
documentation (step 38a to 38d, answers 126 A and 127 A) was written and
captured on 2026-11-26 at 4.90.0: it changed no program code and has no
version. The Windows workflow produces the unsigned portable ZIP and,
since 4.97.0, the unsigned per-user installer (answer 137 A); signing
(138) is deferred. Built since
4.19.43, with the tests and GUI checks recorded in
[PLAN-DONE.md](PLAN-DONE.md):

| Version | What |
| --- | --- |
| 4.20.0 to 4.21.0 | The version rule (step 29). The bar: "Bg", icons, "Draw", the Open button. |
| 4.22.0 to 4.25.0 | Palette `chimerax`, blue hover in every menu, Orient on what is visible, sleeping idle threads, rename on the row, the scene buttons of the core deleted. |
| 4.26.0 | The packed session file `.psex`. |
| 4.27.0 to 4.29.0 | The property table: window, editing, import and export. A fix in the core. |
| 4.30.0 to 4.31.0 | Quick-select chips; UI scale from 50 to 300 %, live. |
| 4.32.0 to 4.35.0 | The ligand in 2D (command and panel), `stage` with floor, shadow and mirror, five color themes. |
| 4.36.0 to 4.40.0 | Step 30: the 2D picture with circles, tones and a larger legend; the table's alignment and icon; the live UI scale with sharp icons; the preset menu with three submenus, and no preset colors a cartoon or a surface; a clean row for crystallization additives; Undo and Redo for a row of the preset menu. |
| 4.41.0 | Palette `halo` (11b): five colors of a brand book and seven added ones. |
| 4.42.0 to 4.43.0 | Step 32: an icon on each of the four buttons under the object list; a Movie button in the action toolbar that opens and closes the Timeline panel. |
| 4.43.1 to 4.43.2 | Two repairs: the UI scale waits for the next start on WSLg, where the rebuilt window came back late or not at all; the 2D picture of a ligand is no longer cut at one side. |
| 4.44.0 | One click recalls a scene. |
| 4.45.0 to 4.46.0 | The property table: columns kept in the session (the new session key `pymolish`), counted columns, Follow, the row of a picked atom, stars. |
| 4.47.0 | Scenes keep the style of presets and colorings. |
| 4.48.0 to 4.49.0 | The representation `ball_and_stick`; ligands drawn with it by the presets and when a structure is loaded. |
| 4.50.0 to 4.51.0 | `color_cpk`; `ligand_next`, the next ligand with its polar contacts. |
| 4.52.0 to 4.55.0 | Ball and stick in the S and H menus of the panel and under C > by rep; S > ball and stick holds only ball size and bond thickness; balls 0.25 of the atom radius by default (was 0.31); wire, sticks and nb_spheres taken out of S and H (the commands stay). |
| 4.56.0 | The ligand in 2D (24c): the pocket's outline, halos on atoms open to the solvent, metal contacts, Show in 3D, distances in tooltips, Tab through the residues. |
| 4.57.0 | Sequence window (33a–c): loaded chains and FASTA, local MAFFT, secondary structure, linked selection, fitting with Undo, statistics/export and session persistence. |
| 4.58.0 | AI chat (31a, 31c): a Chat tab beside the command line, `ask`, live discovery of commands/settings/presets, reviewed execution with confirmation, Stop and Undo; optional `ai` extra. Stand-in tests only, no live provider yet. |
| 4.58.1 | Ligand 2D: a ligand in an object of its own (extracted, docked) selects and zooms on its residues again. |
| 4.59.0 | Action toolbar: a Sequence alignment button, Zoom and Rock as menus like the others (Rock: rock, spin about X/Y/Z, random axis, stop), Bg and Draw icon only. |
| 4.60.0 | Sequence window: a Jalview-like consensus secondary-structure track (cylinders, arrows, numbered) and residue colors (Zappo, hydrophobicity, percent identity). |
| 4.60.1 | Rock > Random keeps turning: by a random 15 to 180 degrees about one axis, then about another one, until Stop (it stopped after the second turn). |
| 4.61.0 | Agent connector (31b): `agent_server on` serves the reviewed operations of the Chat tab to Claude Code or Codex on this computer, over MCP on 127.0.0.1 with a token. An AI assistant button in the toolbar: Chat, the connector on and off, a setup line to copy. |
| 4.62.0 | 15e: the presets "balls in glass" and "cartoon cylinders", a fog row in the light menu, shade in the pockets of a surface in the look "soft". |
| 4.63.0 | Step 19: the shot list of the Timeline is kept in the session; shots are dragged and stretched on the strip, under a ruler of seconds; Movie > Program lost Camera Loop, Scene Loop and State Loop. |
| 4.63.1 | `sphere_mode` stops at 9 (21f). |
| 4.64.0 | A session carries its background picture (21f). |
| 4.65.0 | Smooth edges in the viewport: Setting > Rendering > Antialias (Real Time), an FXAA pass, off by default (21f). |
| 4.66.0 | Chat sign-in in the browser (31d): "Continue with ChatGPT" (the user's ChatGPT plan) and "Continue with OpenRouter" (credits there), the models of the account as a list, "Stay signed in" in the keychain of the operating system. Stand-in tests only, no real sign-in yet. |
| 4.67.0 | The sequence in a tab: Sequence, between Command and Chat, with the clicks, drags and menus of the rows in the viewport; SEQ opens it, and its arrow has "Show in viewport". The AI assistant button moved from the toolbar to the row under the object list. |
| 4.68.0 | Chat with a Claude account (31d): the provider "Claude Code" runs the conversation through the Claude Code installed on the computer and its own sign-in in the browser; no API key, no extra `ai`. Tried in the real window with a Team plan. |
| 4.68.1 | File > Get by UniProt and Get Predicted Structure no longer fail where the old pymolish plugin is a startup plugin: that plugin is not loaded (37a). |
| 4.69.0 | The Delete key deletes the current row of the Objects list; a group asks first and goes with its members (37b). |
| 4.70.0 | Rows of the Objects list are moved by a drag with the right button, or with Alt and the arrow keys: order, into a group, out of it (23b). |
| 4.71.0 | Thirty colors in each of the ten named palettes; the menu shows the first ten (37c). |
| 4.72.0 | Colors are dragged to their place in the New/Edit palette dialog (37d). |
| 4.73.0 | The mouse mode button shows the icon and the short name ("Viewing") and is as wide as that (37e). |
| 4.74.0 | The Sequence tab has the lists Mode, Labels and Gaps and a button for the alignment window (37f). |
| 4.75.0 | A−, A+ and Reset beside the tabs Command, Sequence and Chat: a text size per tab, kept (37g). |
| 4.76.0 | An experiment: `set surface_type, 7` builds the molecular surface on a grid with marching cubes (1b). 1aon 1.67 s against 5.18 s, 4v6x 9.41 s against 34.31 s, at the same count of triangles. Not a default, no menu row. |
| 4.76.1 to 4.76.14 | Step 8, no feature: 230 hand-managed buffers of the core own their memory, 215 VLA macro calls are member calls, 894 lines of dead code deleted. Fixed on the way: `load_png` with a data URL that is not base64, `valence` with a source object, a surface with `ambient_occlusion_mode` 3 and spheres of a part of an object with `sphere_mode` 6 to 8 no longer crash or corrupt memory; three leaks. |
| 4.77.0 | The model of the Chat tab and of the agent connector runs `list_uniprot_structures`, `fetch_by_uniprot`, `fetch_uniprot_ligands` and `fetch_fold`; more than ten entries load in the background. A switch "Download without asking" in the Chat tab. |
| 4.77.1 | No feature: `safe_eval` (the reader of vectors and color lists given as text) no longer runs Python. |
| 4.78.0 | The model runs 286 of the 504 commands it finds, before 88: measurements, labels, spectrum, presets, groups, maps, movie frames without a question; builder, fit, split and file commands with one. |
| 4.79.0 | A switch "Run without asking" in the Chat tab, off at every start: while it is on, the model and the agents on the connector run every reviewed command, and Python with "Trusted Python" ticked, without the question. It replaces "Download without asking" (4.77.0). |
| 4.80.0 | The provider "OpenAI" of the Chat tab has the button "Continue with ChatGPT" next to its field for an API key; while signed in the ChatGPT plan is used and the key field is hidden. The entry "ChatGPT" left the list of providers. The sign-in is that of 4.66.0: stand-in tests only, no real sign-in yet. |
| 4.81.0 | "Solid (grid)" in Setting > Surface: the grid surface of 4.76.0 with cavity culling (on by default, closed cavities under 25 A3), "Cavities and Pockets Only" and "(Culled)", and "Solvent Accessible". "Solid" stays the default. |
| 4.82.0 | Presets > surface look: glossy, candy glass, frosted, clay. A row shows the protein as a surface in that material with the ligands as balls and sticks; the three round ones use the grid surface with a probe of 3 A. Ray-traced pictures on white and black; not yet looked at in the viewport. |
| 4.83.0 | Four presets after reference pictures: space filling, illustrated atoms, licorice, bond shell; the row "illustration" is called "contour cartoon"; "glossy (light only)" in the light menu (15m). |
| 4.84.0 | Presets > transparency: cartoon, spheres, surface and ball and stick, each opaque, 25, 50 or 75 %, for whole objects; the setting `ball_and_stick_transparency` (34d, 15n). |
| 4.85.0 | The Presets menu in groups: cartoon, atoms and bonds, surface, binding; then transparency and solvent; light, theme and floor under "Scene appearance" (15o). |
| 4.86.0 | The five buttons under the object list are larger and have a short text each: mouse mode, SEQ, Chat, Wizard, Cmd; two rows in a narrow panel (32c). |
| 4.87.0 | The outline of a look in the viewport: figure, soft, flat, comic, sketch, illustrated atoms and contour cartoon; the setting `viewport_outline` (15b). |
| 4.88.0 | An experiment: `set glow, 1` lays a halo in the colors of what is drawn around it, in the viewport. No menu row in this release (15p; answer 128 A schedules it). |
| 4.89.0 | A large surface is built in the background: the window stays in use and the surface appears when it is ready; pictures and exports wait for it; the setting `async_surface` (1b). |
| 4.90.0 | The Sequence alignment window shows the secondary structure only as the drawn track at the bottom; the line of characters above every residue and its legend are gone, a row is one line high (a request, step 33). |
| 4.90.1 | No feature: F2 renames a scene on macOS too; the font buttons of a tab keep the requested size; SDF properties read the same with Windows and Unix line endings (found by CI). |
| 4.91.0 | Presets > light has a row "glow" / "no glow" beside fog: the halo of 4.88.0 from the menu, with Undo; a scene keeps it like the fog. Viewport only (answer 128 A). |
| 4.92.0 | Draw (fast) and `png` at another size get the post-process of the window: glow, the outline of a look, FXAA. The halo is the same share of the picture at any size (15q). |
| 4.93.0 | Ray-traced pictures get the glow halo, made on the CPU from the ray depth; into the alpha on a transparent background (15r). |
| 4.94.0 | Undo and Redo of every step: a typed line or script, a menu row, a command that adds, removes or edits, a move of atoms; the toolbar buttons name the step; `undo_enable`, `undo_disable`, capability `multi_undo` (21g). |
| 4.94.1 | No feature: `-n`, `IncentiveOnlyException` and the test marks `incentive`/`properties` removed (21g). |
| 4.95.0 | Palette `neon`, already present before the source-install work; twelve neon tones extended to thirty colors. |
| 4.96.0 | Buttons under the object list in one row, icons except SEQ, with equal gaps; already present before the source-install work. |
| 4.96.1 | Build tooling: `./install` and `install.cmd`, apt/dnf or existing Pixi, local environments, optional extras, preview, checks and launch instructions (39a). |
| 4.97.0 | Windows installer (5d): an unsigned per-user Inno Setup `setup.exe` beside the ZIP, with upgrade, uninstall and executable version metadata; built, tested and checksummed in CI. |
| 4.98.0 | Movie button moved from the action toolbar to the row under the object list, after SEQ; the row fills its width, the mouse mode button taking the spare width (a request, step 32). |
| 4.98.1 | Build: the core as a Pyodide wheel (Emscripten, WebGL 2, GLSL ES 3.00 shaders); CI job `build-Pyodide` with a Node smoke test; the wheel joins the release (40b). |
| 4.98.2 | No feature on desktops: in WebGL 2 spheres, surfaces and labels draw; the surface transparency sort takes the shaders' matrix instead of asking GL (40b). |
| 4.106.0 | Packages for Debian and Ubuntu (5e): `packaging/build_deb.sh` and a CI step make `pymolish-<version>-amd64.deb` from the Linux bundle (/opt/pymolish, menu entry); `debian/`, `packaging/ppa.sh` and `packaging/test_deb.sh` make and check the source package for a Launchpad PPA (Ubuntu 26.04, 26.10). No change to the program. |
| 4.105.0 | S > cartoon: default, cylinders, wired cartoon, wired cylinders, spring, each setting wire and cylinders; Presets > cartoon: "wired cartoon", "wired cylinders", "contour cartoon" without surface and "contour cartoon with surface"; themes graphite and forest. |
| 4.104.0 | Tasks > Prepare Ligands... (42b): the result is a group with one object per ligand, its structures as states; the first ligand shown, the others switched off. |
| 4.103.0 | Tasks > Prepare Ligands... (42a): the Ligands page; cleanup, charge states for a pH from a table of 27 groups, tautomers, stereoisomers, conformers; `ligands.sdf` and a report. |
| 4.102.0 | Tasks > Prepare Structure... (41c): Preparation page, inspection with findings, parts to keep, repair by PDBFixer, optional relaxation, ligands and ions untouched, report and run folder. |
| 4.101.0 | Predict Structure...: Program is a list of the engines found on this computer (installed, `PATH`, conda environments); a path can still be typed or chosen. The installed copy is now the default before `PATH`. |
| 4.100.0 | Tasks engines (41b, 41d, 41e): ESMFold v1, OpenFold3, LocalFold in the browser with Import Result...; Install... and `--engines` set engines up on Python 3.13; the PAE picture built once. |
| 4.99.0 | Tasks (41a): menu Tasks and a Tasks button; Predict Structure... with Boltz-2 in its own environment, alignment files, a consented ColabFold search or none; Runs page with Cancel, scores and PAE; results as `boltz_<name>` colored by pLDDT. |

Of the ten features requested on 2026-11-20, all ten have a working
version: the tenth, the surface looks, shipped in 4.82.0 on the grid
surface of 1b (4.76.0, a menu row with its cavity settings since
4.81.0; today's surface stays the default, answers 105 A and 129 A). Steps 19, 20,
25, 26 and 29 are finished, and so are steps 32 and 34 with 32c (4.86.0)
and 34d (4.84.0). Of step 15 the glow menu of answer 128 A shipped in
4.91.0, and the glow in saved pictures (15q, 15r) in 4.92.0 and 4.93.0. Of the
eleven drafts of 2026-11-23, all eleven have a working version;
the chat (31a, 31c) shipped in 4.58.0, its external connector 31b in 4.61.0,
the sign-in in the browser 31d in 4.66.0 (its ChatGPT half sits in the
provider "OpenAI" since 4.80.0), the provider "Claude Code" in
4.68.0. Only that last one was tried with a real account (two turns on
the user's Team plan); the other providers saw no paid request and no
real sign-in by this program itself until the user reported on 2026-11-26
that the Chat tab works with Claude Code and with ChatGPT, signed in; what
is left of the live trial is order 2.
