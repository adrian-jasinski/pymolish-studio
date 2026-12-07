"""
Ligand Preparation (docs/plans/42-ligand-preparation.md): from SMILES to
clean 3D structures with hydrogens. Per ligand: cleanup, largest fragment,
filters, charge states for a pH, tautomers, stereoisomers, 3D coordinates.
All of it is RDKit (extra "chem"), but the charge states: those come from
the short table RULES below. Nothing is downloaded and no cmd call is made
here, so a worker thread can run it.
"""

import functools
import itertools
import math
import re
import time
from pathlib import Path

from pymol import CmdException
from pymol.smiles import _entries, rdkit

from . import _now, new_run, save_record

NAME = "Ligand Preparation"
OUTPUT = "ligands.sdf"
ELEMENTS = {"H", "B", "C", "N", "O", "F", "Si", "P", "S", "Cl", "Se", "Br", "I"}
SEED = 42  # the same input gives the same coordinates
NEIGHBOR = 4.4  # pKa units a basic nitrogen loses next to a stronger one
OPEN = 6  # groups that give both forms, per molecule
STATES = 16  # charge states per tautomer
LIMITS = (
    "Charge states come from a short table of typical pKa values of common "
    "groups, not from a pKa predicted for the molecule: review them.",
    "Tautomers are the drawn form and the forms a rule score of RDKit ranks "
    "best; the score is not an energy.",
    "3D structures are built in vacuum (ETKDG, then MMFF94 or UFF), not in "
    "a pocket, and are not checked for docking or dynamics.",
)

# an alkylamine: carbon neighbors only, all of them saturated, none of them
# carrying a heteroatom
AMINE = "+0;!$(N~[!#6]);!$(N-[#6;!X4]);!$(N[CX4][F,Cl,Br,O,S])"
# a pyridine-like nitrogen in a ring with no second nitrogen
AZINE = "nX2+0;r6;!$(n:n);!$(n:c:n);!$(n1ccncc1)"
# an =N that can take a proton: no heteroatom, acyl or cyano group on it
IMINE = "NX2+0;!$(N-[!#6]);!$(N-[#6]=[O,S]);!$(N-C#N)"

