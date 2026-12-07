"""
Ligand Preparation (plan 42a): the charge states the table of groups gives,
tautomers and stereoisomers (a stated configuration is never changed), 3D
structures with hydrogens in an SDF file, ligands left out with a reason,
the run folder, and the Ligands page of the Tasks window.
"""

import json
import os
import threading
from unittest import mock

import pytest
from pymol import CmdException, cmd
from pymol.tasks import ligprep

pytest.importorskip("rdkit")
from rdkit import Chem  # noqa: E402
from rdkit.Chem.MolStandardize import rdMolStandardize  # noqa: E402


def quiet(text):
    pass


def charged(smiles, ph=7.0, window=0.0):
    """The SMILES of the charge states of a molecule, the first first."""
    mol = rdMolStandardize.Uncharger(force=True).uncharge(Chem.MolFromSmiles(smiles))
    found = ligprep.sites(mol)
    return [
        Chem.MolToSmiles(ligprep.charge(mol, state))
        for state in ligprep.states(found, ph, window)
    ]


def records(path):
    return list(Chem.SDMolSupplier(str(path), removeHs=False))


@pytest.mark.parametrize(
    "smiles, expected",
    [
        ("CC(=O)O", "CC(=O)[O-]"),
        ("CCN", "CC[NH3+]"),
        ("NCC(=O)O", "[NH3+]CC(=O)[O-]"),
        ("CN1CCNCC1", "CN1CC[NH2+]CC1"),  # one proton on a piperazine
        ("COP(=O)(O)O", "COP(=O)([O-])[O-]"),
        ("Oc1ccccc1", "Oc1ccccc1"),
        ("c1ccncc1", "c1ccncc1"),
        ("Cc1nnn[nH]1", "Cc1nnn[n-]1"),
        ("CN(C)C(=N)NC(N)=N", "CN(C)C(=[NH2+])NC(=N)N"),  # metformin, one proton
        ("CC(N)=O", "CC(N)=O"),  # an amide is no base
        ("C[N+](C)(C)CC(=O)[O-]", "C[N+](C)(C)CC(=O)[O-]"),
        ("O=[N+]([O-])c1ccccc1", "O=[N+]([O-])c1ccccc1"),
    ],
)
def test_state_at_ph_7(smiles, expected):
    assert charged(smiles) == [expected]


def test_states_follow_ph_and_window():
    assert charged("CC(=O)O", ph=2.0) == ["CC(=O)O"]
    assert charged("Oc1ccccc1", ph=12.5) == ["[O-]c1ccccc1"]
    assert charged("CCN", ph=13.0) == ["CCN"]
    # a group near the pH gives both forms, the more populated first
    assert charged("c1ccncc1", window=2.0) == ["c1ccncc1", "c1cc[nH+]cc1"]
    assert charged("COP(=O)(O)O", window=2.0) == [
        "COP(=O)([O-])[O-]",
        "COP(=O)([O-])O",
    ]
    both = charged("c1cnc[nH]1", window=1.0)
    assert sorted(both) == ["c1c[nH+]c[nH]1", "c1c[nH]cn1"]
    # never more states than the limit, however many groups
    spermine = "NCCCNCCCCNCCCN"
    assert len(charged(spermine, ph=10.5, window=3.0)) <= ligprep.STATES


def test_every_rule_reads():
    for group, kind, pkas, smarts in ligprep.RULES:
        assert Chem.MolFromSmarts(smarts) is not None, group
        assert kind in ("acid", "base") and pkas


