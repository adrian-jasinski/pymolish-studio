# How the pictures and clips were made

[Docs home](../README.md) · Pictures and clips of version 4.105.0, taken 2026-12-09.

Every picture of the window on these pages is the running program. This
page records how each one was made, so that a changed feature gets a new
picture of its own and the rest stays.

## What they were made with

| | |
| --- | --- |
| Program | pymolish-studio 4.105.0 (4.106.0 added packages only, nothing in the window), PySide6 and Qt 6.12.0 |
| Date | 2026-12-09; the pictures before were of 4.90.0, 2026-11-26 |
| System | Ubuntu 24.04 under WSL 2 on Windows (WSLg), graphics through Mesa d3d12 |
| Theme and size | dark theme, UI scale 150 % (the values the program starts with) |
| Window | 1280 x 800 at 150 %, which is 1920 x 1200 pixels; 1470 x 800 for the movie clip, because the Timeline needs the width |
| Profile | none of the user's: started with `-k` (no pymolrc, no plugins) and `XDG_CONFIG_HOME` on an empty folder |
| Colors | Palette > Pastel and Background > Night in the pictures of the guides for ligands, sequences, scenes and tasks (`cap.dress()` picks the two toolbar rows), so that they look alike; `window.png` and the appearance clip keep the colors a structure opens with |
| Structures | `1oky`, `4hhb`, `1ake`, `4ake` and `1zin`, fetched from the RCSB Protein Data Bank as mmCIF; the fragments `ala`, `gly` and `trp` of the program; aspirin, ibuprofen and caffeine typed as SMILES |
| Other programs | MAFFT 7.505 for the alignment, RDKit 2026.09.2 for the three ligands, ffmpeg 6.1.1 for the clips, Pillow for the sheets of rendered pictures |

Nothing was tried on Windows or macOS: a picture shows the window on the
system above and does not say how it behaves elsewhere.

## The method

The scripts are in [capture/](capture/). Each one starts the real window,
does the steps with the mouse events of Qt (`QTest`: clicks on the real
buttons, menus and cells), and saves what the widgets draw.

```
export PYMOLISH_CAPTURE=/an/empty/folder      # gets work/ and out/
XDG_CONFIG_HOME=$PYMOLISH_CAPTURE/cfg python docs/media/promo/hidden.py -qk $PWD/docs/media/capture/a_appearance.py
pymolish -ckq $PWD/docs/media/capture/render.py
CRF=18 docs/media/capture/encode.sh $PYMOLISH_CAPTURE/out/clip-appearance /a/folder/outside/appearance.mp4 1920
```

Run them from the top folder of the repository, with the Python that has
pymolish. `promo/hidden.py` keeps every window off the screen, so a
scenario does not take the keyboard or the desktop; all pictures of
2026-12-09 were taken that way. `pymolish -qk <scenario>` instead shows the
window and takes the screen for up to a minute. A scenario takes 40 to 90
seconds. Each writes a log (`out/a.log` ...): a step that failed is in it
as `STEP FAILED`, and all seven logs had none.

What is not a plain screenshot, and why:

- **Menus and separate windows are laid on the window picture.** WSLg does
  not let a program grab the screen (the picture is black), so the window
  and each open menu, dialog or floating panel are grabbed as widgets and
  put together at the place Qt shows them. A menu that would reach past
  the right or the lower edge of the window is drawn inside it, as the
  edge of a screen does (since the clips of 2026-12-09); the menu of the C
  button and its submenu in the first clip are placed by the script for
  the same reason.
- **The alignment window is placed by the script** under the viewport in
  `sequence-fit.png` and in the sequence clip. It is a window of its own,
  and where it stands on a screen is the user's choice.
- **The pointer and the caption bar of the clips are drawn on the frames.**
  A widget grab has no pointer. The pointer is drawn where the click or
  the hover of that step went; the bar at the bottom names the step. They
  cover the lowest 30 points of the window.