# (group, acid or base, typical pKa, SMARTS). The first atom of the SMARTS
# loses (acid) or gains (base) the proton. Rows are tried in order and a
# group belongs to the first row that matches it. Several pKa values are
# for the first, second... proton on one center (the second atom).
# shortcut: typical values of a group, written from memory and not checked
# against a source, with no substituent effects; replace the table by
# Dimorphite-DL (plan 42, decision 150) when states must be better.
RULES = (
    ("sulfonic acid", "acid", (-1.0,), "[OX2H1+0][SX4](=O)=O"),
    ("sulfinic acid", "acid", (2.0,), "[OX2H1+0][SX3]=O"),
    ("phosphoric acid", "acid", (2.0, 6.5, 12.3), "[OX2H1+0][PX4]=O"),
    ("carboxylic acid", "acid", (4.2,), "[OX2H1+0][CX3]=O"),
    ("tetrazole", "acid", (4.9,), "[nX3H1+0;$(n1nnnc1),$(n1nncn1)]"),
    ("acyl sulfonamide", "acid", (5.0,), "[NX3H1+0]([CX3]=[OX1])[SX4](=O)=O"),
    ("thiophenol", "acid", (6.6,), "[SX2H1+0]c"),
    ("hydroxamic acid", "acid", (9.0,), "[OX2H1+0][NX3][CX3]=O"),
    ("imide", "acid", (9.5,), "[#7X3H1+0]([#6X3]=[OX1])[#6X3]=[OX1]"),
    ("phenol", "acid", (10.0,), "[OX2H1+0]c"),
    ("sulfonamide", "acid", (10.1,), "[NX3;H1,H2;+0][SX4](=O)=O"),
    ("thiol", "acid", (10.5,), "[SX2H1+0][CX4]"),
    ("biguanide", "base", (11.5,), "[NX2+0]=[CX3]([NX3])[NX3][CX3]([NX3])=[NX2]"),
    ("guanidine", "base", (12.5,), "[%s]=[CX3]([NX3])[NX3]" % IMINE),
    (
        "amidine",
        "base",
        (11.6,),
        "[%s]=[CX3;!$(C[O,S])][NX3;!$(N-[!#6]);!$(N-[#6]=[O,S])]" % IMINE,
    ),
    (
        "amine next to a carbonyl",
        "base",
        (7.8,),
        "[NX3%s][CX4][CX3](=O)[OX2H0,NX3]" % AMINE,
    ),
    ("morpholine", "base", (8.4,), "[NX3H1+0]1[CX4][CX4][OX2][CX4][CX4]1"),
    (
        "N-alkylmorpholine",
        "base",
        (7.4,),
        "[NX3H0+0;!$(N-[#6;!X4])]1[CX4][CX4][OX2][CX4][CX4]1",
    ),
    ("primary amine", "base", (10.6,), "[NX3H2%s]" % AMINE),
    ("secondary amine", "base", (11.0,), "[NX3H1%s]" % AMINE),
    ("tertiary amine", "base", (9.8,), "[NX3H0%s]" % AMINE),
    (
        "aniline",
        "base",
        (4.6,),
        "[NX3+0;$(N-c);!$(N~[!#6]);!$(N-[#6;!X4;!a]);!$(N-c:n);!$(N-c1ccncc1)]",
    ),
    ("4-aminopyridine", "base", (9.2,), "[nX2+0;r6;$(n1ccc([NX3])cc1)]"),
    (
        "2-aminopyridine",
        "base",
        (6.9,),
        "[%s;$(n:c[NX3;!$(N-[#6]=[O,S])])]" % AZINE,
    ),
    ("pyridine", "base", (5.2,), "[%s]" % AZINE),
    ("benzimidazole", "base", (5.5,), "[nX2+0]1c[nX3]c2ccccc21"),
    ("imidazole", "base", (7.0,), "[nX2+0]1c[nX3][cR1][cR1]1"),
)


@functools.lru_cache(None)
def _pattern(smarts):
    return rdkit()[0].MolFromSmarts(smarts)


def sites(mol):
    """The groups of a neutral molecule that take or give a proton:
    [(atom index, group, "acid" or "base", pKa)]."""
    claimed, centers, found = set(), {}, []
    for group, kind, pkas, smarts in RULES:
        for match in mol.GetSubstructMatches(_pattern(smarts)):
            if match[0] in claimed:
                continue
            claimed.update(match)
            center = (group, match[min(1, len(match) - 1)])
            nth = centers[center] = centers.get(center, -1) + 1
            found.append([match[0], group, kind, pkas[min(nth, len(pkas) - 1)]])
    # shortcut: the second proton on two basic nitrogens within three bonds
    # (piperazine, ethylenediamine) costs a fixed step, not a calculation
    distance = rdkit()[0].GetDistanceMatrix(mol)
    stronger = []
    for site in sorted((s for s in found if s[2] == "base"), key=lambda s: -s[3]):
        if any(distance[site[0]][other] <= 3 for other in stronger):
            site[3] -= NEIGHBOR
        stronger.append(site[0])
    return [tuple(site) for site in found]