def test_prepare(tmp_path):
    out = tmp_path / "out.sdf"
    entries = [
        ("CC(=O)[O-].[Na+]", "acetate"),
        ("not_a_smiles", "bad"),
        ("c1ccccc1[Fe]", "iron"),
        ("CC(=O)O", "again"),
        ("CC(C)Cc1ccc(cc1)[C@@H](C)C(=O)O", ""),
    ]
    with mock.patch("socket.socket", side_effect=AssertionError("network")):
        report = ligprep.prepare_ligands(entries, out, say=quiet)
    assert report["ligands"] == 5 and report["prepared"] == 2
    assert dict(report["skipped"]) == {
        "bad": "RDKit cannot read 'not_a_smiles'",
        "iron": "contains Fe",
        "again": "the same molecule as acetate",
    }
    assert ("acetate", "taken away: [Na+]") in report["notes"]
    mols = records(out)
    assert [m.GetProp("_Name") for m in mols] == ["acetate", "lig5"]
    acetate, ibuprofen = mols
    assert (
        acetate.GetProp("smiles") == "CC(=O)[O-]" and acetate.GetIntProp("charge") == -1
    )
    assert "carboxylic acid (pKa about 4.2) deprotonated" in acetate.GetProp("groups")
    assert acetate.GetProp("input_smiles") == "CC(=O)[O-].[Na+]"
    assert ibuprofen.GetProp("force_field") == "MMFF94"
    # 3D, with every hydrogen: C13H17O2 anion
    assert ibuprofen.GetNumAtoms() == 32 and ibuprofen.GetConformer().Is3D()
    spread = [max(c) - min(c) for c in zip(*ibuprofen.GetConformer().GetPositions())]
    assert min(spread) > 1.0
    lines = ligprep.summary(report, {})
    assert lines[0].startswith("2 of 5 ligands prepared: 2 structures")
    assert "Left out: iron (contains Fe)" in lines and lines[-1] == ligprep.LIMITS[-1]
    assert len(ligprep.summary(report, {}, most=1)) == len(lines) - 2


def test_charges_neutral_and_given(tmp_path):
    out = tmp_path / "out.sdf"
    ligprep.prepare_ligands([("CC(=O)[O-]", "a")], out, charges="neutral", say=quiet)
    assert records(out)[0].GetProp("smiles") == "CC(=O)O"
    ligprep.prepare_ligands([("CC(=O)[O-]", "a")], out, charges="given", say=quiet)
    assert records(out)[0].GetProp("smiles") == "CC(=O)[O-]"
    ligprep.prepare_ligands([("CC[NH3+]", "a")], out, ph=13, ph_range=0, say=quiet)
    assert records(out)[0].GetProp("smiles") == "CCN"
    with pytest.raises(CmdException):
        ligprep.prepare_ligands([("CC", "a")], out, charges="all", say=quiet)
    with pytest.raises(CmdException):
        ligprep.prepare_ligands([], out, say=quiet)


def test_stereo(tmp_path):
    out = tmp_path / "out.sdf"
    # a stated center stays, also in the coordinates
    ligprep.prepare_ligands([("C[C@H](N)C(=O)O", "ala")], out, say=quiet)
    (ala,) = records(out)
    Chem.AssignStereochemistryFrom3D(ala)
    assert Chem.FindMolChiralCenters(ala) == Chem.FindMolChiralCenters(
        Chem.MolFromSmiles("C[C@H](N)C(=O)O")
    )
    # one stated, one open: the open one is varied, the stated one is not
    ligprep.prepare_ligands([("C[C@H](O)C(N)C(=O)O", "thr")], out, say=quiet)
    found = {m.GetProp("smiles") for m in records(out)}
    assert found == {
        "C[C@H](O)[C@H]([NH3+])C(=O)[O-]",
        "C[C@H](O)[C@@H]([NH3+])C(=O)[O-]",
    }
    # a protonated nitrogen is not varied as a center
    ligprep.prepare_ligands([("CN1CCN(CC)CC1", "pip")], out, say=quiet)
    found = [m.GetProp("smiles") for m in records(out)]
    assert len(found) == 2 and found[1] == "CC[NH+]1CC[NH+](C)CC1"
    assert "@" not in "".join(found)
    # without stereoisomers: one isomer, and the report says so
    report = ligprep.prepare_ligands(
        [("CC=CC(C)O", "open")], out, stereo=False, say=quiet
    )
    assert len(records(out)) == 1
    assert report["notes"] == [
        ("open", "stereo left open in the input: one isomer built")
    ]
    ligprep.prepare_ligands([("CC=CC(C)O", "open")], out, say=quiet)
    assert len(records(out)) == 4


