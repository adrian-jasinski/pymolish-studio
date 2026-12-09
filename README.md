<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/logo-dark.png" />
    <img src="data/pymol/icons/logo.png" width="360" alt="pymolish-studio" />
  </picture>
</p>

<h2 align="center">Explore molecules. Create figures.</h2>

<p align="center">
  A free desktop program for looking at proteins, DNA, RNA and small molecules,<br>
  and for turning them into pictures and movies. Menus and buttons first; no programming needed.<br>
  An independent fork of <a href="https://github.com/schrodinger/pymol-open-source">Open-Source PyMOL(TM)</a>
  with a redesigned window and the familiar commands.
</p>

<p align="center">
  <a href="https://github.com/adrian-jasinski/pymolish-studio/releases/latest"><b>Download</b></a> ·
  <a href="docs/install.md">Install</a> ·
  <a href="docs/getting-started.md">First steps</a> ·
  <a href="docs/README.md">Guides</a> ·
  <a href="https://adrian-jasinski.github.io/pymolish-studio/#gallery">Gallery &amp; demos</a>
</p>

<p align="center">
  <a href="docs/getting-started.md"><img src="docs/img/window-look.png" width="900" alt="The pymolish-studio window with hemoglobin drawn as an outlined cartoon in pastel colors"></a>
</p>

<p align="center"><sub>The window a few clicks after downloading a structure (hemoglobin, PDB 4hhb):<br>
<b>Presets ▸ cartoon ▸ contour cartoon</b>, <b>Palette ▸ Pastel</b>, <b>C ▸ by chain</b>, <b>Background ▸ Night</b>.</sub></p>

## A finished look in one click

<table>
  <tr>
    <td width="33%" align="center">
      <a href="docs/appearance.md#recipe-cartoon"><img src="docs/img/gallery/hemoglobin-contour-night.webp" alt="Hemoglobin as a cartoon with outlines, each chain in a pastel color, on a dark blue background"></a><br>
      <b>Drawings with outlines</b><br>
      <sub>Presets ▸ cartoon ▸ contour cartoon</sub>
    </td>
    <td width="33%" align="center">
      <a href="docs/appearance.md#recipe-a-surface-in-a-material"><img src="docs/img/gallery/insulin-balls-in-glass-night.webp" alt="Insulin as balls and sticks inside a glass surface, on a dark blue background"></a><br>
      <b>Atoms inside glass</b><br>
      <sub>Presets ▸ surface ▸ balls in glass</sub>
    </td>
    <td width="33%" align="center">
      <a href="docs/appearance.md#change-the-light-and-the-outline"><img src="docs/img/gallery/nucleosome-neon-glow-night.webp" alt="DNA wrapped around a nucleosome in glowing neon colors, on a dark blue background"></a><br>
      <b>Neon colors that glow</b><br>
      <sub>Palette ▸ Neon, then Presets ▸ light ▸ glow</sub>
    </td>
  </tr>
</table>

<p align="center"><sub>Pictures made by pymolish-studio, all three on Background ▸ Night with the chains colored from the palette.
There are more than 40 presets: <a href="docs/appearance.md">see them all →</a></sub></p>

## What you can do with it

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/ligands.md"><img src="docs/img/ligand-2d-pocket.png" alt="The Ligand 2D panel beside the same binding pocket in 3D"></a><br>
      <a href="docs/ligands.md"><b>See how a drug sits in its protein</b></a><br>
      One menu row jumps to the next ligand and shows its contacts, in 3D and as a 2D diagram.
    </td>
    <td width="50%" valign="top">
      <a href="docs/sequences.md"><img src="docs/img/sequence-fit.png" alt="Aligned sequences linked to three superimposed protein structures"></a><br>
      <a href="docs/sequences.md"><b>Compare related proteins</b></a><br>
      Align their sequences, select residues in the alignment and lay the structures over each other.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/scenes-movies.md"><img src="docs/img/timeline.png" alt="Saved scene thumbnails and a movie timeline with a tour and rotation"></a><br>
      <a href="docs/scenes-movies.md"><b>Make a movie</b></a><br>
      Save views as scenes, put them on a timeline, add a turn and export a video.
    </td>
    <td width="50%" valign="top">
      <a href="docs/properties.md"><img src="docs/img/property-table.png" alt="Molecules in a property table with imported scores and star ratings"></a><br>
      <a href="docs/properties.md"><b>Sort molecules by score</b></a><br>
      Import a spreadsheet, sort the molecules by any column and give stars to your picks.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/editing-analysis.md#prepare-a-structure"><img src="docs/img/tasks-prepare-structure.png" width="300" alt="The Prepare Structure page: what the structure contains, what was found, and what to repair"></a><br>
      <a href="docs/editing-analysis.md#prepare-a-structure"><b>Repair a structure</b></a><br>
      The program lists what is missing or unusual, then adds atoms and hydrogens to a copy.
    </td>
    <td width="50%" valign="top">
      <a href="docs/editing-analysis.md#prepare-ligands"><img src="docs/img/tasks-ligands-result.png" alt="Aspirin in 3D in the window, in a group with ibuprofen and caffeine made from three typed lines"></a><br>
      <a href="docs/editing-analysis.md#prepare-ligands"><b>Turn a list of molecules into 3D</b></a><br>
      Paste names and SMILES, or add an SDF file, and get 3D structures with hydrogens.
    </td>
  </tr>
