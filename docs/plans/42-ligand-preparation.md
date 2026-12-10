# 42 — Tasks: ligand preparation

[Roadmap](../../PLAN.md) · requested **2026-12-02**

**42b shipped 2026-12-07 in 4.104.0.** The user tried 4.103.0 ("the
ligands preparation is working") and asked for the result "as separate
group with separate object for each ligand", not everything in one object
as states. Asked which split: one object per ligand. Built: `load` of the
Tasks window makes a new group, and `ligprep.by_ligand` splits
`ligands.sdf` by its `ligand` field into one object per ligand with a
state per structure; the first ligand is shown and the others are switched
off, because every ligand is built at the same place. The file and the
report are unchanged; Load on the Runs page does the same for an earlier
run. Measured in this run, on this WSL2 machine: 24 ligands with 175
structures (five conformers asked) loaded in 0.007 s as a group and in
0.008 s as one object; the test of the page passes (22 tests in the file),
suite 1295 passed, 222 skipped. Left out: one object per structure, a
choice on the page, a trial by mouse in a visible window, Windows and
macOS. The defaults of question 151 were answered A the same day (as
built).

**42a shipped 2026-12-03 in 4.103.0; the step is finished.** Tasks >
Prepare Ligands... and the page Ligands, `modules/pymol/tasks/ligprep.py`,
22 tests in `testing/tests/api/tasks_ligprep.py`. Measured in this run, on
this WSL2 machine, RDKit 2026.09.2: 24 ligands from aspirin to erythromycin
gave 46 structures in 1.6 s; imatinib (37 heavy atoms) 4 structures in
0.32 s, and 7.4 s with five conformers of each; erythromycin (51 heavy
atoms) 0.29 s and 8.7 s; aspirin 0.01 s. In the window code, run without a
screen and with its real worker thread: the event loop paused 0.35 s at
most during those runs, Cancel took effect 1.0 s after the click, the SDF
file with 204 records loaded in 0.03 s. Checks of the slice table that
pass as tests: SMILES and SDF in, 3D with hydrogens out, salt taken away,
reference charge states at pH 7 and their change with pH and range, a
stated center kept and an open one varied, a bad line, a metal and a
duplicate left out with the rest prepared, cancel, no socket opened, the
page end to end. Built differently from the text below: stereoisomers are
made before the charge states (a protonated nitrogen counted as a stereo
center otherwise); a cation that two tautomers give in two drawings is
written once; the report says that there are more structures than the
limit, not how many; the step for a basic neighbor is 4.4 (the gap in
piperazine), not 4; the table has 27 rows. Left out: everything in the row
"later, on request", a trial by mouse or keyboard in a visible window,
Windows and macOS. The pKa values are still unchecked against a source.

The user asked for "a new Task in Tasks for preparing the ligands like
Schrodinger Maestro LigPrep", with free open source tools or new code, and
named four jobs:

1. **1D/2D to 3D**: 3D coordinates from SMILES, 2D sketches or 3D files.
2. **Protonation and ionization**: charge states for a target pH (the job
   of Epik in Maestro).
3. **Tautomers and stereoisomers**: alternative tautomers, ring
   conformations, stereoisomers when asked for.
4. **Cleanup and filtering**: salts and counterions removed, molecules
   that cannot be prepared left out, clean structures written.

This is the free-ligand half of "ligand ionization/tautomers" in
[41g](41-tasks.md#advanced-preparation-remains-open). The states of a
ligand **inside** a prepared complex stay in 41g.

## Decision 150 — the pH states (answered 2026-12-02: B)

RDKit (extra `chem`, approved 2026-11-14) does every job but the second.
The user was asked which engine gives the charge states:

| Option | What | Answer |
| --- | --- | --- |
| A, recommended | Dimorphite-DL 2.1.0 as a new optional dependency (Apache-2.0, pure Python; with loguru). | no |
| **B** | **Our own short table of common groups with typical pKa values, on RDKit; no new dependency.** | **chosen** |
| C | Gypsum-DL 2.1.0, the whole pipeline (adds scipy, molvs, loguru, dimorphite-dl). | no |
| D | No pH states for now. | no |

Consequence of B, to be said in the window, the report and the docs: the
states come from typical values of a group, not from a pKa predicted for
the molecule. The table is short on purpose and every row can be read.

## Tools looked at

Read from PyPI on 2026-12-02; none was run here. Trying Dimorphite-DL in a
scratch environment was refused by the session's permission check, so its
source and its table were read only.

| Tool | Facts read | Use |
| --- | --- | --- |
| RDKit 2026.09.2 (in `.venv`) | `rdMolStandardize` (cleanup, largest fragment, uncharger, tautomer enumerator with a rule score), `EnumerateStereoisomers`, ETKDGv3, MMFF94 and UFF. | Everything in this step. |
| [Dimorphite-DL](https://pypi.org/project/dimorphite-dl/) 2.1.0 | Apache-2.0; needs loguru and `rdkit<2027`; 4,352 lines with a 585-line table of groups, pKa means and spreads with literature sources. | Not added (decision 150). The better table; the upgrade path if ours proves too rough. |
| [Gypsum-DL](https://pypi.org/project/gypsum-dl/) 2.1.0 | Needs numpy, scipy, rdkit, molvs, loguru, dimorphite-dl. Does the four jobs itself. | Not added: the RDKit calls it wraps are a few lines each here. |
| [molscrub](https://pypi.org/project/molscrub/) 0.3.2 | GPL-3; needs rdkit, rich, numpy, joblib, pandas. | Not added: license and four more packages. |

## What already exists

| Code | Reuse |
| --- | --- |
| `modules/pymol/smiles.py`: `rdkit()`, `_entries` | The lazy RDKit import with its message; the reader of SMILES and CSV files. |
| `modules/pymol/tasks/__init__.py`: `new_run`, `save_record`, `log_tail` | Run folder, `run.json`, log. |
| `modules/pymol/tasks/prepare.py` | The pattern: `start`, `run` in a worker thread, report lines, limits said in every report. |
| `modules/pmg_qt/tasks/`, `forms/tasks.ui` | One more page in the Tasks window; the Runs page, Cancel and the output folder as they are. |
| `cmd.load` of an SDF file | One object with a state per structure, the title of each as the state's title. |

## The preparation, stage by stage

For each ligand, in this order. Nothing is downloaded; the input is not
changed.

| Stage | How | Said in the report |
| --- | --- | --- |
| Read | The box holds one ligand per line: a SMILES and, after a space, a name. **Add File...** appends the molecules of SDF, MOL, MOL2 and SMILES/CSV files as such lines (stereo from wedges or from 3D). | A line RDKit cannot read is left out, with the line. |
| Clean | `rdMolStandardize.Cleanup` (functional groups in one notation). With **largest fragment only**: `LargestFragmentChooser`, organic fragments first. | Each fragment taken away. |
| Filter | Left out: elements outside H B C N O F Si P S Cl Se Br I, a weight above the chosen limit, a molecule already seen (same canonical SMILES after cleaning). | Each ligand left out, with the reason. |
| Charges | **States for the pH**: neutralize (`Uncharger`), then the table below gives the states inside pH ± range, the most populated first. **Neutral**: neutralize only. **As given**: nothing. | The groups found and the state of each, per structure. |
| Tautomers | Optional. The drawn form first, then the forms RDKit's rule score ranks best (ties only). Stereo labels are kept. | That the score is a rule, not an energy. |
| Stereoisomers | Optional. Centers and double bonds without a stated configuration are varied; stated ones are never changed. Without it one isomer is built and the count of open centers is reported. | Which was varied. |
| Limit | At most N structures per ligand (32 by default, as LigPrep), in the order tautomer, charge state, stereoisomer. | How many were cut. |
| 3D | Hydrogens, ETKDGv3 with a fixed seed, MMFF94 (UFF where MMFF94 lacks parameters). With more than one conformer per structure: five times as many are embedded and the lowest in energy are kept. | Energy and force field per structure; structures RDKit could not embed. |
| Write | `ligands.sdf` in the run folder, one record per structure, with the name, the input SMILES, the SMILES of the state, charge, groups, energy. Loaded as one object, one state per structure. | Counts and time. |

### The table of groups

A row is a name, acid or base, a typical pKa and a SMARTS whose first atom
gains or loses the proton. Rows are tried in order; a group belongs to the
first row that matches it. About 25 rows: sulfonic, sulfinic, phosphoric
(first, second and third proton), carboxylic, tetrazole, acyl sulfonamide,
thiophenol, hydroxamic acid, imide, phenol, sulfonamide, thiol; biguanide,
guanidine, amidine, amine next to a carbonyl, morpholine, primary,
secondary and tertiary alkylamine, aniline, 4-aminopyridine,
2-aminopyridine, pyridine, benzimidazole, imidazole.

- A group whose pKa lies inside pH ± range gives both forms; outside it,
  the form that dominates at the pH. The fraction of each state
  (Henderson–Hasselbalch per group, groups taken as independent) orders
  the states; it is not written out as a population.
- Of two basic nitrogens within three bonds, the weaker one counts 4 units
  lower (piperazine, ethylenediamine): a fixed step, not a calculation.
- The pKa values are textbook values written from memory in this run; they
  were **not checked against a source here** and are typical for the
  group, not for the molecule. Substituent effects are absent.

## The window

A page **Ligands** between Preparation and Runs, and **Tasks > Prepare
Ligands...**. Built from `tasks.ui`; every control has a mnemonic.

```text
Ligands   [ one per line: SMILES, then a name          ]
          [ Add File... ]                    3 ligands
Charges   [ States for the pH v ]  pH [7.0]  ± [2.0]
          [x] Tautomers: the drawn form and the forms ranked best
          [x] Stereoisomers: vary what is left unspecified
          [x] Largest fragment only (salts, counterions, solvent)
          At most [32] structures per ligand   Conformers of each [1]
          Leave out above [no limit] Da
Name      [ ligands ]
<status>                                         [ Prepare ]
```

Prepare starts a run on the Runs page (worker thread, Cancel between two
ligands). When it is done the SDF file is loaded as one object.

## Choices made here (question 151)

Built as recommended; each is a small change if another is preferred.

| Choice | Built | Alternatives |
| --- | --- | --- |
| Name (answered **A** on 2026-12-03) | **Prepare Ligands...**, page **Ligands** | Ligand Preparation; LigPrep (a Schrödinger product name: avoided) |
| Result in the session (answered 2026-12-07) | Since 4.104.0 a group with one object per ligand, a state per structure. In 4.103.0: one object, one state per structure | One object per structure; a choice on the page |
| Defaults (answered **A** on 2026-12-07) | pH 7.0 ± 2.0, 32 structures, tautomers and stereoisomers on, one conformer (LigPrep's defaults as remembered, not checked here) | pH 7.4; a narrower range, which gives fewer states |

## Slices

| Slice | Deliverable | Must pass |
| --- | --- | --- |
| **42a** | The page, the menu row, the stages above, run folder and report. | SMILES and SDF in, 3D with hydrogens out; salt removed; charge states of reference molecules at pH 7 (acetic acid, an amine, glycine, a piperazine, imidazole both forms); stated stereo never changed, open stereo varied; a bad line and a metal left out with the reason, the rest prepared; cancel; no network; the window run end to end. |
| **42b** (4.104.0) | The result as a group, one object per ligand. | Group and objects named, states per ligand, only the first shown, a second Load makes a second group. |
| later, on request | A loaded object as input (bond orders from a PDB file are not reliable); SD tags of the input carried over; all stereoisomers including the stated centers; Dimorphite-DL as the table; states of a ligand inside its pocket (41g); a `cmd` command. | — |

Measure: time per ligand for small, drug-size and large molecules, the
pause of the event loop during a run, load time of the result.
