<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/logo-dark.png" />
    <img src="data/pymol/icons/logo.png" width="360" alt="pymolish-studio" />
  </picture>
</p>

<h2 align="center">Explore molecules. Create figures.</h2>

<p align="center">
  A free desktop workspace for proteins, nucleic acids and small molecules.<br>
  An independent fork of <a href="https://github.com/schrodinger/pymol-open-source">Open-Source PyMOL(TM)</a><br>
  with a redesigned interface, visual workflows and familiar commands.
</p>

<p align="center">
  <a href="https://github.com/adrian-jasinski/pymolish-studio/releases/latest"><b>Download</b></a> ·
  <a href="docs/getting-started.md">Get started</a> ·
  <a href="docs/README.md">Documentation</a> ·
  <a href="https://adrian-jasinski.github.io/pymolish-studio/#gallery">Gallery &amp; demos</a>
</p>

<table>
  <tr>
    <td width="33%" align="center">
      <a href="docs/appearance.md#change-the-light-and-the-outline"><img src="docs/img/gallery/hemoglobin-sketch.webp" alt="Hemoglobin rendered as an outlined cartoon on white"></a><br>
      <b>Clear illustrations</b><br>Cartoons &amp; outlines
    </td>
    <td width="33%" align="center">
      <a href="docs/appearance.md#recipe-a-surface-in-a-material"><img src="docs/img/gallery/kinase-frosted-blue.webp" alt="A blue frosted kinase surface with a ligand in its pocket"></a><br>
      <b>Surfaces &amp; pockets</b><br>Glass, frosted &amp; clay
    </td>
    <td width="33%" align="center">
      <a href="docs/appearance.md#change-the-light-and-the-outline"><img src="docs/img/gallery/nucleosome-neon-glow.webp" alt="DNA wrapped around a nucleosome, rendered in neon colors with glow"></a><br>
      <b>Color &amp; light</b><br>Palettes, themes &amp; glow
    </td>
  </tr>
</table>

<p align="center"><sub>Rendered in pymolish-studio. <a href="docs/appearance.md">Explore the presets →</a></sub></p>

## Inside the studio

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/ligands.md"><img src="docs/img/ligand-2d-pocket.png" alt="The Ligand 2D panel beside the same binding pocket in 3D"></a><br>
      <a href="docs/ligands.md"><b>Ligands &amp; contacts</b></a><br>
      Explore a pocket in 3D and its interactions in 2D.
    </td>
    <td width="50%" valign="top">
      <a href="docs/sequences.md"><img src="docs/img/sequence-fit.png" alt="Aligned sequences linked to three superimposed protein structures"></a><br>
      <a href="docs/sequences.md"><b>Sequences &amp; structures</b></a><br>
      Align sequences, select residues and fit structures.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/scenes-movies.md"><img src="docs/img/timeline.png" alt="Saved scene thumbnails and a movie timeline with a tour and rotation"></a><br>
      <a href="docs/scenes-movies.md"><b>Scenes &amp; movies</b></a><br>
      Save views, arrange shots and export an animation.
    </td>
    <td width="50%" valign="top">
      <a href="docs/properties.md"><img src="docs/img/property-table.png" alt="Molecules in a property table with imported scores and star ratings"></a><br>
      <a href="docs/properties.md"><b>Scores &amp; collections</b></a><br>
      Import a spreadsheet, sort molecules and rate your picks.
    </td>
  </tr>
</table>

| Prepare | Predict | Automate |
| --- | --- | --- |
| [Repair a structure](docs/editing-analysis.md#prepare-a-structure) or [build 3D ligands](docs/editing-analysis.md#prepare-ligands) from SMILES/SDF. | [Run a prediction](docs/structures.md#predict-a-structure) and inspect its models and confidence scores. | Use [commands &amp; Python](docs/commands.md), or connect an [AI assistant](docs/assistant.md). |

Sequence alignment needs MAFFT; video export needs ffmpeg. Prediction and
AI need additional setup; each guide lists the requirements.

<details>
<summary><b>Coming from PyMOL?</b></summary>

The PyMOL command language, `from pymol import cmd`, and PDB, mmCIF,
SDF/MOL and PSE files remain part of the workflow. The window and tools
have changed; Tk plugins and some legacy features are removed.

[What changed](docs/features.md) ·
[Compatibility & session sharing](docs/reference.md#compatibility-with-pymol) ·
[Measured speedups](docs/benchmark.md)

</details>

## Try it

**[Download a desktop build](https://github.com/adrian-jasinski/pymolish-studio/releases/latest)** — no Python installation needed.

| Windows x64 | Linux x64 | macOS Apple silicon |
| --- | --- | --- |
| [Installer or portable ZIP](docs/install.md#windows-installer) | Portable bundle; [Debian / Ubuntu .deb](docs/install.md#debian-and-ubuntu) | Download and unpack the bundle |

Open **pymolish-studio** → **File > Get PDB…** → enter **1oky** → **Download**.
Then try **Presets**, or follow [your first structure → saved figure](docs/getting-started.md).

Preview builds are unsigned; Windows and macOS may warn on first start.
Checksums are in `SHA256SUMS` on the release page.

<details>
<summary>Build from source</summary>

```sh
git clone https://github.com/adrian-jasinski/pymolish-studio.git
cd pymolish-studio
./install
```

On Windows, use `.\install.cmd` for the last line. The installer prints
the launch command. [Requirements and options](docs/install.md).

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