def test_tautomers(tmp_path):
    out = tmp_path / "out.sdf"
    one = [("Oc1ccccn1", "hp")]
    ligprep.prepare_ligands(one, out, ph_range=0, say=quiet)
    assert [m.GetProp("smiles") for m in records(out)] == ["Oc1ccccn1", "O=c1cccc[nH]1"]
    ligprep.prepare_ligands(one, out, ph_range=0, tautomer=False, say=quiet)
    assert [m.GetProp("smiles") for m in records(out)] == ["Oc1ccccn1"]
    # an amide stays an amide: the imidic acid ranks lower
    ligprep.prepare_ligands([("CC(=O)Nc1ccccc1", "a")], out, say=quiet)
    assert [m.GetProp("smiles") for m in records(out)] == ["CC(=O)Nc1ccccc1"]
    # two tautomers, one cation: it is written once
    ligprep.prepare_ligands([("NCCc1c[nH]cn1", "histamine")], out, say=quiet)
    found = [m.GetProp("smiles") for m in records(out)]
    assert sorted(found) == [
        "[NH3+]CCc1c[nH]c[nH+]1",
        "[NH3+]CCc1c[nH]cn1",
        "[NH3+]CCc1cnc[nH]1",
    ]
    assert [m.GetProp("_Name") for m in records(out)][0] == "histamine_1"


def test_limits(tmp_path):
    out = tmp_path / "out.sdf"
    open_centers = [("CC(O)C(N)C(O)C(C)Cl", "many")]
    report = ligprep.prepare_ligands(open_centers, out, limit=3, say=quiet)
    assert len(records(out)) == 3
    assert report["notes"] == [("many", "more than the 3 structures kept")]
    first = out.read_text()
    ligprep.prepare_ligands(open_centers, out, limit=3, say=quiet)
    assert out.read_text() == first  # the same three again
    report = ligprep.prepare_ligands(
        [("OC1CCC(C)CC1", "ring"), ("c1ccc2ccccc2c1", "big")],
        out,
        stereo=False,
        conformers=3,
        max_weight=120,
        say=quiet,
    )
    assert report["skipped"] == [("big", "weight 128 Da is above 120")]
    energies = [float(m.GetProp("energy_kcal_mol")) for m in records(out)]
    assert len(energies) == 3 and energies == sorted(energies)
    # the same input gives the same file
    first = out.read_text()
    ligprep.prepare_ligands(
        [("OC1CCC(C)CC1", "ring")], out, stereo=False, conformers=3, say=quiet
    )
    assert out.read_text() == first


def test_read(tmp_path):
    assert ligprep.read_text("CCO ethanol\n\n# a comment\nCC\nCCN my amine \n") == [
        ("CCO", "ethanol"),
        ("CC", ""),
        ("CCN", "my amine"),
    ]
    sdf = tmp_path / "two.sdf"
    writer = Chem.SDWriter(str(sdf))
    for smiles, name in (("C[C@H](N)C(=O)O", "ala"), ("CCO", "ethanol")):
        mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
        from rdkit.Chem import AllChem

        AllChem.EmbedMolecule(mol, randomSeed=1)
        mol.SetProp("_Name", name)
        writer.write(mol)
    writer.close()
    assert ligprep.read_file(sdf) == [("C[C@H](N)C(=O)O", "ala"), ("CCO", "ethanol")]
    smi = tmp_path / "list.smi"
    smi.write_text("smiles,name\nCCO,ethanol\nc1ccccc1,benzene\n")
    assert ligprep.read_file(smi) == [("CCO", "ethanol"), ("c1ccccc1", "benzene")]
    broken = tmp_path / "broken.sdf"
    broken.write_text("no molecule\n\n\n$$$$\n")
    assert ligprep.read_file(broken) == [("", "unreadable")]