- **Clips show real time at a low frame rate.** One grab of the window
  takes more than a tenth of a second, so the clips have 6.6 to 8.0
  pictures per second (stored at 12 per second by repeating pictures). Nothing was cut or sped
  up. They are not a measure of how fast the program is.
- **Rendered pictures are marked as such** in their captions: they are
  ray-traced output of `render.py`, not pictures of the window.

## Pictures of the window

| File | Used in | Script | Steps | Size |
| --- | --- | --- | --- | --- |
| `img/window.png` | Getting started | `a_appearance.py` | The window after File > Get PDB... > 1oky > Download | 1920 x 1200, 359 KB |
| `img/appearance-presets.png` | Appearance | `a_appearance.py` | Presets, pointer on surface; cut to the right part of the window | 1080 x 870, 121 KB |
| `img/appearance-look.png` | not used on a page now | `a_appearance.py` | The viewport after Presets > surface > glossy, in the view of render.py | 922 x 753, 266 KB |
| `img/saving-draw.png` | Saving | `a_appearance.py` | The panel of the Draw button alone | 447 x 309, 37 KB |
| `img/ligand-next.png` | Ligands | `b_ligand.py` | The viewport after Display > Zoom > Next Ligand with Contacts | 1012 x 813, 328 KB |
| `img/ligand-2d-pocket.png` | README, Ligands, docs home | `b_ligand.py` | Then the 2D button, a click on GLU 166 in the picture, Show in 3D | 1920 x 1200, 599 KB |
| `img/sequence-tab.png` | Sequences | `c_sequence.py` | The Sequence tab; a drag over a range of residues of 1ake | 1920 x 1200, 501 KB |
| `img/sequence-alignment.png` | Sequences | `c_sequence.py` | The alignment window alone, after Add chains… (chain A), Align sequences, Percent identity, Fit structures | 1860 x 593, 152 KB |
| `img/sequence-fit.png` | README, Sequences, docs home | `c_sequence.py` | The window with the alignment window laid under the viewport, after the fit | 1920 x 1200, 392 KB |
| `img/property-table.png` | README, Property table | `d_table.py` | The Table window alone: load_table scores.csv, a click on the header score, a click on the third star of trp | 1140 x 450, 30 KB |
| `img/objects-panel.png` | Structures | `d_table.py` | group small, ala gly; disable gly; a selection; a click on A of the group. Cut to the panel | 545 x 840, 56 KB |
| `img/scenes-panel.png` | Scenes and movies | `e_movie.py` | Scenes > Add; ligand_next; Add. Cut to the left part | 1650 x 840, 402 KB |
| `img/timeline.png` | README, Scenes and movies, docs home | `e_movie.py` | After the clip: Tour > Every scene, Add > Turn 360°, the turn dragged to 4 s | 2205 x 1200, 666 KB |
| `img/chat-setup.png` | Assistant | `f_chat.py` | The Chat tab, no key in the environment, no sign-in. Cut to the tab | 1920 x 282, 36 KB |
| `img/window-look.png` | README, Getting started | `g_tasks.py` | After the first clip: File > Get PDB... > 4hhb; Presets > cartoon > contour cartoon; Palette > Pastel; C > by chain > by chain(elem C) in the row of 4hhb; Background > Night; orient | 1920 x 1200, 228 KB |
| `img/tasks-prepare-structure.png` | README, Editing and analysis, docs home | `g_tasks.py` | 1oky; Tasks > Prepare Structure...; the Tasks window alone | 1056 x 1020, 196 KB |
| `img/tasks-prepare-ligands.png` | Editing and analysis | `g_tasks.py` | Tasks > Prepare Ligands...; three lines typed into Ligands; the Tasks window alone | 1056 x 1020, 106 KB |
| `img/tasks-ligands-result.png` | README, Editing and analysis, docs home | `g_tasks.py` | After the last clip: Prepare, the Tasks window closed, caffeine and ibuprofen switched off by a click on their rows; the light is still the one of contour cartoon | 1920 x 1200, 162 KB |