def states(found, ph, window, limit=STATES):
    """The charge states inside pH ± window, the most populated first, each
    as the sites that are charged. A group whose pKa is inside the window
    gives both forms; outside it, the form that dominates at the pH."""
    fixed, both = [], []
    for site in found:
        sign = 1 if site[2] == "acid" else -1
        charged = 1 / (1 + 10 ** (sign * (site[3] - ph)))  # Henderson-Hasselbalch
        if abs(site[3] - ph) <= window:
            both.append((site, charged))
        elif charged > 0.5:
            fixed.append(site)
    # shortcut: 2**n states for n such groups; beyond OPEN of them the ones
    # farthest from the pH take their dominant form
    both.sort(key=lambda entry: abs(entry[0][3] - ph))
    fixed += [site for site, charged in both[OPEN:] if charged > 0.5]
    both = both[:OPEN]
    ranked = []
    # on a tie the state with fewer charges comes first
    for flags in itertools.product((False, True), repeat=len(both)):
        fraction = math.prod(c if on else 1 - c for (_, c), on in zip(both, flags))
        ranked.append((fraction, fixed + [s for (s, _), on in zip(both, flags) if on]))
    ranked.sort(key=lambda entry: -entry[0])
    return [charged for _, charged in ranked[:limit]]


def charge(mol, charged):
    """A copy of a neutral molecule with these sites charged."""
    Chem, _ = rdkit()
    mol = Chem.RWMol(mol)
    for index, _, kind, _ in charged:
        atom = mol.GetAtomWithIdx(index)
        step = -1 if kind == "acid" else 1
        hydrogens = atom.GetTotalNumHs() + step
        atom.SetFormalCharge(step)
        atom.SetNoImplicit(True)
        atom.SetNumExplicitHs(hydrogens)
    Chem.SanitizeMol(mol)
    return mol.GetMol()


def _groups(found, charged):
    """The state of every group, for a reader."""
    on = {site[0] for site in charged}
    return "; ".join(
        "%s (pKa about %g) %s"
        % (
            group,
            pka,
            "neutral"
            if index not in on
            else "deprotonated"
            if kind == "acid"
            else "protonated",
        )
        for index, group, kind, pka in found
    )


def _enumerator():
    """RDKit's tautomer enumerator, set to keep the stereo labels."""
    from rdkit.Chem.MolStandardize import rdMolStandardize

    enumerator = rdMolStandardize.TautomerEnumerator()
    enumerator.SetMaxTautomers(64)
    enumerator.SetRemoveSp3Stereo(False)
    enumerator.SetRemoveBondStereo(False)
    return enumerator


def tautomers(mol, limit):
    """The drawn form, then the forms RDKit's score ranks best (ties only)."""
    Chem, _ = rdkit()
    enumerator = _enumerator()
    forms = [(enumerator.ScoreTautomer(f), f) for f in enumerator.Enumerate(mol)]
    best = max((score for score, _ in forms), default=0)
    kept = {Chem.MolToSmiles(mol): mol}
    for score, form in forms:
        if score == best:
            kept.setdefault(Chem.MolToSmiles(form), form)
    return list(kept.values())[:limit]


def stereoisomers(mol, limit):
    """The molecule with every center and double bond that has no stated
    configuration varied; stated ones are never changed."""
    from rdkit.Chem.EnumerateStereoisomers import (
        EnumerateStereoisomers,
        StereoEnumerationOptions,
    )

    options = StereoEnumerationOptions(
        onlyUnassigned=True, maxIsomers=limit, unique=True, tryEmbedding=False
    )
    return list(EnumerateStereoisomers(mol, options=options))


def embed(mol, conformers):
    """3D coordinates with hydrogens, minimized: (molecule, [(energy in
    kcal/mol, conformer id)] with the lowest first, force field), or None
    if RDKit cannot place the atoms. For more than one conformer five times
    as many are tried."""
    Chem, AllChem = rdkit()
    mol = Chem.AddHs(mol)
    params = AllChem.ETKDGv3()
    params.randomSeed = SEED
    params.pruneRmsThresh = 0.5
    tries = 1 if conformers == 1 else 5 * conformers
    ids = list(AllChem.EmbedMultipleConfs(mol, tries, params))
    if not ids:  # macrocycles and strained rings need random start coordinates
        params.useRandomCoords = True
        ids = list(AllChem.EmbedMultipleConfs(mol, tries, params))
    if not ids:
        return None
    if AllChem.MMFFHasAllMoleculeParams(mol):
        field, done = "MMFF94", AllChem.MMFFOptimizeMoleculeConfs(mol, maxIters=500)
    else:
        field, done = "UFF", AllChem.UFFOptimizeMoleculeConfs(mol, maxIters=500)
    ranked = sorted(zip((energy for _, energy in done), ids))
    return mol, ranked[:conformers], field