def test_run_folder(tmp_path):
    options = {"ph": 6.0, "ph_range": 1.0, "name": "set one"}
    folder, record = ligprep.start(tmp_path, "CC(=O)O acid\nbad\n", options)
    assert record["status"] == "prepared" and record["name"] == "Prepare 2 ligands"
    assert (folder / "input.smi").read_text() == "CC(=O)O acid\nbad\n"
    record = ligprep.run(folder, record, threading.Event())
    saved = json.loads((folder / "run.json").read_text())
    assert saved["status"] == record["status"] == "done"
    assert saved["report"]["structures"] == 1 and saved["options"]["ph"] == 6.0
    report = (folder / "report.txt").read_text(encoding="utf-8")
    assert "states for pH 6 ± 1" in report and "Left out: lig2" in report
    assert len(records(folder / ligprep.OUTPUT)) == 1
    assert "1/2 acid: 1 structure\n" in (folder / "log.txt").read_text()

    cancel = threading.Event()
    cancel.set()
    folder, record = ligprep.start(tmp_path, "CCO", {})
    assert ligprep.run(folder, record, cancel)["status"] == "cancelled"
    folder, record = ligprep.start(tmp_path, "bad", {})
    record = ligprep.run(folder, record, threading.Event())
    assert (
        record["status"] == "failed"
        and "no ligand could be prepared" in record["error"]
    )
    with pytest.raises(CmdException):
        ligprep.start(tmp_path, "\n# nothing\n", {})


def test_window(tmp_path, monkeypatch):
    """The Ligands page: lines counted, a file added, and a run that loads
    the ligands as a group: an object each, a state per structure."""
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
        """In place of the worker thread: no event loop runs in a test."""

        def __init__(self, job, finishslot):
            self.job, self.finish = job, finishslot

        def __call__(self):
            self.finish((self.job(), None))

        def isRunning(self):
            return False

    monkeypatch.setattr(tasks, "AsyncFunc", Inline)
    window = tasks.TasksWindow(Main())
    form = window.form
    titles = [form.pages.tabText(i) for i in range(form.pages.count())]
    assert titles == ["Prediction", "Preparation", "Ligands", "Runs"]
    window.show(2)
    assert form.pages.currentWidget() is form.page_ligands
    assert (
        not form.prepareLigands.isEnabled() and form.ligandCount.text() == "0 ligands"
    )

    form.ligandInput.setPlainText("NCCc1c[nH]cn1 histamine\n")
    smi = tmp_path / "more.smi"
    smi.write_text("CC(=O)O acetic\n")
    with mock.patch.object(
        QtWidgets.QFileDialog, "getOpenFileNames", return_value=([str(smi)], "")
    ):
        form.ligandFile.click()
    assert form.ligandCount.text() == "2 ligands" and form.prepareLigands.isEnabled()
    assert form.ligandPh.isEnabled()
    form.ligandCharges.setCurrentIndex(1)  # Neutral: no pH
    assert not form.ligandPh.isEnabled() and not form.ligandPhRange.isEnabled()
    form.ligandCharges.setCurrentIndex(0)

    form.output.setText(str(tmp_path / "runs"))
    form.ligandName.setText("set")
    form.prepareLigands.click()
    assert form.pages.currentWidget() is form.page_runs
    run = window.runs[-1]
    assert run["record"]["status"] == "done", run["record"].get("error")
    assert cmd.get_type("set") == "object:group"
    assert cmd.get_object_list("set") == ["histamine", "acetic"]
    assert cmd.count_states("histamine") == 3 and cmd.count_states("acetic") == 1
    assert cmd.get_title("histamine", 1) == "histamine_1"
    assert cmd.get_title("acetic", 1) == "acetic"
    assert cmd.count_atoms("acetic and hydro") == 3
    # the ligands lie on top of each other: only the first is shown
    assert cmd.get_names("objects", enabled_only=1) == ["set", "histamine"]
    info = form.runInfo.text()
    assert "2 of 2 ligands prepared: 4 structures" in info and "Loaded as set" in info
    assert "typical pKa values" in info
    assert form.load.isEnabled() and form.prepareLigands.isEnabled()
    form.load.click()  # once more: a second group, the first is kept
    assert cmd.get_object_list("set01") == ["histamine01", "acetic01"]
    assert cmd.get_object_list("set") == ["histamine", "acetic"]