Three pictures are over the 500 KB aimed for (`ligand-2d-pocket.png`,
`sequence-tab.png` and `timeline.png`): scaling them down made the files
larger and the text worse, so they stay at full size.

The page Prediction of the Tasks window is in no picture: it shows the
folders of the engines in the user's home.

## Rendered pictures

Made by `capture/render.py` without a window. Each look is set by the call
its menu row makes (`preset.from_menu`, `preset.transparency`,
`preset.look`, `stage`). Before it: waters, sulfates and glycerol removed,
`color skyblue, polymer and elem C`, white opaque background, and one fixed
view in which the ligand shows in the opening of its pocket. 640 x 480 per
picture, `ray=1`.

| File | Used in | Size |
| --- | --- | --- |
| `img/appearance-surface-looks.jpg` | Appearance | 1280 x 960, 128 KB |
| `img/appearance-transparency.jpg` | Appearance | 1280 x 960, 126 KB |
| `img/appearance-floor.jpg` | Appearance | 1280 x 480, 111 KB |

Older pictures that are still used: `img/viewport-outline.jpg` (viewport
pictures of version 4.87.0, in Appearance) and the eleven palette strips
`img/palette-*.png`; the colors of the strips were compared with the
palettes of 4.90.0 and are the same (`palette-neon.png` came with 4.95.0).

## Clips

The clips are not in the repository. Until 2026-12-09 four MP4 files lay
in `docs/media/`, each opened from a poster picture in its guide; on
GitHub they did not show, so the files, the posters and the links were
taken out. The six clips below were made on 2026-12-09 into a folder
outside the repository, to be put on YouTube. The guides get the links
when the clips are there (order 3 of [PLAN.md](../../PLAN.md)); until then
each guide has the picture and the written steps.

MP4 (H.264, no sound, 12 pictures per second), encoded with `CRF=18`.
The steps are named in the caption bar of each clip.

| File | For the guide | Script | What it shows | Length, size |
| --- | --- | --- | --- | --- |
| `pymolish-1-first-look.mp4` | README, Getting started | `g_tasks.py` | File > Get PDB... > 4hhb > Download; Presets > cartoon > contour cartoon; Palette > Pastel; C > by chain > by chain(elem C); Background > Night; the molecule turned once around | 28 s, 1920 x 1200, 2748 KB |
| `pymolish-2-appearance.mp4` | Appearance | `a_appearance.py` | Presets > surface > glossy; transparency > surface > 50%; light > studio; Undo twice | 21 s, 1920 x 1200, 900 KB |
| `pymolish-3-ligand.mp4` | Ligands | `b_ligand.py` | Display > Zoom > Next Ligand with Contacts; the 2D button; a click on GLU 166; Show in 3D | 19 s, 1920 x 1200, 1034 KB |
| `pymolish-4-sequence.mp4` | Sequences | `c_sequence.py` | The Sequence alignment button; Add chains… with `chain A`; Align sequences; Percent identity; a drag over cells; Fit structures; Undo | 31 s, 1920 x 1200, 1323 KB |
| `pymolish-5-movie.mp4` | Scenes and movies | `e_movie.py` | A click on each of two scenes; the Movie button under the object list; Tour > Every scene; Add > Turn 360°; the right end of the turn dragged from 8 to 4 s; Play; the Export menu | 31 s, 2206 x 1200, 2591 KB |
| `pymolish-6-ligands-from-smiles.mp4` | Editing and analysis | `g_tasks.py` | Tasks > Prepare Ligands...; aspirin, ibuprofen and caffeine typed as SMILES with a name; Prepare; the page Runs; the Tasks window closed; clicks on the rows of the three molecules switch them off and on | 28 s, 1920 x 1200, 781 KB |