def read_text(text):
    """(SMILES, name) of each line "SMILES [name]"; empty lines and lines
    that start with # are skipped."""
    rows = []
    for line in text.splitlines():
        parts = line.split(None, 1)
        if parts and not parts[0].startswith("#"):
            rows.append((parts[0], parts[1].strip() if len(parts) > 1 else ""))
    return rows


def read_file(path):
    """(SMILES, name) of every molecule of an SDF, MOL or MOL2 file, with
    the stereochemistry of its wedges or 3D coordinates, or of every line
    of a SMILES or CSV file. A molecule RDKit cannot read is ("", name)."""
    Chem, _ = rdkit()
    suffix = Path(path).suffix.lower()
    if suffix in (".sdf", ".sd", ".mol"):
        mols = list(Chem.SDMolSupplier(str(path)))
    elif suffix == ".mol2":
        blocks = Path(path).read_text(errors="replace").split("@<TRIPOS>MOLECULE")
        mols = [Chem.MolFromMol2Block("@<TRIPOS>MOLECULE" + b) for b in blocks[1:]]
    else:
        return _entries(str(path))
    if not mols:
        raise CmdException("no molecule in %s" % path)
    return [
        (Chem.MolToSmiles(m), m.GetProp("_Name").strip()) if m else ("", "unreadable")
        for m in mols
    ]


def _hydrogens(mol):
    """Where the hydrogens of a molecule are, as a text that does not depend
    on where its charges and double bonds are drawn."""
    Chem, _ = rdkit()
    mol = Chem.RWMol(mol)
    for atom in mol.GetAtoms():
        atom.SetIsotope(atom.GetTotalNumHs())  # always written, unlike [NH2]
        atom.SetNumExplicitHs(0)
        atom.SetNoImplicit(True)
        atom.SetFormalCharge(0)
        atom.SetIsAromatic(False)
    for bond in mol.GetBonds():
        bond.SetBondType(Chem.BondType.SINGLE)
        bond.SetIsAromatic(False)
    return Chem.MolToSmiles(mol)


def _variants(mol, charges, ph, ph_range, tautomer, stereo, limit):
    """The structures of one cleaned ligand, as [(molecule, groups text)],
    and whether there are more than the limit."""
    Chem, _ = rdkit()
    forms = tautomers(mol, limit) if tautomer else [mol]
    found = {}
    for form in forms:
        groups = sites(form) if charges == "ph" else []
        # stereo before the charges: a protonated nitrogen is no stereo center
        isomers = stereoisomers(form, limit + 1) if stereo else [form]
        # two tautomers can give one cation, drawn in two ways: the same
        # species has the same parent and the same hydrogens
        parents = [
            Chem.MolToSmiles(_enumerator().Canonicalize(i) if len(forms) > 1 else i)
            for i in isomers
        ]
        # of every stereoisomer the most populated state first
        for state in states(groups, ph, ph_range) if charges == "ph" else [[]]:
            for isomer, parent in zip(isomers, parents):
                structure = charge(isomer, state)
                found.setdefault(
                    (parent, _hydrogens(structure)),
                    (structure, _groups(groups, state)),
                )
    return list(found.values())[:limit], len(found) > limit


