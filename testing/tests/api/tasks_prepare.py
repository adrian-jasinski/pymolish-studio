"""
Structure Preparation (plan 41c): what inspect() finds, and that the
prepared copy keeps ligands, ions and water as they are, takes one coherent
conformer, keeps insertion codes and the chosen pH, downloads nothing and
leaves the source alone, also when it fails or is cancelled.
"""

import json
import os
import threading
from unittest import mock

import pytest
from pymol import CmdException, cmd, testing
from pymol.tasks import prepare

pytest.importorskip("pdbfixer")

# a dipeptide whose ALA has two places for CB, two waters, a sodium ion and
# an ethanol ligand
PDB = """\
ATOM      1  N   ALA A   1       0.000   0.000   0.000  1.00  0.00           N
ATOM      2  CA  ALA A   1       1.458   0.000   0.000  1.00  0.00           C
ATOM      3  C   ALA A   1       2.009   1.420   0.000  1.00  0.00           C
ATOM      4  O   ALA A   1       1.251   2.390   0.000  1.00  0.00           O
ATOM      5  CB AALA A   1       1.988  -0.773  -1.199  0.30  0.00           C
ATOM      6  CB BALA A   1       1.988  -0.773   1.199  0.70  0.00           C
ATOM      7  N   GLY A   2       3.332   1.536   0.000  1.00  0.00           N
ATOM      8  CA  GLY A   2       3.988   2.839   0.000  1.00  0.00           C
ATOM      9  C   GLY A   2       5.504   2.693   0.000  1.00  0.00           C
ATOM     10  O   GLY A   2       6.057   1.593   0.000  1.00  0.00           O
HETATM   11  O   HOH A 101      10.000  10.000  10.000  1.00  0.00           O
HETATM   12  O   HOH A 102      12.000  10.000  10.000  1.00  0.00           O
HETATM   13 NA    NA A 201      15.000  10.000  10.000  1.00  0.00          NA
HETATM   14  C1  EOH A 301      20.000  10.000  10.000  1.00  0.00           C
HETATM   15  C2  EOH A 301      21.500  10.000  10.000  1.00  0.00           C
HETATM   16  O   EOH A 301      22.000  11.300  10.000  1.00  0.00           O
END
"""


def quiet(text):
    pass


def small():
    cmd.read_pdbstr(PDB, "m")
    cmd.valence("2", "m and resn EOH and name C1", "m and resn EOH and name C2")


def test_inspect_real_structure():
    cmd.load(testing.datafile("1oky.pdb.gz"), "m")
    before = cmd.get_pdbstr("m")
    contents, findings, ready = prepare.inspect("m")
    assert ready and cmd.get_pdbstr("m") == before
    texts = [text for text, _ in contents]
    assert texts[:2] == ["Chain A: protein, 282 residues", "Water: 97 molecules"]
    assert "STU A/1368: 35 atoms, kept as it is" in texts
    found = dict(findings)
    assert "LYS A/120 lacks CG, CD, CE, NZ" in found
    assert "SEP A/241 is not a standard residue: replaced by SER when ticked" in found
    assert any(t.startswith("3 residues have alternate conformers") for t in found)
    gap = [t for t in found if "interrupted between 232 and 239" in t]
    assert gap and "6 residues absent by the numbering" in gap[0]
    # every part and finding is a selection inside the object
    for _, selection in contents + findings:
        assert cmd.count_atoms("%%m and (%s)" % selection) > 0
    assert cmd.count_atoms("%%m and (%s)" % dict(contents)[texts[0]]) == 2300


def test_prepare_real_structure():
    cmd.load(testing.datafile("1oky.pdb.gz"), "m")
    before = cmd.get_pdbstr("m")
    report = prepare.prepare("m", say=quiet)
    assert report["result"] == "m_prepared" and cmd.get_pdbstr("m") == before
    assert cmd.get_object_list() == ["m", "m_prepared"]
    assert ("A", "120", "LYS", ["CG", "CD", "CE", "NZ"]) in report["built"]
    assert cmd.count_atoms("m_prepared and resi 120 and name CG+CD+CE+NZ") == 4
    assert report["replaced"] == [("A", "241", "SEP", "SER")]
    assert cmd.count_atoms("m_prepared and resn SEP") == 0
    assert [c[2:] for c in report["conformers"]] == [
        ("145", "A", "AB"),
        ("214", "A", "AB"),
        ("216", "A", "AB"),
    ]
    assert cmd.count_atoms("m_prepared and not alt ''") == 0
    assert cmd.count_atoms("m_prepared and resi 145 and not hydro") == 8  # one LEU
    # the ligand, with as many atoms and no new hydrogens; water with them
    assert cmd.count_atoms("m_prepared and resn STU") == cmd.count_atoms(
        "m and resn STU"
    )
    assert cmd.count_atoms("m_prepared and solvent and hydro") == 2 * 97
    assert ("A", "STU", "1368") in report["kept_as_is"]
    assert report["breaks"] == [("A", "232", "239", 6)]
    text = "\n".join(prepare.summary(report))
    assert "Heavy atoms built (modeled, not measured): LYS A/120 CG CD CE NZ" in text
    assert "no hydrogens added" in text and "No pKa" not in text
    # the break stops the relaxation, and nothing is left behind
    with pytest.raises(CmdException, match="Untick Relax"):
        prepare.prepare("m", relax=True, say=quiet)
    assert cmd.get_object_list() == ["m", "m_prepared"]


