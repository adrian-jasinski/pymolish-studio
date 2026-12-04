"""
Structure Preparation (docs/plans/41-tasks.md, 41c): look at a loaded
structure, then make a prepared copy of it. Protein, nucleic acid and water
go through PDBFixer, and through OpenMM for the optional relaxation.
Ligands, ions and everything else are carried over as they are, with their
bond orders. The source object is never changed and nothing is downloaded.
"""

from pathlib import Path

from pymol import CmdException, cmd, computing

from . import _now, new_run, save_record

NAME = "Structure Preparation"
BREAK = 2.0  # Å between C and the next N; a peptide bond is 1.33
LIMITS = (
    "Hydrogens follow the pH by standard rules: no pKa is predicted, no "
    "Asn, Gln or His is flipped, no hydrogen-bond network is optimized.",
    "Absent residues (breaks in a chain) are not built.",
    "This copy is not checked for docking or dynamics.",
)


def _residue(chain, resi):
    """Selection of one residue; a negative number needs a backslash."""
    return 'chain "%s" and resi %s' % (chain, resi.replace("-", "\\-"))


def _label(chain, resn, resi):
    return "%s %s/%s" % (resn, chain or "-", resi)


def _links(obj, state, _self):
    """Bonds between the polymer and anything that is not water, as
    [(polymer atom, other atom, order)], an atom being (chain, resn, resi,
    name)."""
    side = "%%%s and polymer" % obj
    other = "%%%s and not (polymer or solvent)" % obj
    polymer = set()
    _self.iterate_state(
        state,
        "%s and bound_to (%s)" % (side, other),
        "polymer.add(index)",
        space={"polymer": polymer},
    )
    if not polymer:
        return []
    model = _self.get_model(
        "(%s and bound_to (%s)) or (%s and bound_to (%s))" % (side, other, other, side),
        state,
    )
    links = []
    for bond in model.bond:
        a, b = (model.atom[i] for i in bond.index)
        if (a.index in polymer) != (b.index in polymer):
            if b.index in polymer:
                a, b = b, a
            links.append(
                tuple((x.chain, x.resn, x.resi, x.name) for x in (a, b)) + (bond.order,)
            )
    return links


def _breaks(obj, state, _self):
    """Places where a protein chain is interrupted: [(chain, resi before,
    resi after, residues absent by the numbering)]."""
    model = _self.get_model("%%%s and polymer.protein and name C+N" % obj, state)
    residues = {}  # (chain, resi) -> [resv, N, C], in file order
    for atom in model.atom:
        entry = residues.setdefault((atom.chain, atom.resi), [atom.resi_number, 0, 0])
        entry[1 if atom.name == "N" else 2] = entry[1 if atom.name == "N" else 2] or (
            atom.coord
        )
    found = []
    keys = list(residues)
    for before, after in zip(keys, keys[1:]):
        c, n = residues[before][2], residues[after][1]
        if before[0] == after[0] and c and n:
            if sum((p - q) ** 2 for p, q in zip(c, n)) > BREAK**2:
                absent = residues[after][0] - residues[before][0] - 1
                found.append((before[0], before[1], after[1], absent))
    return found