def prepare_ligands(
    entries,
    output,
    charges="ph",
    ph=7.0,
    ph_range=2.0,
    tautomer=True,
    stereo=True,
    desalt=True,
    limit=32,
    conformers=1,
    max_weight=0.0,
    cancel=None,
    say=print,
):
    """Prepare the ligands `entries`, [(SMILES, name)], into the SDF file
    `output` and return the report (a dict). `charges` is "ph" (the states
    inside ph ± ph_range), "neutral" or "given"; `max_weight` 0 is no limit.
    A ligand that cannot be prepared is left out with its reason."""
    Chem, _ = rdkit()
    from rdkit.Chem import Descriptors
    from rdkit.Chem.MolStandardize import rdMolStandardize

    if charges not in ("ph", "neutral", "given"):
        raise CmdException("charges is ph, neutral or given, not '%s'" % charges)
    if not entries:
        raise CmdException("no ligand: give one SMILES per line")
    largest = rdMolStandardize.LargestFragmentChooser(preferOrganic=True)
    uncharger = rdMolStandardize.Uncharger(force=True)
    started = time.monotonic()
    skipped, notes, seen, prepared, written = [], [], {}, 0, 0
    writer = Chem.SDWriter(str(output))
    try:
        for row, (smiles, name) in enumerate(entries, 1):
            if cancel is not None and cancel.is_set():
                raise CmdException("cancelled")
            name = name or "lig%d" % row
            mol = Chem.MolFromSmiles(smiles) if smiles else None
            if mol is None or not mol.GetNumAtoms():
                skipped.append((name, "RDKit cannot read '%s'" % smiles))
                continue
            try:
                mol = rdMolStandardize.Cleanup(mol)
                if desalt:
                    whole, mol = mol, largest.choose(mol)
                    gone = Chem.MolToSmiles(whole).split(".")
                    for part in Chem.MolToSmiles(mol).split("."):
                        if part in gone:
                            gone.remove(part)
                    if gone:
                        notes.append((name, "taken away: " + " ".join(gone)))
                if charges != "given":
                    mol = uncharger.uncharge(mol)
                other = {a.GetSymbol() for a in mol.GetAtoms()} - ELEMENTS
                weight = Descriptors.MolWt(mol)
                key = Chem.MolToSmiles(mol)
                if other:
                    reason = "contains " + ", ".join(sorted(other))
                elif max_weight and weight > max_weight:
                    reason = "weight %.0f Da is above %g" % (weight, max_weight)
                elif key in seen:
                    reason = "the same molecule as " + seen[key]
                else:
                    reason = ""
                    structures, more = _variants(
                        mol, charges, ph, ph_range, tautomer, stereo, limit
                    )
            except Exception as error:  # RDKit raises its own types
                reason = "RDKit: %s" % str(error).strip().splitlines()[-1]
            if reason:
                skipped.append((name, reason))
                continue
            seen[key] = name
            if more:
                notes.append((name, "more than the %d structures kept" % limit))
            records = []  # one per conformer of each structure
            for structure, groups in structures:
                if cancel is not None and cancel.is_set():
                    raise CmdException("cancelled")
                try:
                    built = embed(structure, conformers)
                except Exception:  # one odd structure must not end the run
                    built = None
                if built is not None:
                    records += [(structure, groups, built, pick) for pick in built[1]]
            if not records:
                skipped.append((name, "RDKit could not build 3D coordinates"))
                continue
            count = len({id(record[0]) for record in records})
            if count < len(structures):
                notes.append(
                    (name, "%d structures without 3D" % (len(structures) - count))
                )
            for nth, (structure, groups, built, pick) in enumerate(records, 1):
                shaped, _, field = built
                shaped.SetProp(
                    "_Name", name if len(records) == 1 else "%s_%d" % (name, nth)
                )
                shaped.SetProp("ligand", name)
                shaped.SetProp("input_smiles", smiles)
                shaped.SetProp("smiles", Chem.MolToSmiles(structure))
                shaped.SetIntProp("charge", Chem.GetFormalCharge(structure))
                shaped.SetProp("groups", groups)
                shaped.SetProp("energy_kcal_mol", "%.2f" % pick[0])
                shaped.SetProp("force_field", field)
                writer.write(shaped, confId=pick[1])
            written += len(records)
            if not stereo and len(stereoisomers(mol, 2)) > 1:
                notes.append((name, "stereo left open in the input: one isomer built"))
            prepared += 1
            say(
                "%d/%d %s: %d structure%s"
                % (row, len(entries), name, len(records), "s" * (len(records) > 1))
            )
    finally:
        writer.close()
    return {
        "ligands": len(entries),
        "prepared": prepared,
        "structures": written,
        "skipped": skipped,
        "notes": notes,
        "seconds": round(time.monotonic() - started, 1),
    }