</table>

Also: [predict a structure](docs/structures.md#predict-a-structure) from its
sequence, type [commands or Python](docs/commands.md) as in PyMOL, or let an
[AI assistant](docs/assistant.md) work in your session. Prediction and the
assistant need extra setup; each guide says what.

## Install

**[Download the newest release](https://github.com/adrian-jasinski/pymolish-studio/releases/latest)**,
under **Assets**. No Python and no administrator password needed.

| Your computer | File to download | Then |
| --- | --- | --- |
| Windows 10/11 | `pymolish-…-Windows-X64-setup.exe` | Double-click it and follow the wizard |
| Ubuntu / Debian | `pymolish-…-amd64.deb` | `sudo apt install ./pymolish-…-amd64.deb` |
| Other Linux | `pymolish-Linux-X64.tar.gz` | Unpack, run `pymolish/pymolish` |
| Mac (Apple chip) | `pymolish-macOS-ARM64.tar.gz` | Unpack, [allow it once](docs/install.md#macos) |

> **The builds are not signed yet**, so Windows and macOS warn at the first
> start. On Windows a blue box says "Windows protected your PC": click
> **More info**, then **Run anyway**. This lets the one file run; nothing is
> switched off.

Step by step for each system, updating, removing and the optional extras:
**[Installation guide](docs/install.md)**. Developers:
[build from source](docs/build.md).

## Your first picture

1. **File > Get PDB…**, type `1oky`, press **Download**. A protein with a
   drug molecule in it appears.
2. **Presets > cartoon > contour cartoon**: the protein becomes a drawing.
3. **Palette** (the painter's palette in the toolbar) **> Pastel** and
   **Background > Night**: the colors of the pictures above.
4. **Draw** (the round shutter) **> Ray (slow) > Save Image to File**: a PNG picture.

The same steps typed into the command line at the bottom of the window
(the background stays as it is):

```
fetch 1oky
preset.from_menu("contour_cartoon", "1oky")
palette pastel, 1
png picture.png, dpi=300, ray=1
```

More examples: [from the first structure to a saved figure](docs/getting-started.md)
in about ten minutes, then [all guides](docs/README.md).

<details>
<summary><b>Coming from PyMOL?</b></summary>

The PyMOL command language, `from pymol import cmd`, and PDB, mmCIF,
SDF/MOL and PSE files remain part of the workflow. The window and tools
have changed; Tk plugins and some legacy features are removed.

[What changed](docs/features.md) ·
[Compatibility & session sharing](docs/reference.md#compatibility-with-pymol) ·
[Measured speedups](docs/benchmark.md)

</details>

## Help & project

[Guides](docs/README.md) · [Reference](docs/reference.md) ·
[Troubleshooting](docs/troubleshooting.md) ·
[Report a bug](https://github.com/adrian-jasinski/pymolish-studio/issues) ·
[Contribute](CONTRIBUTING.md) · [Roadmap](PLAN.md) · [ChangeLog](ChangeLog)

Built in my spare time. [Support the project ☕](https://github.com/sponsors/adrian-jasinski)

## License

pymolish-studio. Based on PyMOL(TM) technology.
pymolish-studio. Contains PyMOL(TM) source code.

Open-Source PyMOL code: [LICENSE](LICENSE), Copyright (C) Schrodinger, LLC.
Added code: [MIT](LICENSE-MIT). Distributions include both licenses.
[License details & third-party components](docs/licenses.md).

> pymolish-studio is an independent fork. It is not a Schrodinger product and
> is not affiliated with or endorsed by Schrodinger, LLC. The official PyMOL
> is at [pymol.org](https://pymol.org).

---

PyMOL is a trademark of Schrodinger, LLC.