def inspect(obj, state=-1, *, _self=cmd):
    """What a preparation of the object would meet. Returns (contents,
    findings, ready): the parts that can be kept or left out and the
    findings, both as [(text, selection inside the object)], and whether
    the tools for a preparation are installed. Changes nothing."""
    me = "%" + obj

    def count(selection):
        return _self.count_atoms("%s and (%s)" % (me, selection), state=state)

    contents, findings = [], []
    for chain in _self.get_chains(me + " and polymer", state):
        part = 'chain "%s" and polymer' % chain
        contents.append(
            (
                "Chain %s: %s, %d residues"
                % (
                    chain or "-",
                    "protein"
                    if count(part + " and polymer.protein")
                    else "nucleic acid",
                    count(part + " and guide and alt ''+A"),
                ),
                part,
            )
        )
        if len(chain) > 1:
            findings.append(
                (
                    "Chain %s has a name of more than one letter, which the "
                    "repair cannot keep: rename it first (alter)" % chain,
                    part,
                )
            )
    if count("solvent"):
        contents.append(
            ("Water: %d molecules" % count("solvent and not hydro"), "solvent")
        )
    hetero = {}
    _self.iterate_state(
        state,
        me + " and not (polymer or solvent)",
        "hetero.setdefault((chain, resn, resi), []).append(elem)",
        space={"hetero": hetero},
    )
    for (chain, resn, resi), elements in hetero.items():
        heavy = len([e for e in elements if e != "H"])
        contents.append(
            (
                "%s: %s, kept as it is"
                % (
                    _label(chain, resn, resi),
                    "ion" if heavy == 1 else "%d atoms" % heavy,
                ),
                _residue(chain, resi) + " and not (polymer or solvent)",
            )
        )

    alternates = set()
    _self.iterate_state(
        state,
        me + " and not alt ''",
        "alternates.add((chain, resi))",
        space={"alternates": alternates},
    )
    if alternates:
        findings.append(
            (
                "%d residues have alternate conformers: of each, the one with "
                "the highest occupancy is kept" % len(alternates),
                "not alt ''",
            )
        )
    for a, b, _ in _links(obj, state, _self):
        findings.append(
            (
                "%s %s is bonded to %s %s: hydrogens cannot be built with "
                "this link; leave that part out or untick Hydrogens"
                % (_label(*a[:3]), a[3], _label(*b[:3]), b[3]),
                "(%s) or (%s)" % (_residue(a[0], a[2]), _residue(b[0], b[2])),
            )
        )
    for chain, before, after, absent in _breaks(obj, state, _self):
        findings.append(
            (
                "Chain %s is interrupted between %s and %s (%s): not built; "
                "Relax refuses such a chain"
                % (
                    chain or "-",
                    before,
                    after,
                    "%d residues absent by the numbering" % absent
                    if absent > 0
                    else "the numbering does not say how many residues are absent",
                ),
                "(%s) or (%s)" % (_residue(chain, before), _residue(chain, after)),
            )
        )
    hydrogens = count("hydro and (polymer or solvent)")
    if hydrogens:
        findings.append(
            (
                "%d hydrogens on protein and water: built again when "
                "Hydrogens is ticked" % hydrogens,
                "hydro and (polymer or solvent)",
            )
        )
    try:
        _, replaced, built = computing._fix(
            _self.get_pdbstr(me + " and polymer", state), 1, 0, 7, 1, build=False
        )
    except CmdException as error:
        return contents, findings + [(error.message, "")], False
    for chain, resi, old, new in replaced:
        findings.append(
            (
                "%s is not a standard residue: replaced by %s when ticked"
                % (_label(chain, old, resi), new),
                _residue(chain, resi),
            )
        )
    for chain, resi, resn, names in built:
        findings.append(
            (
                "%s lacks %s" % (_label(chain, resn, resi), ", ".join(names)),
                _residue(chain, resi),
            )
        )
    return contents, findings, True


def _one_conformer(obj, _self):
    """Leave one alternate location per residue of the object: the one with
    the highest summed occupancy, the first letter on a tie. Returns
    [(chain, resn, resi, kept, all)]."""
    atoms = []
    _self.iterate(
        "%%%s and not alt ''" % obj,
        "atoms.append((chain, resn, resi, alt, q, index))",
        space={"atoms": atoms},
    )
    occupancy = {}
    for chain, resn, resi, alt, q, _ in atoms:
        alts = occupancy.setdefault((chain, resn, resi), {})
        alts[alt] = alts.get(alt, 0.0) + q
    kept = {
        residue: max(sorted(alts), key=alts.get) for residue, alts in occupancy.items()
    }
    drop = [a[5] for a in atoms if a[3] != kept[a[:3]]]
    if drop:
        _self.select_list("_prepare_drop", obj, drop, mode="index")
        _self.remove("_prepare_drop")
        _self.delete("_prepare_drop")
    _self.alter("%" + obj, "alt=''")
    return [
        (*residue, kept[residue], "".join(sorted(alts)))
        for residue, alts in occupancy.items()
    ]