def by_ligand(text):
    """The records of the SDF text that prepare() wrote, per ligand in the
    order of the file: [(ligand, its records)]."""
    found = {}
    for record in text.split("$$$$\n"):
        if record.strip():
            tag = re.search(r"^> *<ligand>.*\n(.*)$", record, re.M)
            name = tag.group(1) if tag else record.split("\n", 1)[0]
            found.setdefault(name.strip(), []).append(record + "$$$$\n")
    return [(name, "".join(records)) for name, records in found.items()]


def summary(report, options, most=None):
    """The report as lines for a reader; with `most`, no more rows than
    that about single ligands."""
    charges = options.get("charges", "ph")
    lines = [
        "%d of %d ligands prepared: %d structures in %s, %.1f s."
        % (
            report["prepared"],
            report["ligands"],
            report["structures"],
            OUTPUT,
            report["seconds"],
        ),
        "Charges: "
        + (
            "states for pH %g ± %g"
            % (options.get("ph", 7.0), options.get("ph_range", 2.0))
            if charges == "ph"
            else "neutral"
            if charges == "neutral"
            else "as given"
        ),
    ]
    rows = ["Left out: %s (%s)" % tuple(row) for row in report["skipped"]]
    rows += ["%s: %s" % tuple(row) for row in report["notes"]]
    if most is not None and len(rows) > most:
        rows[most:] = ["and %d more rows in report.txt" % (len(rows) - most)]
    return lines + rows + list(LIMITS)


def start(root, text, options):
    """A new run folder with the ligands as input.smi, and its record for
    prepare_ligands(**options)."""
    entries = read_text(text)
    if not entries:
        raise CmdException("no ligand: give one SMILES per line")
    rdkit()
    folder = new_run(root, options.get("name") or "ligands")
    Path(folder, "input.smi").write_text(
        "".join(("%s %s" % entry).strip() + "\n" for entry in entries),
        encoding="utf-8",
    )
    record = {
        "engine": NAME,
        "name": "Prepare %d ligand%s" % (len(entries), "s" * (len(entries) > 1)),
        "options": options,
        "status": "prepared",
        "created": _now(),
    }
    save_record(folder, record)
    return folder, record


def run(folder, record, cancel):
    """Prepare (in a worker thread) with one line per ligand in log.txt.
    Leaves run.json, report.txt and ligands.sdf in the folder. Cancel takes
    effect between two structures; what was written until then stays."""
    record.update(status="running", started=_now())
    save_record(folder, record)
    options = {k: v for k, v in record["options"].items() if k != "name"}
    with open(Path(folder, "log.txt"), "a", encoding="utf-8") as log:

        def say(text):
            log.write(text + "\n")
            log.flush()

        try:
            report = prepare_ligands(
                read_text(Path(folder, "input.smi").read_text(encoding="utf-8")),
                Path(folder, OUTPUT),
                **options,
                cancel=cancel,
                say=say,
            )
            if not report["structures"]:
                raise CmdException(
                    "no ligand could be prepared: "
                    + "; ".join("%s (%s)" % row for row in report["skipped"][:5])
                )
            Path(folder, "report.txt").write_text(
                "\n".join(summary(report, options)) + "\n", encoding="utf-8"
            )
            record.update(
                status="done", report=report, summary=summary(report, options, 12)
            )
            say("Done: %d structures" % report["structures"])
        except CmdException as error:
            record.update(
                status="cancelled" if cancel.is_set() else "failed",
                error=error.message,
            )
            say(record["error"])
    record["finished"] = _now()
    save_record(folder, record)
    return record
