# 41 — Tasks: folding and structure preparation

[Roadmap](../../PLAN.md) · requested and researched **2026-11-30**

**2026-12-07, question 149 answered; nothing built, nothing measured.**
41f is now defined by the user's answer: a search through the web stays
the ColabFold server (in the alignment list since 4.99.0, behind its
consent window); a **local search** is added to that list. Choosing it
asks for the folder of the databases, or shows the command that downloads
them together with the disk space they need (ColabFold's databases are
about 1 TB by its documentation: an estimate, not measured here), and the
folder the user gives is remembered. To settle when it is built: which
program runs the search (`colabfold_search` on MMseqs2 is the candidate)
and where it comes from; MMseqs2 could not be run in the session on
2026-12-02. 41f is the next slice of this step, before 41g.

**2026-12-03, 4.103.0:** the free-ligand half of "ligand
ionization/tautomers" in 41g shipped as its own step,
[42](42-ligand-preparation.md) (Tasks > Prepare Ligands...). The states of
a ligand inside a prepared complex stay in 41g.

**41c shipped 2026-12-02 in 4.102.0; the engines are found and listed
since 4.101.0.** 41c: Tasks > Prepare Structure... and the page
Preparation (inspect, parts to keep, findings, repaired copy, report, run
folder). Measured: 1OKY prepared in 2.4 s in the real window (four lysines
rebuilt, SEP replaced, three alternate conformers, staurosporine kept with
35 atoms), 1RX1 in 0.4 s and 29.9 s with Relax (energy 26,723 to -40,937
kJ/mol, heavy atoms 0.18 Å), inspect 1.0 s for 1AON (59,192 atoms). Checks
of the slice table that pass as tests: missing side chain (1OKY), altloc
by occupancy and insertion code, ligand bond order, water and ion kept by
default, source unchanged on failure and cancel, pH 4 histidine through
the relaxation, no download (PDBFixer's `urlopen` not called). Left out:
per-residue choices of conformer and replacement, suspect geometry, termini
and caps, the original file as provenance (the loaded object is the
source), Cancel inside a stage, Windows and macOS. 4.101.0: Program is a
list of the engines found (installed environment, `PATH`, conda
environments), 17 ms per search here. 41f was not built: no database was
downloaded, as the user asked, and running the downloaded MMseqs2 was
refused by the session's permission check (question 149). Question 148 is
answered A: OpenFold3 is the OpenFold of this plan.

**41b, 41d, 41e shipped 2026-12-01 in 4.100.0.** On the user's request
the folding slices came before 41c: LocalFold in the browser with import
of its Download All zip, ESMFold v1 through transformers, and OpenFold3
0.5.1 in place of the AlphaFold 2 OpenFold (question 148: that one has no
PyPI package and needs a CUDA build). The user asked for engines that
install and run on Python 3.13: `python -m pymol.tasks.install` makes one
venv per engine with pymolish's Python; Boltz 2.2.1 runs there with five
pins moved and gave the same structure as on 3.12. Measured: Boltz,
OpenFold3 and ESMFold against 1UBQ and 1STP (0.42 to 0.89 Å with an
alignment; OpenFold3 without one 4.5 Å), times 40 to 88 s, GPU peaks,
install times, and the Runs page (2.1 s per refresh before, 0.1 ms after
for an 8,211-token PAE). LocalFold ran only in headless Chrome on the CPU.
Left out: 41f (about 1 TB of databases, 203 GB free here), Windows and
macOS engine trials, CPU runs.

**41a shipped 2026-11-30 in 4.99.0.** Tasks menu and button, the Tasks
window with Prediction and Runs, Boltz-2 2.2.1 run from its own
environment. Measured on the RTX 5070 Laptop GPU (8 GB): ubiquitin with
the ColabFold search 72 s, 0.51 Å CA RMSD to 1UBQ; its dimer from the
saved CSV with no network (`unshare -rn`) 67 s; streptavidin with biotin
(`CCD:BTN`) and ethylene glycol (SMILES) 64 s, biotin 0.89 Å from 1STP
after fitting the protein; GPU memory peak 7.6 of 8 GB for the dimer;
Cancel 3.3 s; model files 6.2 GB download. Boltz sent only the protein
sequence to a local fake server. Left out: the entity table (FASTA
records instead), a ligand taken from a loaded object, CPU runs, affinity,
nucleic acids, Windows/macOS trials, startup and event-loop measurements.
Found on the way: Boltz reads every file of its input folder, so the
alignment copies live in `alignments/`; on GPUs of compute capability 8 or
more it needs `--no_kernels` unless cuequivariance is installed.

**The research note, written as a plan at 4.98.2.** No feature, dependency, model download, external
service submission or new repository was created. Research used the current
source tree and the primary sources linked below. No inference, preparation
benchmark, GPU compatibility trial or scientific accuracy comparison was run.
Resource requirements and supported versions must be measured during the
corresponding implementation slice; upstream performance claims are not local
measurements. The research note describes the planning run; decisions below
were accepted afterward, on the same day.

## Answers 2026-11-30 — 143–147 A

The user chose **A for all five choices**:

- **143:** separate directories in this repository; model environments
  outside the application. No companion repository or external plugin.
- **144:** **Structure Preparation**, menu **Prepare Structure...**.
- **145:** Boltz-2, LocalFold, preparation core, then the remaining engines
  and advanced work, in the slice order below.
- **146:** LocalFold in the external browser, with explicit input and result
  transfer first.
- **147:** preparation using the current extras first; choose and validate
  optional PROPKA/PDB2PQR and advanced chemistry tools in later slices.

These decisions settle the plan. 41a shipped in 4.99.0 (note at the top);
no additional dependency of the app is approved or installed.

## Agreed direction

Add **Tasks** to the desktop's main menu and Actions toolbar. Start with
**Predict Structure...** and then **Prepare Structure...**, sharing a small
run/status view. Build the Qt interface here, in its own directory, and run
folding tools in separately installed environments. Start with **Boltz-2**
(the model called “Bolz 2” in the request): it covers both protein complexes
and protein–small-molecule input. Keep **ESMFold**, **OpenFold**, and the
requested **LocalFold** route as explicit milestones.

For preparation, build on the already shipped PDBFixer, OpenMM and RDKit
features. The agreed panel name is **Structure Preparation**. It should
guide review and produce a traceable new structure; a claim of equivalence
to Maestro's entire preparation workflow requires more than adding hydrogens
and minimizing. Advanced chemistry remains named, open work below.

## Requested placement and interaction

The existing main menu is named **Setting** (singular). Insert Tasks after it
and before Scene, without an unrelated rename. “Action menu” is interpreted
as the **Actions toolbar above the viewport**: the place where Presets and
the Palette button already sit, rather than the per-object A menu.

```text
Main menu:        …  Setting  Tasks  Scene  …
Actions toolbar:  …  Presets  [icon] Tasks  [Palette icon]  …

Tasks
  Predict Structure…
  Prepare Structure…
  ──────────────────
  Runs…
```

- Both entry points use the same actions and open the same windows. The
  toolbar button keeps **icon and text**, as requested, and opens the menu.
- Use the existing Lucide icon system; reuse `play` for Tasks initially.
  Labels, accessible names, menu mnemonics and keyboard focus must work
  without relying on the icon. Check the mnemonic for collisions.
- Prefer one modeless Qt window with Prediction, Preparation and Runs pages,
  built from `.ui` forms. An active calculation must not prevent rotating or
  inspecting a structure. Reopening brings the existing window forward.
- Add a workflow's entry when that workflow works. The first slice must
  include a useful prediction, not an empty Tasks framework or disabled menu.
- Backend setup belongs beside the selected backend: executable/environment,
  availability, model files and a link to installation instructions. No new
  global settings maze or automatic installer in the first release.
- Runs shows state, elapsed time, current stage, log, output location, Cancel
  and Load Result. Show an indeterminate indicator unless the backend gives
  actual progress; do not invent a percentage or completion time.
- Future analyses can add ordinary actions here when requested. Do not build
  an arbitrary-command launcher, workflow editor or plugin marketplace.

## What already exists, and the consequences

| Existing code | Reuse and limit |
| --- | --- |
| `modules/pymol/_gui.py`, `modules/pmg_qt/pymol_qt_gui.py` | Main menu data and Qt action wiring. Tasks goes between Setting and Scene. |
| `modules/pmg_qt/action_toolbar.py`, `icons.py` | Presets is directly followed by Palette. Insert one matching menu button there. |
| `modules/pymol/computing.py`: `clean`, `fix_structure`, `minimize` | RDKit MMFF94 ligand cleanup, PDBFixer repair and restrained OpenMM relaxation already work. Preserve their public signatures and behavior unless a separately documented change is approved. |
| `modules/pmg_qt/file_dialogs.py`, `forms/fix_structure.ui` | A repair dialog already exists. Keep its current entry point; reuse its controls or delegate to the new workflow only if behavior remains compatible. |
| `modules/pymol/sequence.py`, `modules/pmg_qt/sequence_panel.py` | FASTA/chain handling, cancellable local MAFFT subprocess, Qt worker/result handling. Reuse the working patterns; MAFFT aligns supplied sequences and does not replace a homology database search for folding MSAs. |
| `modules/chempy/cif.py`, `cmd.get_cifstr`, existing PDB/mmCIF/SDF loaders | Existing parsing and structure IO come first. Do not add a parser merely to read coordinates or a few sequence categories. Test metadata fidelity before choosing a richer parser. |
| `modules/pymol/plugins/`, [plan 4](04-extensibility.md) | Existing plugin discovery and Qt registration suffice if the plugin option is chosen. No second loader. |
| `testing/tests/api/cleanup.py`, `action_toolbar.py`, `menu.py`, sequence tests | Extend connected checks; keep current cleanup and toolbar behavior covered. |

Important boundaries found by reading the current implementation:

- `fix_structure` exports PDB and reads PDB back. Its own docstring says that
  ligand bond orders become single and styling is reset. Loaded objects do
  not retain the full deposited sequence needed to reconstruct missing
  residues. The command deliberately does not build whole missing residues.
- PDBFixer can download ligand CCD definitions from `files.rcsb.org` during
  hydrogen addition. Preparation is therefore **not automatically offline**
  just because the calculation runs on this computer.
- `minimize` uses CPU OpenMM, Amber14, implicit solvent and heavy-atom
  restraints. It rejects unsupported ligands and chain gaps. Its fallback
  can rebuild hydrogens at pH 7: the new workflow must not silently undo a
  chosen pH or histidine state by passing through this fallback.
- `clean` treats an isolated small molecule; it does not optimize a ligand
  inside a protein pocket or supply protein–ligand force-field parameters.
- The existing crystallization-additive list includes sugars and NAD(P).
  Do not use that blanket removal action as an automatic preparation step.

[Plan 13](13-structure-cleanup.md) remains finished for what it shipped.
Step 41 is a richer workflow with additional guarantees, not a correction
that pretends the existing commands never existed.

## Research: folding engines and execution routes

Capabilities below describe upstream documentation, not a tested support
matrix for pymolish. Pin and test the actual upstream revision before
offering an adapter. A tool being free to use does not establish the license
of every checkpoint, database or hosted service it uses.

| Tool | Inputs / alignment | Proposed role and limits |
| --- | --- | --- |
| [Boltz-2](https://github.com/jwohlwend/boltz), [prediction format](https://github.com/jwohlwend/boltz/blob/main/docs/prediction.md) | Proteins, complexes and ligands via SMILES or CCD; upstream also supports nucleic acids. Supplied MSA, explicit remote MSA search, or explicit single-sequence mode. | First local backend. Official code and models are MIT. Protein plus ligand meets the requested scope directly. Start with structure prediction; affinity predictions are a separate, optional follow-up, not a docking or potency guarantee. |
| [ESMFold / fair-esm](https://github.com/Biohub/esm-archive) | Sequence-only folding; no MSA. Chain-separated multimer input exists upstream, but needs a separate validation case. No small-molecule cofolding. | Local protein baseline, monomer and independent batch first; allow complex mode only after testing its limitations. The original repository is archived and its install instructions use Python <=3.9 and an OpenFold/CUDA build, unlike this app's Python >=3.13. Keep an isolated, tested environment; do not substitute ESM3 or ESMFold2 under the ESMFold name. Source is MIT; verify the chosen checkpoint's terms. |
| [OpenFold](https://github.com/aqlaboratory/openfold), [inference](https://openfold.readthedocs.io/en/latest/Inference.html) | AlphaFold2-family monomer/multimer; standard modes require alignments and possibly templates. A distinct SoloSeq mode exists. | Advanced local backend. Requires a pinned environment, checkpoint and documented preset. Precomputed alignments can be a directory with A3M, Stockholm and template-search files, not just an arbitrary A3M. No general ligand cofolding. Code is Apache-2.0; checkpoint terms depend on the selected weights. |
| [LocalFold](https://github.com/sokrypton/localfold), [running it locally](https://github.com/sokrypton/localfold/blob/main/docs/RUNNING.md) | Browser/WebGPU application; documents proteins, complexes, ligands and nucleic acids, uploaded A3M or optional remote search. | Requested local alternative, initially through the external browser and explicit result import. It is a runner/implementation with selectable models, not one model interchangeable with ESMFold. Code is Beerware; model weights have separate licenses. |
| [ColabFold](https://github.com/sokrypton/ColabFold) / [LocalColabFold](https://github.com/YoshitakaMo/localcolabfold) | ColabFold provides MSA search and AlphaFold-family workflows; LocalColabFold installs ColabFold locally. | LocalFold and LocalColabFold are different projects. Use ColabFold's supported search tools for a later local-MSA route; a LocalColabFold prediction adapter is an option, not a substitute for the explicitly requested LocalFold. |

For Boltz, use the documented structured input. Protein MSA files and
multichain pairing must match its schema; its multichain custom-MSA path
uses keyed CSV pairing. Do not treat separately generated chain alignments
as paired by matching row numbers. Single-sequence mode is an explicit
accuracy tradeoff, never a silent recovery when an MSA service fails.

Do not promise a single GPU/OS requirement across engines. Native Boltz,
ESMFold and OpenFold need their own hardware trials; Linux/NVIDIA is the
first proposed native test target. Test Windows through WSL separately
before advertising that route. A macOS Qt client does not imply a backend
works on Apple GPUs. LocalFold needs a working WebGPU browser/device.
CPU fallback is offered only where it actually works, with measured time.

### Lessons from the two PyMOL plugins

[JinyuanSun/PymolFold](https://github.com/JinyuanSun/PymolFold) demonstrates
sequence entry, prediction retrieval and confidence display; its current
README includes hosted ESM/NVIDIA services and a browser UI. It is
[MIT licensed](https://github.com/JinyuanSun/PymolFold/blob/main/LICENSE).
Borrow the short input-to-loaded-result workflow; do not inherit automatic
updates, key handling or hosted inference as defaults.

[colbyford/PyMOLfold](https://github.com/colbyford/PyMOLfold) demonstrates
model-specific controls and explicitly documents dependency conflicts
between model environments. It is
[GPL-3.0 licensed](https://github.com/colbyford/PyMOLfold/blob/main/LICENSE).
Use it as design research; copying its implementation would require a
separate licensing decision. Neither plugin should be installed wholesale
to supply Tasks. The planned native Qt UI and process adapters are small
integration code around the original scientific tools.

## Prediction panel

### Input and model selection

1. Paste plain protein sequence or multi-FASTA, import FASTA, or take a chain
   from a loaded object. Warn that a structure-derived sequence can omit
   unresolved residues; let the user supply the complete biological sequence.
2. For multiple sequences, explicitly choose **one complex** or **independent
   predictions**. FASTA records do not establish interactions by themselves.
   A small entity table holds chain name, sequence and copy count.
3. Add a small molecule by SMILES, CCD identifier, SDF/MOL, or a selected
   ligand. Use existing RDKit only for formats/conversions that need it.
   Preserve stereochemistry, formal charge and bond orders; reject ambiguous
   chemistry instead of guessing from a coordinate-only PDB. Keep the source
   molecule as well as the backend representation. Initial ligand cofolding
   is Boltz; unsupported engines explain why they cannot run that input.
4. Validate alphabet, empty input, duplicate identifiers, copy counts and
   chain-to-MSA mapping. Normalize whitespace, not biological content.
   Unsupported residues or modifications need an explicit correction.
5. Choose engine and its execution environment. Show supported inputs and
   why a backend is unavailable. Separate **not installed**, **missing
   weights**, **unsupported input** and **unsupported hardware**.
6. Choose alignment source below. Keep model defaults initially, with seed
   and output location available for repeatability. Add sampling controls
   only where an adapter supports and tests them.

### MSA choice and network consent

The panel must distinguish **local inference** from **local alignment
generation**. Local inference with a public MSA search still sends sequences
off the machine. ESMFold's no-MSA mode needs no MSA consent dialog.

| Alignment source | Behavior |
| --- | --- |
| **Provide alignment files** — initial default for MSA-based models | Import A3M or the backend's documented alignment bundle. Check query sequence, chain assignment, gaps/insertion conventions and pairing. Preserve files verbatim alongside any explicit conversion. |
| **Search with ColabFold server** | Before submission, show destination, submitted chain sequences and what is sent. Buttons: **Send sequences for MSA**, **Use my MSA**, **Cancel**. Consent is for that run and destination; editing input or changing the destination requires a new review. No prechecked permanent permission. |
| **Generate locally** | Later slice: a separately installed ColabFold/MMseqs2 search environment and user-managed databases. Preflight disk/RAM/database paths and versions. Do not download a database implicitly. |
| **No MSA** | Automatic for ESMFold; selectable only for model/preset combinations that support it. Label reduced-information modes clearly. |

For remote search, send the required protein queries, not ligand files or
the entire molecular project. Follow the server's rules, serialize requests,
and handle queued jobs, rate limits, timeouts and retries without resubmitting
blindly. ColabFold's [public-server guidance](https://github.com/sokrypton/ColabFold#faq)
requires serial queries from one IP; there is no guaranteed public service
capacity. Refusal or failure leaves the local/file alternatives usable.

Record the approved destination, input digest, time and MSA provenance in the
run record. Cancel stops polling and local work; explain that a sequence
already submitted cannot be “unsent.” Downloads of weights, public templates,
CCD definitions and databases are separate network operations, with their
own purpose and size where known. Never silently switch to paid inference.

“Offline” is offered only after required assets are cached and the pinned
adapter passes a network-disabled run. Inspect upstream defaults, including
automatic template/CCD fetches. A process boundary alone is not a network
sandbox; do not describe it as one.

### Results

- Keep the original result directory and load a selected prediction into a
  uniquely named object/group. Avoid overwriting loaded structures or old
  runs; multiple predictions remain distinguishable.
- Show model/checkpoint version, input chains, alignment source, warnings and
  confidence measures actually present. Label predictions as predictions.
  Offer confidence coloring using verified atom/residue mapping.
- Preserve PAE and other confidence files. Display chain-aware PAE where
  supplied; do not manufacture a matrix from scalar confidence. Use native
  Qt/numpy for a basic heat map, not a new plotting dependency.
- Preserve the backend's scale and units, translating only explicitly. Boltz
  documents aggregate pLDDT on a 0–1 scale; other outputs use 0–100. Do not
  equate confidence with experimental B factors or rank different engines
  as if their scores were calibrated against each other.
- A successful exit without a valid structure is a failed run. Missing
  confidence makes that field unavailable, not zero. Partial output remains
  inspectable but is not automatically loaded as a completed prediction.
- Keep original and prepared predictions separate. Relaxation does not make
  the old confidence values a fresh assessment of the modified coordinates.

## LocalFold: a concrete local route

LocalFold's [README](https://github.com/sokrypton/localfold) documents
browser-local inference, optional sequence submission to `api.colabfold.com`,
and a “Download All” archive containing structures, confidence and alignments.
Its [running guide](https://github.com/sokrypton/localfold/blob/main/docs/RUNNING.md)
allows a static local checkout, but calls the Node/library API unstable and
says it lacks a single sequence-to-structure entry point. Do not invent a
`localfold predict` CLI.

Recommended first integration:

1. In Prediction, choose **LocalFold (browser)**. Open its page, or the user's
   locally served pinned checkout, in the system browser. Explain that
   inference runs there and that Tasks cannot control its progress or Cancel.
2. Offer explicit **Copy sequences** / input-file export. Never put sequences
   in URL queries/fragments, browser launch arguments or a tracking link.
   The user pastes/imports the input; native Tasks does not silently submit it.
3. Explain the browser's own MSA choice: uploaded A3M or single-sequence for
   no sequence upload, remote search only after the user's explicit choice
   there. Tasks' consent cannot enforce a third-party page's network behavior.
4. Download the LocalFold result and use **Import Result...** in Prediction.
   Support the documented archive and plain PDB/mmCIF. Validate contents,
   paths and expanded size before extraction; do not execute archive content
   or trust a supplied path outside the chosen output directory.
5. Report the actual model and implementation if exported, otherwise
   “unknown”; record that the calculation was externally run. A downloaded
   file is imported only after the user selects it.

Model weights follow their own terms; LocalFold's
[code license](https://github.com/sokrypton/localfold/blob/main/LICENSE) does
not grant rights to all checkpoints. Its
[AF3 development notes](https://github.com/sokrypton/localfold/blob/main/docs/AF3.md)
also record defects in a Boltz-derived modified-residue path. Browser ports
need their own geometry checks; they are not assumed numerically equivalent
to the original model implementation.

Automated launch/run/import through Node is an alternative after a stable
public API or a narrowly tested upstream bridge exists. It would bring a
Node/WebGPU runtime and platform testing, so it is not a free consequence
of having the website. Do not vendor LocalFold, embed a Qt web view, add a
localhost control server, or merge it into `pymolish-wasm` for this first
desktop workflow. A later browser-product integration is a separate choice.

## Structure Preparation

The inspiration is the review–repair–refine flow described by
[Schrödinger](https://www.schrodinger.com/life-science/learn/white-papers/protein-preparation-workflow/).
Use open tools and our own Qt interface. Do not depend on Maestro, Prime,
Epik, Glide, commercial APIs or commercial force fields. No paid tool is
required by this plan.

### Proposed workflow

| Stage | User sees and chooses | Result / boundary |
| --- | --- | --- |
| **Inspect** | Loaded object and state, or original PDB/mmCIF; chain/assembly choice; alternate conformers, missing atoms/residues, covalent connections, waters, ligands, ions, termini and suspect geometry. | A selectable findings table tied to atoms/residues. Distinguish a sequence gap from an unknown sequence. Do not infer the biological assembly by deleting duplicate chains. |
| **Choose contents** | Keep/remove individual chains, waters and heterogens; review nonstandard-residue replacements and alternate conformers. | Preserve ligands, metals, cofactors and waters by default. A proposed cleanup lists every removal/replacement before applying it to a copy. Pick coherent residue conformers, not independently highest-occupancy atoms that form an impossible mixture. |
| **Repair** | Restore supported missing heavy atoms, terminal oxygen and hydrogens at the chosen pH. Review residue substitutions and disulfide candidates. | PDBFixer/OpenMM first. Existing connectivity is evidence; distance alone is not permission to create a disulfide or metal bond. Record built atoms and unresolved sites. |
| **Review chemistry** | Per-residue protonation choices, ligand chemistry, termini/caps, Asn/Gln/His ambiguities, water roles and metal coordination. | Basic hydrogen assignment first; advanced pKa, flip and hydrogen-network work is a later explicit slice, with candidates/reasons visible. Unresolved chemistry is flagged, not “fixed” by changing names. |
| **Relax and validate** | Optional restrained minimization; selected supported components, force field, retained protonation and limitations. | OpenMM on supported systems. Compare energy, displacement and geometry; preserve unsupported components and state what was excluded. Protein-only relaxation is not minimization of the complete binding site. |
| **Create prepared copy** | Before/after changes and unresolved findings, result name and output folder. | New `<object>_prepared` object (unused name), machine-readable run report and readable summary. Original object and input file remain intact. |

The initial usable slice includes inspection, content review, heavy-atom
repair, basic pH-dependent hydrogens, optional supported-protein relaxation
and a report. Basic hydrogen assignment must not be labelled “PROPKA” or
“hydrogen-bond network optimization.” Unsupported advanced steps stay visible
in the report; a staged first release does not close the whole preparation
request.

### Chemistry and metadata that must survive

- Work from a snapshot of one explicitly selected state. Capture object and
  residue mapping so edits, renames or deletion during a run cannot redirect
  the result onto a different structure.
- Keep the original input file, when provided, as provenance. Read deposited
  sequence/connection categories from it for gap work; generated PDB or
  coordinate-only mmCIF is not a substitute. Validate that file and current
  object still correspond before using its metadata.
- Preserve chain identifiers, insertion codes, residue IDs, alternate-location
  decisions, formal charges, bond orders and covalent links. Use mmCIF when
  PDB cannot represent the data; never truncate identifiers silently. Check
  PDBFixer's `pdbxfile` path and the existing CIF parser before adding a parser.
- Do not send ligands through the current PDB-only repair round trip. Preserve
  their topology and coordinates separately and merge only with an explicit
  atom mapping. Covalent ligands, metal sites and ambiguous mappings block
  that split until a supported treatment exists. SDF/MOL retains ligand
  chemistry where a coordinate file does not.
- Use the existing preparation libraries through a small shared calculation
  helper if needed. Reuse science code, not the lossy round trip or pH fallback.
  Do not duplicate the algorithms into the GUI. Existing `cmd.*` behavior
  changes, if unavoidable, need their own tests and ChangeLog explanation.
- Honour the chosen protonation throughout relaxation. If the force field
  cannot represent it, stop and explain; never rebuild at a different pH as
  an invisible fallback. Do not minimize unsupported components by silently
  dropping atoms, neutralizing charges or severing connections.
- A workflow which repairs a protein while preserving its ligand must say
  whether that ligand was validated, protonated or parameterized. “Preserved”
  and “prepared” are different states.
- With network access disabled, unresolved CCD data stays unresolved. When
  needed, show the requested public component identifiers and destination
  before a CCD download; no structure upload is necessary for that lookup.
- Never present every output as ready for docking or MD. Export coordinates
  plus limitations; downstream force-field topology/parameter files require
  the relevant additional workflow.

### Free tools reviewed

| Candidate | Evidence / license | Decision for this plan |
| --- | --- | --- |
| [PDBFixer](https://github.com/openmm/pdbfixer), [license](https://github.com/openmm/pdbfixer/blob/master/LICENSE) | MIT-style license; missing atoms/hydrogens, residue replacement and missing-loop construction. Already an approved dependency. | Primary repair engine. Gap reconstruction needs source sequence metadata and explicit user selection; built loops are modeled coordinates, not recovered experimental observations. |
| OpenMM and RDKit already in `fix` / `chem` | Existing supported CPU relaxation and small-molecule chemistry. | Reuse current dependencies. RDKit is not by itself a reliable pH-state predictor or a protein–ligand parameterization solution. |
| [PDBe mmcif-validator](https://github.com/PDBeurope/mmcif-validator) | README declares MIT; standalone stdlib Python validator with dictionary, relationships and JSON findings. | Best optional candidate for file/dictionary validation. Test its CLI, packaged license and offline dictionary cache first. Valid mmCIF is not proof of correct protonation, geometry or MD readiness. No VS Code dependency needed. |
| [mmcif-tools](https://github.com/matteo-cagiada/mmcif-tools), [license](https://github.com/matteo-cagiada/mmcif-tools/blob/main/LICENSE) | Apache-2.0; stdlib command-line selection, metadata editing, conversion and checks; currently a pre-release. | Useful reference/optional file utility. Do not add its many commands as a parallel implementation of existing selectors. Consider only for demonstrated metadata operations this tree cannot preserve. |
| [PDBeCIF](https://github.com/PDBeurope/pdbecif), [license](https://github.com/PDBeurope/pdbecif/blob/master/LICENSE) | Apache-2.0; general CIF reading/writing and a separate fast parsing path. | Parser fallback if native parsing fails a concrete preservation requirement. Not a repair engine; do not install alongside other parsers without a measured need. |
| [pdb-tools](https://github.com/haddocking/pdb-tools) | Apache-2.0; dependency-free PDB manipulation; conversion retains PDB size constraints. | Reference for small file operations. Existing selectors and IO cover the first workflow. It does not build chemically accurate missing structure. |
| [pdb2cif](https://github.com/elija-feigl/pdb2cif) | GPL-3.0; PDB-to-mmCIF converter aimed at particular simulation/DNA-design outputs. | No addition: existing PDB/mmCIF IO covers our need. It is not general chemical preparation. |
| [PDBrestore registry](https://bio.tools/pdbrestore), [authors' paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12076534/), [ORAC](https://www1.chim.unifi.it/orac/) | Free web workflow and ORAC-distributed command-line wrapper; paper reports GPL v1 for the suite and a one-protein-chain/one-ligand workflow. The registry page did not expose substantive tool details here. | Reference for review/reporting and a potential advanced external tool. Do not adopt the larger simulation stack or upload structures by default. Inspect the actual distribution/dependency licenses before an integration. |
| [PRAS / protein-science.com](https://www.protein-science.com/), [local source](https://github.com/osita-sunday-nnyigide/Pras_Server) | README declares MIT and local Python/C++ routes for repair, hydrogens and structural analysis. | Evaluate as an alternative only if it solves a demonstrated PDBFixer gap. Its documented histidine fraction option is not per-site pKa prediction. No web submission by default and no second repair stack initially. |
| [PROPKA](https://github.com/jensengroup/propka), [license](https://github.com/jensengroup/propka/blob/master/LICENSE) | Local structure-based pKa prediction; LGPL-2.1 license text. | Candidate for the advanced protonation slice. Report pKa and uncertainty; a pKa calculation alone does not optimize an entire hydrogen-bond network. New optional integration needs the dependency decision. |
| [PDB2PQR](https://pdb2pqr.readthedocs.io/en/latest/), [license](https://github.com/Electrostatics/pdb2pqr/blob/main/LICENSE.md) | BSD-style project license; protonation, hydrogen-bond treatment and charge/radius assignment for electrostatics. | Evaluate with PROPKA before inventing an optimizer. Validate atom mapping, supported residues and chosen force-field states; PQR parameters are not automatically an OpenMM/MD parameter set. |

Do not implement new folding networks, pKa predictors, loop-modeling engines
or force fields. New code should join established tools, validate interfaces,
and present reviewable choices. A new scientific algorithm needs a separate
research/validation proposal if these candidates cannot satisfy a requirement.

### Advanced preparation remains open

| Follow-up | Research/implementation gate | Acceptance evidence |
| --- | --- | --- |
| Missing residues and termini/caps | Match original SEQRES/mmCIF sequence to the selected construct; distinguish internal gaps from intentionally truncated termini. Test PDBFixer's modeled loops and supported ACE/NME-style caps. Require selection of each modeled region. | Correct residue mapping and retained experimental atoms; report modeled regions and geometry failures. Long/unsupported loops remain unresolved, with no arbitrary length guarantee. |
| Site-specific protonation and H-bond refinement | Evaluate local PROPKA plus PDB2PQR on retained ligands, histidines, Asn/Gln flips and waters. Preserve user overrides into the force-field representation. | Known histidine/disulfide examples, explicit flip choices, before/after contacts and no pH reset. A fallback must name the checks it cannot perform. |
| Ligand ionization/tautomers | Research free local state enumeration/ranking, stereochemistry retention and reference cases. Avoid claiming that RDKit tautomer canonicalization predicts the populated state at pH. | Chemically valid, reviewable alternatives with unchanged stereochemistry unless explicitly changed. Any package/data addition is proposed before installation. |
| Metal/cofactor and covalent-ligand preparation | Detect coordination and retained links; establish supported parameter/template paths before editing or minimization. | Preserve topology; unsupported metal/ligand states are blocked or kept untouched with an explicit report. No distance-only bond/charge assignment. |
| Whole-complex minimization | Evaluate open parameterization tools only when the ligand/cofactor gates are met; current OpenMM alone does not supply all parameters. | Parameter coverage of every atom, retained connectivity/protonation, documented force fields and geometry checks. No commercial backend required. |

These follow-ups can ship separately. They remain in step 41 until delivered
or the user explicitly narrows the scope; “core preparation shipped” does not
mean “PrepWizard parity achieved.”

## Code ownership and isolation

### Decision 143 A — separate directories in this repository

Option A is accepted. B and C remain below as the alternatives considered.

| Option | Organization | Tradeoff |
| --- | --- | --- |
| **A — separate directories here (recommended)** | Built-in Qt UI and thin adapters in this repository; model programs, weights and databases installed outside the app. | One UI release/test path, easiest reuse of cleanup and menus, no mandatory ML imports. A directory isolates responsibilities; a separate process/environment isolates dependencies. |
| **B — separate companion repository** | Keep native menu/window integration here; put model adapters and environment recipes in a new `pymolish-tasks` repository, called through files and subprocesses. | Independent backend releases; adds version compatibility, packaging and another install. Prefer if independent ownership/releases or use by another application is already a requirement. |
| **C — separately installed plugin** | Built-in Tasks entry/registration hook here; workflows in a plugin using the existing loader. | Optional UI distribution, but more install/discovery friction and frozen-bundle constraints. Heavy libraries still need external environments; being a plugin does not solve binary/Python conflicts. |

For A, proposed destinations are created only as needed:

```text
modules/pmg_qt/tasks/        window, prediction/preparation pages, Qt actions
modules/pmg_qt/forms/        task forms (existing packaging location)
modules/pymol/tasks/         input validation, backend calls, result/report IO
testing/tests/api/          task checks beside existing cleanup/menu tests
```

The headless logic must not import Qt or ML libraries at startup. Use direct
functions and ordinary data; one small adapter per real engine. No abstract
backend class, registration DSL, remote daemon, database or public plugin SDK
before concrete consumers require one. Extract shared process/run handling
when a second workflow needs it, not an entire job framework upfront.

Use stdlib `subprocess` from the existing Qt worker pattern, or Qt's existing
process facilities if they simplify that particular GUI operation. Model
packages stay in their own environments; call an explicit executable with an
argument list. Never evaluate a command embedded in an imported job, use a
shell string assembled from sequence text, or install ML packages into the
frozen app's interpreter. Keep the ordinary application install at its
current dependencies and approved extras.

Run directories hold input snapshots, options, engine/version/checkpoint,
seed, alignment/template provenance, consent, status, logs and output files.
Use a small JSON record and normal files; keep secrets out. Preserve any
sequence-bearing logs locally, and do not include them automatically in bug
reports. An input digest identifies a run; it does not anonymize its contents.
Private backend serialization belongs in its adapter environment; do not add
PyYAML to the main app merely to produce Boltz input.

Initial execution is one active local compute task with independent batch
members run serially. Stop cancels pending members and terminates the process
tree where supported. An in-process native preparation operation can only
stop at safe stage boundaries; the UI must say so and never forcibly kill a
Python thread. Closed windows do not lose the running task. On app exit,
offer to wait or cancel; abrupt interruption records an interrupted run,
never success. Resume uses supported backend artifacts, not blind replay or
automatic network consent. There is no cluster scheduler in this scope.

Input snapshots are taken through safe app APIs; workers own detached data.
Load/publish completed results through the established GUI-thread path, after
validating output and source mapping. Undo removes newly imported/prepared
objects, not the retained run artifacts. PSE stores structures normally;
external job folders are not silently embedded or executed on session load.

If a new standalone worker is needed for a backend without a usable CLI,
keep it beside that adapter and run it with the chosen backend Python.
Document its narrowly supported input/output, version and errors. The
existence of such a worker is not a reason to split the entire application.

## Delivery slices and checks

Accepted order (145 A) follows the request's folding-first emphasis. No numeric
release versions or time estimates are reserved. Each usable UI/behavior
slice moves `4.X.Y` to the next `4.(X+1).0`, updates ChangeLog and user docs,
and finishes with the required separate plan-upkeep commit. This planning
commit takes no version and no ChangeLog entry.

| Slice | Deliverable | Must pass before calling it shipped |
| --- | --- | --- |
| **41a — Tasks + Boltz-2** | Both menu entry points, native Prediction/Runs pages, isolated local Boltz execution, single/multiple protein and ligand inputs, supplied MSA and reviewed remote-MSA choice, result/confidence loading. | Real monomer, complex and protein–ligand examples; supplied-MSA run with network disabled; denied consent sends nothing; approved consent submits only documented queries. Clean failure/cancel and missing-backend paths. No empty shell release. |
| **41b — LocalFold** | Browser-local route, local-checkout instructions, explicit input transfer and result archive import. | Run in an actual WebGPU browser; import a real result with chain/confidence mapping. Verify no sequence in launch URL; damaged/unsafe archive refusal. Record tested browser/device/model. |
| **41c — preparation core** | Inspection, content review, supported repair/hydrogens, optional relaxation and new-object report using current extras. | Missing side-chain fixture; altloc and insertion-code mapping; ligand bond-order preservation; waters/metals retained by default; source unchanged on failure/cancel; chosen pH preserved through relaxation. Offline CCD behavior tested. |
| **41d — ESMFold** | Isolated sequence-only backend, monomer and independent batch; complex mode only with an explicit support test. | Real no-MSA fold in a pinned environment, confidence mapping, no network after asset preparation, unsupported ligand refusal and documented hardware/time. Archive/install compatibility is a gate, not assumed solved. |
| **41e — OpenFold** | Advanced local monomer/multimer with documented checkpoint/preset and precomputed alignment/template inputs. | Real examples matching the chosen presets; detect malformed or mismatched alignment bundles, missing databases/checkpoints and unsupported ligands. SoloSeq is a separately named preset if validated. |
| **41f — local MSA** | ColabFold/MMseqs2 search using user-managed local databases; feed supported backend alignment formats. | No network during search, correct query/chain mapping, paired-complex test, measured disk/RAM/time and cancellation. Aligning only user input with MAFFT does not satisfy this slice. |
| **41g — advanced preparation** | The named gap/cap, protonation/network, ligand-state, metal/cofactor and full-complex follow-ups above, one usable part per release. Optional dictionary validation if chosen. | Separate dependency choices and scientific fixtures for each part. Keep unresolved parts open; do not make one broad “complete” claim from a passing protein-only example. |

Before each backend slice, record the exact version/commit, environment and
weight provenance, inspect its defaults/network calls, and run its native
example outside pymolish. Then integrate that proven invocation. Backend
environment recipes pin the tested versions; they are separate from the
app's runtime dependency floors. Install/download approval is requested only
when those concrete additions are ready, per AGENTS.md.

Meaningful automated checks should cover the boundaries:

- Menu order and identical actions; Tasks icon/text; keyboard access, theme,
  scaling and toolbar overflow on a narrow window.
- FASTA complex/batch semantics, malformed sequences, duplicate chains,
  chemically invalid ligands, MSA query mismatch and pairing conventions.
- No network or subprocess on merely opening a panel. Refusing/revoking MSA
  consent before submission yields no request, including retries; changed
  sequences/destination cannot reuse old consent. Use a local fake endpoint
  in CI, never real confidential data or the public MSA service.
- Real subprocess fixtures for failure, malformed/missing output, cancellation
  of descendants, spaces in paths, interrupted runs and safe result loading.
  Imported JSON/archives cannot cause command execution or path traversal.
- Confidence scale/chain mapping, multichain PAE shape and unavailable scores;
  source preservation, bond orders, altlocs, chain IDs, pH and unsupported
  preparation topology. Check actual atom/coordinate outcomes.
- Core startup/tests with model tools absent; relevant optional chemistry
  tests with current extras. Normal CI uses small fixtures, not GPU weights
  or full sequence databases. Real engine trials are recorded separately.

Measure startup before/after, bundle size, GUI event-loop responsiveness,
cancel latency, runtime, peak RAM/VRAM and output size on the actual hardware
for each supported route. Report warm versus cold asset setup separately.
For preparation, report atom changes, unresolved sites, energy and heavy-atom
displacement; for folding, include geometry/chain checks, not only process
exit or a confidence number. Scientific plausibility is not established by
one passing fixture. Cross-platform support is only claimed after trials.

## Choices considered — all answered A

The alternatives below preserve the planning discussion. The user answered
**143–147 A on 2026-11-30**; none is waiting for an answer. Decisions are also
recorded in PLAN-ANSWERS.md. 41a shipped in 4.99.0; 41b–g remain open, order 7 in PLAN.md.

| No. | Choice | Options |
| --- | --- | --- |
| **143** | Code ownership | **A recommended:** separate directories here, model environments outside. **B:** companion `pymolish-tasks` repository with native UI here. **C:** external plugin through the existing loader. |
| **144** | Preparation name | **A recommended:** **Structure Preparation** (menu **Prepare Structure...**). **B:** **Protein Prep** (narrower name). **C:** **Structure Clinic** (more distinctive, less literal). |
| **145** | First useful delivery | **A recommended:** Boltz-2, LocalFold, preparation core, then the remaining engine/advanced slices. **B:** preparation core first, then folding. All requested backends remain in the plan. |
| **146** | LocalFold integration | **A recommended:** external browser + explicit input/result transfer first. **B:** require an automated Node/API integration before shipping LocalFold; wait for/prove the upstream interface and accept its extra runtime work. |
| **147** | Preparation depth and new tools | **A recommended:** ship current-extra preparation first, then choose/test optional PROPKA/PDB2PQR and advanced chemistry tools per follow-up. **B:** hold the preparation release until the advanced workflow has passed its research and validation gates. Neither option approves installing a new dependency now. |

The accepted choices do not approve additional dependencies. Future docking,
MD setup, distributed jobs,
paid model hosting, model training and rewriting scientific engines are
outside this request. The researched alternatives remain available if the
initial integrations fail a concrete requirement.