def prepare(
    obj,
    state=-1,
    leave_out=(),
    missing_atoms=True,
    hydrogens=True,
    ph=7.0,
    nonstandard=True,
    relax=False,
    name="",
    cancel=None,
    say=print,
    *,
    _self=cmd,
):
    """Make the prepared copy of an object as a new object and return the
    report (a dict). `leave_out` are selections inside the object, as
    inspect() gives them. On an error or a cancel no object is left behind."""

    def stage(text):
        if cancel is not None and cancel.is_set():
            raise CmdException("cancelled")
        say(text)

    snapshot = _self.get_unused_name("_prepare_in")
    made = [snapshot]
    polymer = "%%%s and (polymer or solvent)" % snapshot
    carried = "%%%s and not (polymer or solvent)" % snapshot
    try:
        stage("Copying state %s of %s" % ("now shown" if state < 1 else state, obj))
        _self.create(
            snapshot,
            "%%%s and not (%s)"
            % (obj, " or ".join("(%s)" % s for s in leave_out) or "none"),
            state,
            1,
            zoom=0,
        )
        if not _self.count_atoms("%%%s and polymer" % snapshot):
            raise CmdException("no protein or nucleic acid is kept: nothing to repair")
        long = [c for c in _self.get_chains("%" + snapshot) if len(c) > 1]
        if long:
            raise CmdException(
                "chain %s has a name of more than one letter, which the "
                "repair cannot keep: rename it first" % long[0]
            )
        conformers = _one_conformer(snapshot, _self)
        links = _links(snapshot, 1, _self)
        if links and hydrogens:
            a, b, _ = links[0]
            raise CmdException(
                "%s %s is bonded to %s %s: hydrogens cannot be built with "
                "this link. Leave that part out, or untick Hydrogens."
                % (_label(*a[:3]), a[3], _label(*b[:3]), b[3])
            )
        kept_as_is = []
        _self.iterate(
            carried + " and not hydro",
            "kept.append((chain, resn, resi))",
            space={"kept": kept_as_is},
        )
        kept_as_is = list(dict.fromkeys(kept_as_is))
        breaks = _breaks(snapshot, 1, _self)

        stage("Repairing protein and water with PDBFixer")
        text, replaced, built = computing._fix(
            _self.get_pdbstr(polymer + (" and not hydro" if hydrogens else "")),
            missing_atoms,
            hydrogens,
            ph,
            nonstandard,
            download=False,
        )
        fixed = computing._new_object(text, "_prepare_fixed", _self)
        made.append(fixed)
        relaxed = None
        if relax:
            stage("Relaxing protein and water with OpenMM (Amber14, heavy atoms held)")
            try:
                fixed, before, after, rmsd = computing.minimize(
                    "%" + fixed, name="_prepare_relaxed", _rebuild=0, _self=_self
                )
            except CmdException as error:
                raise CmdException(
                    "%s\n Relax needs every hydrogen the force field expects "
                    "and no break in a chain; the hydrogens are not built "
                    "again for another pH. Untick Relax to prepare without it."
                    % error.message
                ) from None
            made.append(fixed)
            relaxed = {"before": before, "after": after, "rmsd": rmsd}

        stage("Putting the prepared copy together")
        result = _self.get_unused_name(name or obj + "_prepared", 0)
        _self.create(result, "%%%s or (%s)" % (fixed, carried), 1, 1, zoom=0)
        for a, b, order in links:  # only without new hydrogens, see above
            _self.bond(
                *(
                    "%%%s and %s and name %s" % (result, _residue(x[0], x[2]), x[3])
                    for x in (a, b)
                ),
                order,
            )
        disulfides = []
        _self.iterate(
            "%%%s and name SG and bound_to name SG" % result,
            "found.append((chain, resn, resi))",
            space={"found": disulfides},
        )
        return {
            "source": obj,
            "state": state,
            "result": result,
            "left_out": list(leave_out),
            "conformers": conformers,
            "replaced": replaced,
            "built": built,
            "ph": float(ph) if hydrogens else None,
            "hydrogens": _self.count_atoms(
                "%%%s and hydro and (polymer or solvent)" % result
            ),
            "kept_as_is": kept_as_is,
            "links": links,
            "disulfides": disulfides,
            "breaks": breaks,
            "relaxed": relaxed,
        }
    finally:
        for temporary in made:
            _self.delete(temporary)


