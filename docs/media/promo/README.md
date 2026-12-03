# The promo clip: from PyMOL 3 to pymolish-studio

[How the pictures and clips were made](../README.md) · Made with version 4.102.0, 2026-12-03.

A clip of 47.5 seconds for a post on LinkedIn. It shows the window of
Open-Source PyMOL 3, lets it turn into the window of pymolish-studio around
the same turning protein, and then goes through nine looks of the Presets
and Palette buttons.

## The plan

| | |
| --- | --- |
| Goal | Show in under a minute that the fork is still PyMOL underneath and looks and works differently on top |
| Viewer | Structural biologists and people who used PyMOL once; most see it without sound, so every step has a caption |
| Format | 1920 x 1080, 30 pictures per second, MP4 (H.264, AAC) |
| Protein | Hemoglobin, `4hhb`: four chains and four hemes, so palettes and surfaces have something to show |
| Voice and music | Not made yet: the first cut is silent. Planned with ElevenLabs (text to speech and music); `edit.py` mixes them in when the files are there |
| Not in it | Ray-traced pictures, the Tasks menu, the sequence and ligand panels: one idea per clip |

## Storyboard

Times in seconds. "Clicked" means the pointer opens the real menu; the other
looks trigger the same menu rows without showing the menu.

| Time | Picture | Caption |
| --- | --- | --- |
| 0.0 to 6.5 | The PyMOL 3.2 window, hemoglobin as it loads (green cartoon), turning | This is open-source PyMOL 3. |
| 6.5 to 8.5 | The morph: both windows move and scale so that the two proteins lie on each other, the old window fades into the new one | Same engine underneath… |
| 8.5 to 12.5 | The pymolish-studio window, same protein, same pose | …in a new window. This is pymolish-studio. |
| 12.5 to 16.8 | Clicked: Presets > cartoon > pretty | Presets › cartoon › pretty |
| 16.8 to 20.6 | Clicked: Palette > Pastel; then `util.cbc` | Palette › pastel, colored by chain |
| 20.6 to 24.6 | Clicked: Presets > surface > candy glass | Presets › surface › candy glass |
| 24.6 to 27.0 | Palette neon, light > glow | Palette › neon, Presets › light › glow |
| 27.0 to 30.0 | cartoon > spring | Presets › cartoon › spring |
| 30.0 to 33.0 | theme > clay, surface > clay | Presets › theme › clay, surface › clay |
| 33.0 to 36.0 | Palette pastel, atoms and bonds > illustrated atoms | Presets › atoms and bonds › illustrated atoms |
| 36.0 to 39.0 | cartoon > pretty, light > comic | Presets › light › comic |
| 39.0 to 42.0 | theme > night, light > glow | Presets › theme › night, light › glow |
| 42.0 to 47.5 | End card: logo, the question, the address, the notice about Schrödinger | |

## Voice

Five lines, in `plan.VOICE` with the second at which each starts.

1. (0.4) This is PyMOL. Open source, and a workhorse of structural biology for more than twenty years.
2. (6.9) Same engine underneath. A completely new window. This is pymolish studio.
3. (12.7) One click on Presets restyles the whole structure. Pick a palette. Turn the surface into glass. Add a neon glow.
4. (28.6) Soft clay. Illustrated atoms. Comic outlines. All of it live, in the viewport.
5. (42.3) Is this still open-source PyMOL? Yes, and no. pymolish studio. Free, open source, on GitHub.

## Text for the post

> Is this still open-source PyMOL? Yes. And no.
>
> pymolish-studio is a fork of Open-Source PyMOL: the same engine
> underneath, with a new window, new ways to show a structure and new
> features. One click on Presets turns the classic green cartoon into
> glass, clay, neon glow or a comic drawing, live in the viewport.
>
> Free and open source, for Linux, Windows and macOS:
> https://github.com/adrian-jasinski/pymolish-studio
>
> (An independent fork. Not affiliated with or endorsed by Schrödinger, LLC.)
>
> #PyMOL #StructuralBiology #OpenSource #MolecularGraphics

## How it is made

Run from the top folder of the repository. Each take puts its window on the
screen and takes the keyboard while it runs.

```
export PROMO=/an/empty/folder
env -u PYMOL_PATH -u PYMOL_DATA -u PYMOL_SCRIPTS -u TUT QT_SCALE_FACTOR=1.5 \
  XDG_CONFIG_HOME=$PROMO/cfg3 <PyMOL 3>/bin/pymol -qk $PWD/docs/media/promo/take_pymol3.py
XDG_CONFIG_HOME=$PROMO/cfg pymolish -qk $PWD/docs/media/promo/take_pymolish.py
python docs/media/promo/edit.py $PROMO promo.mp4     # sound: $PROMO/audio/vo1.mp3 ... music.mp3
```

`plan.py` holds the timing for all three: the view, the frames of the morph
and of each look, the captions and the voice lines.

What is real and what is not:

- **Both windows are the running programs**, grabbed as widgets, one
  picture per frame, as in [capture/](../capture/). PyMOL 3 is 3.2.0a, built
  from the upstream source, at a scale of 150 % like pymolish.
- **The turn is not real time.** Each frame turns the protein by 0.8° and is
  then grabbed, so the clip is smooth at 30 pictures per second whatever
  the grab takes. It says nothing about how fast either program draws.
- **The morph is made in the edit**, not by either program.
- **The pointer and the captions are drawn on the frames.**
- **`util.cbc` (color by chain) is called by the script** after a palette is
  picked: a palette alone colors whole objects. Its output shows in the
  Command tab.
- **The looks are the viewport**, not ray-traced pictures.