Checked: each file decodes from start to end with ffmpeg. Of each of the
two new clips (1 and 6) twelve frames spread over the clip were looked
at; of clips 2 and 5 the frames with the menus that were moved into the
window; of clips 3 and 4 one frame. The other frames were not looked at
one by one, and no clip was watched in a player. In clip 5 the Add and
Export menus, moved up into the window, cover the button they were
opened from.

`capture/poster.py` makes a picture with a play mark from the frames of a
clip: the picture that opens the clip on YouTube from a guide.

There is no clip of the Chat tab. It waits for a recorded conversation
with a real provider; the picture `img/chat-setup.png` shows the set-up
row only.

## The website

`docs/index.html` is the project page, served by GitHub Pages from the
folder `docs/` of `master` (`.nojekyll`: the files as they are, no
Jekyll). It shows the pictures above, and these:

| File | What | Made with |
| --- | --- | --- |
| `img/gallery/*.webp` | 22 ray-traced pictures, 1200 x 900, 2.1 MB together; 20 in the gallery, the nucleosome pair also in the glow slider | `capture/gallery.py`, pymolish 4.96.1, 2026-11-27 |
| `img/gallery/*-night.webp` | The three pictures at the top of README.md, 1200 x 900, 277 KB together: hemoglobin (4hhb) as contour cartoon, insulin (4ins) as balls in glass, the nucleosome (1kx5) in neon with glow. One background for all three, the row Night of the Background button; chains colored from the palette pastel or neon | `capture/gallery.py` (`NIGHT`), pymolish 4.105.0, 2026-12-09, 13 s |
| `img/presets/*.webp` | 42 ray-traced pictures, 800 x 600, 2.1 MB together: one per row of the Presets menu, hemoglobin (4hhb) in the pastel palette on the page's dark, the binding rows on the kinase 1oky; light, theme and floor on the pretty cartoon | `capture/gallery.py` (`PRESETS`), pymolish 4.96.1, 2026-11-27, 4 minutes |
| `img/logo-mark.png` | The ribbon of `img/logo-dark.png` alone, 192 x 192: the icon of the page | Pillow, cut from the logo |

```
PYMOLISH_CAPTURE=/an/empty/folder pymolish -ckq $PWD/docs/media/capture/gallery.py
PYMOLISH_CAPTURE=/an/empty/folder pymolish -ckq $PWD/docs/media/capture/gallery.py -- groel-clay
```

Each picture is a row of `RECIPES` or `PRESETS` in the script: structure, preset row,
palette, background, light, glow, theme, floor, set by the calls of their
menu rows. A theme is set before the preset (a surface takes its colors)
and again after it (presets color the ligands by chain). Waters and ions are removed, chains get the palette with
`util.cbc`, and the view fits the molecule into the 4:3 frame (the two
pocket pictures of 1oky use the view of `render.py`). The whole set took
about 13 minutes of ray tracing here, 9.5 of them for the mirror floor
under GroEL.

## Found while taking the pictures

- A theme picked after a surface preset leaves the surface in patches:
  the surface preset copies the carbon color of each residue into the
  per-atom `surface_color` of its other atoms, and `preset.theme` only
  colors atoms. Seen as a half-green clay surface of 1oky, headless, after
  the calls of the two menu rows in that order
  (`preset.from_menu("surface", "1oky", "clay")`, then
  `preset.theme("clay", "1oky")`); not tried by clicking. `gallery.py`
  sets the theme first. Not fixed yet.
- After File > Reinitialize (or `reinitialize`) with a floor on, the next
  `stage` first takes the old floor back and leaves the view 2 Å deep:
  the picture is empty. `stage off` before it avoids that; `render.py`
  does so.
- File > Open Recent lists the files of the user also with `-k` and an
  empty configuration folder, so that menu is in no picture.
- The dialog of File > Export Image As > PNG... still says "New in PyMOL
  2.0 ... the Draw panel in the upper right".

## When something changes

Change the script of the picture, run it, copy the new file over the old
one, and update its row here. Leave the other pictures alone.