def test_contents_conformer_and_bond_orders():
    small()
    report = prepare.prepare("m", say=quiet)
    r = report["result"]
    # water, the ion and the ligand stay unless they are left out
    assert cmd.count_atoms(r + " and solvent and not hydro") == 2
    assert cmd.count_atoms(r + " and resn NA") == 1
    assert cmd.count_atoms(r + " and resn EOH") == 3  # no hydrogens for it
    orders = [b.order for b in cmd.get_model(r + " and resn EOH").bond]
    assert sorted(orders) == [1, 2]
    # the conformer with the higher occupancy, as a whole
    assert report["conformers"] == [("A", "ALA", "1", "B", "AB")]
    assert cmd.get_coords(r + " and resi 1 and name CB")[0][2] == pytest.approx(1.199)
    assert report["built"] == [("A", "2", "GLY", ["OXT"])]
    assert cmd.count_atoms(r + " and polymer and hydro") > 5

    contents, _, _ = prepare.inspect("m")
    parts = dict(contents)
    dry = prepare.prepare(
        "m",
        leave_out=[parts["Water: 2 molecules"], parts["NA A/201: ion, kept as it is"]],
        hydrogens=False,
        name="dry",
        say=quiet,
    )
    assert dry["result"] == "dry" and dry["ph"] is None
    assert cmd.count_atoms("dry and (solvent or resn NA or hydro)") == 0
    assert cmd.count_atoms("dry and resn EOH") == 3


def test_insertion_code_and_ph_through_relaxation():
    cmd.fab("AHA", "p", chain="A")
    cmd.remove("hydro")
    cmd.alter("p and resi 3", "resi='2A'")
    low = prepare.prepare("p", ph=4.0, relax=True, name="low", say=quiet)
    high = prepare.prepare("p", ph=9.0, relax=True, name="high", say=quiet)
    assert low["relaxed"]["after"] < low["relaxed"]["before"]
    assert cmd.count_atoms("low and resn ALA and resi 2A and name CA") == 1
    # histidine keeps both ring hydrogens of pH 4 through the relaxation
    assert cmd.count_atoms("low and resn HIS and name HD1+HE2") == 2
    assert cmd.count_atoms("high and resn HIS and name HD1+HE2") == 1
    # without hydrogens the relaxation stops: none are built for pH 7
    with pytest.raises(CmdException, match="Untick Relax"):
        prepare.prepare("p", hydrogens=False, relax=True, say=quiet)
    assert cmd.get_object_list() == ["p", "low", "high"]


def test_nothing_is_downloaded():
    small()
    cmd.alter("m and resi 1", "resn='DAL'")  # a residue PDBFixer has to look up
    with mock.patch("pdbfixer.pdbfixer.urlopen") as urlopen:
        prepare.inspect("m")
        report = prepare.prepare("m", nonstandard=False, say=quiet)
    assert not urlopen.called
    assert cmd.count_atoms(report["result"] + " and resn DAL and name CA") == 1


def test_source_unchanged_on_failure_and_cancel():
    small()
    before, atoms = cmd.get_pdbstr("m"), cmd.count_atoms("all")
    cancel = threading.Event()
    cancel.set()
    with pytest.raises(CmdException, match="cancelled"):
        prepare.prepare("m", cancel=cancel, say=quiet)
    cmd.alter("m and polymer", "chain='AB'")
    with pytest.raises(CmdException, match="more than one letter"):
        prepare.prepare("m", say=quiet)
    cmd.alter("m and polymer", "chain='A'")
    with pytest.raises(CmdException, match="nothing to repair"):
        prepare.prepare("m", leave_out=["polymer"], say=quiet)
    assert cmd.get_pdbstr("m") == before and cmd.count_atoms("all") == atoms
    assert cmd.get_names("all") == ["m"]