def summary(report):
    """The report as lines for a reader."""
    names = lambda residues: ", ".join(_label(*r[:3]) for r in residues)  # noqa: E731
    lines = [
        "%s is the prepared copy of %s; %s is unchanged."
        % (report["result"], report["source"], report["source"])
    ]
    if report["left_out"]:
        lines.append("Left out: " + "; ".join(report["left_out"]))
    if report["conformers"]:
        lines.append(
            "One conformer kept (highest occupancy): "
            + ", ".join(
                "%s %s of %s" % (_label(*c[:3]), c[3], c[4])
                for c in report["conformers"]
            )
        )
    if report["replaced"]:
        lines.append(
            "Replaced: "
            + ", ".join(
                "%s by %s" % (_label(c, old, i), new)
                for c, i, old, new in report["replaced"]
            )
        )
    if report["built"]:
        lines.append(
            "Heavy atoms built (modeled, not measured): "
            + "; ".join(
                "%s %s" % (_label(c, n, i), " ".join(a))
                for c, i, n, a in report["built"]
            )
        )
    lines.append(
        "Hydrogens on protein and water: %d, built for pH %g"
        % (report["hydrogens"], report["ph"])
        if report["ph"] is not None
        else "Hydrogens were not built: %d on protein and water, as they were"
        % report["hydrogens"]
    )
    if report["disulfides"]:
        lines.append(
            "Cysteines in disulfide bonds, taken from the geometry (review "
            "them): " + names(report["disulfides"])
        )
    if report["kept_as_is"]:
        lines.append(
            "Kept as they were, with their bond orders; no hydrogens added, "
            "not checked, not relaxed: " + names(report["kept_as_is"])
        )
    for a, b, _ in report["links"]:
        lines.append(
            "Bond kept: %s %s to %s %s" % (_label(*a[:3]), a[3], _label(*b[:3]), b[3])
        )
    for chain, before, after, _ in report["breaks"]:
        lines.append(
            "Not built: chain %s between %s and %s" % (chain or "-", before, after)
        )
    relaxed = report["relaxed"]
    if relaxed:
        lines.append(
            "Relaxed, protein and water only (the parts kept as they were "
            "were absent: check their contacts): energy %.0f to %.0f kJ/mol, "
            "heavy atoms moved %.2f Å (RMSD)"
            % (relaxed["before"], relaxed["after"], relaxed["rmsd"])
        )
    return lines + list(LIMITS)


def start(root, options):
    """A new run folder and its record for prepare(**options)."""
    folder = new_run(root, options["obj"] + "_prepare")
    record = {
        "engine": NAME,
        "name": "Prepare " + options["obj"],
        "options": options,
        "status": "prepared",
        "created": _now(),
    }
    save_record(folder, record)
    return folder, record


def run(folder, record, cancel, *, _self=cmd):
    """Prepare (in a worker thread) with the stages in log.txt. Leaves
    run.json, report.txt and the prepared copy as mmCIF in the folder.
    ponytail: Cancel takes effect between the stages, not inside one;
    OpenMM's MinimizationReporter can stop a relaxation if that is too slow."""
    record.update(status="running", started=_now())
    save_record(folder, record)
    with open(Path(folder, "log.txt"), "a") as log:

        def say(text):
            log.write(text + "\n")
            log.flush()

        try:
            report = prepare(**record["options"], cancel=cancel, say=say, _self=_self)
            lines = summary(report)
            Path(folder, "report.txt").write_text("\n".join(lines) + "\n")
            _self.save(
                str(Path(folder, report["result"] + ".cif")), "%" + report["result"]
            )
            record.update(status="done", report=report, summary=lines)
            say("Done: " + report["result"])
        except CmdException as error:
            record.update(
                status="cancelled" if cancel.is_set() else "failed",
                error=error.message,
            )
            say(record["error"])
    record["finished"] = _now()
    save_record(folder, record)
    return record