def test_link_to_a_ligand():
    small()
    cmd.bond("m and resi 2 and name O", "m and resn EOH and name C1")
    _, findings, _ = prepare.inspect("m")
    assert any("GLY A/2 O is bonded to EOH A/301 C1" in t for t, _ in findings)
    with pytest.raises(CmdException, match="hydrogens cannot be built"):
        prepare.prepare("m", say=quiet)
    report = prepare.prepare("m", hydrogens=False, say=quiet)
    assert report["links"] == [(("A", "GLY", "2", "O"), ("A", "EOH", "301", "C1"), 1)]
    assert (
        cmd.count_atoms(
            "%s and resn EOH and name C1 and bound_to (resi 2 and name O)"
            % report["result"]
        )
        == 1
    )


def test_run_folder(tmp_path):
    small()
    folder, record = prepare.start(tmp_path, {"obj": "m", "ph": 6.5})
    assert record["status"] == "prepared" and folder.name.endswith("m_prepare")
    record = prepare.run(folder, record, threading.Event())
    saved = json.loads((folder / "run.json").read_text())
    assert saved["status"] == record["status"] == "done"
    assert saved["report"]["ph"] == 6.5 and saved["options"]["obj"] == "m"
    assert "built for pH 6.5" in (folder / "report.txt").read_text()
    assert "_atom_site" in (folder / "m_prepared.cif").read_text()
    assert "Done: m_prepared" in (folder / "log.txt").read_text()

    cancel = threading.Event()
    cancel.set()
    folder, record = prepare.start(tmp_path, {"obj": "m"})
    assert prepare.run(folder, record, cancel)["status"] == "cancelled"
    folder, record = prepare.start(tmp_path, {"obj": "m", "leave_out": ["polymer"]})
    record = prepare.run(folder, record, threading.Event())
    assert record["status"] == "failed" and "nothing to repair" in record["error"]


def test_window(tmp_path, monkeypatch):
    """The Preparation page: parts to keep, findings that select atoms, and
    a run that makes the copy and shows the report on the Runs page."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from pymol.Qt import QtCore, QtWidgets
    from pymol.Qt.utils import loadUi

    QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    import pmg_qt
    from pmg_qt import tasks

    QtCore.QSettings.setPath(
        QtCore.QSettings.Format.NativeFormat,
        QtCore.QSettings.Scope.UserScope,
        str(tmp_path / "settings"),
    )
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("PATH", "")

    class Main:
        def __init__(self):
            self.cmd = cmd

        def load_form(self, name):
            dialog = QtWidgets.QDialog()
            dialog.setAttribute(QtCore.Qt.WidgetAttribute.WA_DontShowOnScreen)
            path = os.path.join(os.path.dirname(pmg_qt.__file__), "forms", name + ".ui")
            form = loadUi(path, dialog)
            form._dialog = dialog
            return form

    class Inline:
        """In place of the worker thread, which cannot call cmd while this
        test's script holds the lock of the API."""

        def __init__(self, job, finishslot):
            self.job, self.finish = job, finishslot

        def __call__(self):
            self.finish((self.job(), None))

        def isRunning(self):
            return False

    monkeypatch.setattr(tasks, "AsyncFunc", Inline)
    window = tasks.TasksWindow(Main())
    form = window.form
    window.show(1)
    assert form.pages.currentWidget() is form.page_prepare
    assert (
        not form.prepare.isEnabled() and "Load a structure" in form.prepareStatus.text()
    )

    small()
    cmd.fragment("ala", "other")
    cmd.remove("m and resi 2 and name O")
    form.inspect.click()
    assert [form.structure.itemText(i) for i in range(2)] == ["m", "other"]
    assert (
        form.prepare.isEnabled() and form.preparedName.placeholderText() == "m_prepared"
    )
    kept = [form.contents.item(i).text() for i in range(form.contents.count())]
    assert kept[0] == "Chain A: protein, 2 residues" and "Water: 2 molecules" in kept
    found = [form.findings.item(i).text() for i in range(form.findings.count())]
    assert "GLY A/2 lacks O, OXT" in found
    form.findings.setCurrentRow(found.index("GLY A/2 lacks O, OXT"))
    assert cmd.count_atoms("sele") == 3 and cmd.get_object_list("sele") == ["m"]

    form.output.setText(str(tmp_path / "runs"))
    form.contents.item(kept.index("Water: 2 molecules")).setCheckState(
        QtCore.Qt.CheckState.Unchecked
    )
    form.ph.setValue(5.0)
    form.prepare.click()
    assert form.pages.currentWidget() is form.page_runs
    run = window.runs[-1]
    assert run["record"]["status"] == "done", run["record"].get("error")
    assert cmd.count_atoms("m_prepared and solvent") == 0
    assert cmd.count_atoms("m_prepared and resi 2 and name O+OXT") == 2
    info = form.runInfo.text()
    assert "m_prepared is the prepared copy of m" in info and "built for pH 5" in info
    assert "Heavy atoms built" in info and form.prepare.isEnabled()
    window.show(1)  # the copy is in the list, the choice is kept
    assert form.structure.currentText() == "m" and form.structure.count() == 3
