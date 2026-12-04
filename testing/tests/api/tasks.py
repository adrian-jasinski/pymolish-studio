"""
Tasks (plan 41a): Boltz-2 input checks, the consent guard of the MSA
server, run folders, a fake boltz process (done, failed, no structure,
cancelled with its children), the Tasks window, menu and toolbar button.
No real Boltz and no network: the real runs are recorded in the plan.
"""

import json
import os
import sys
import textwrap
import threading
import time
from pathlib import Path
from unittest import mock

import pytest
from pymol import CmdException, cmd
from pymol.tasks import boltz, log_tail

UBQ = "MQIFVKTLTGKTITLEVEPSDTIENVKAKIQDKEGIPPDQQRLIFAGKQLEDGRTLSDYNIQKESTLHLVLRLRGG"
PEPTIDE = "GSHMKKLLE"

# writes what Boltz writes for each input file: a structure with pLDDT in
# the B-factor column, the confidence JSON and the PAE matrix
FAKE = textwrap.dedent(
    """
    import json, os, subprocess, sys, time
    from pathlib import Path
    import numpy
    args = sys.argv[1:]
    inputs, out = Path(args[1]), Path(args[args.index("--out_dir") + 1])
    mode = os.environ.get("FAKE_BOLTZ", "ok")
    print("Checking input data.", flush=True)
    if any(f.suffix != ".yaml" for f in inputs.iterdir()):  # as Boltz 2.2.1
        sys.exit("Unable to parse filetype")
    if mode == "sleep":
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        (out.parent / "child.pid").write_text(str(child.pid))
        time.sleep(60)
    if mode == "fail":
        sys.exit(3)
    for job in sorted(inputs.glob("*.yaml")):
        data = json.loads(job.read_text())
        assert data["version"] == 1
        if mode == "empty":
            continue
        folder = out / ("boltz_results_" + inputs.name) / "predictions" / job.stem
        folder.mkdir(parents=True)
        (folder / (job.stem + "_model_0.cif")).write_text(CIF)
        (folder / ("confidence_%s_model_0.json" % job.stem)).write_text(
            json.dumps({"confidence_score": 0.81, "ptm": 0.7, "complex_plddt": 0.85})
        )
        numpy.savez(folder / ("pae_%s_model_0.npz" % job.stem),
                    pae=numpy.array([[0.5, 20.0], [20.0, 0.5]]))
    """
)
CIF = textwrap.dedent(
    """\
    data_model
    loop_
    _atom_site.group_PDB
    _atom_site.id
    _atom_site.type_symbol
    _atom_site.label_atom_id
    _atom_site.label_comp_id
    _atom_site.label_asym_id
    _atom_site.label_seq_id
    _atom_site.Cartn_x
    _atom_site.Cartn_y
    _atom_site.Cartn_z
    _atom_site.B_iso_or_equiv
    _atom_site.auth_asym_id
    _atom_site.auth_seq_id
    ATOM 1 C CA GLY A 1 0.0 0.0 0.0 92.0 A 1
    ATOM 2 C CA SER A 2 3.8 0.0 0.0 41.0 A 2
    """
)


@pytest.fixture
def fake(tmp_path, monkeypatch):
    """A fake boltz: (program path, function that points a record at it)."""
    script = tmp_path / "fake boltz.py"
    script.write_text("CIF = %r\n" % CIF + FAKE)
    program = tmp_path / "boltz"
    program.write_text("")

    def use(record):
        record["command"] = [sys.executable, str(script), *record["command"][1:]]

    return str(program), use


def a3m(path, query):
    path.write_text(">101\n%s\n>hit\n%s\n" % (query, query.lower()[:5] + query[5:]))
    return str(path)


def test_read_chains():
    assert boltz.read_chains(" mqif vk\n") == [("sequence", "MQIFVK")]
    assert boltz.read_chains(">a b\nMQI\nFVK\n>c\nGS\n") == [
        ("a b", "MQIFVK"),
        ("c", "GS"),
    ]
    for bad in ("", ">x\nMQXK", ">x\nMQ-K", "MQBZ"):
        with pytest.raises(CmdException):
            boltz.read_chains(bad)


def test_read_ligands():
    assert boltz.read_ligands("CCO\n\nccd: atp \nF/C=C\\F\n") == [
        {"smiles": "CCO"},
        {"ccd": "ATP"},
        {"smiles": "F/C=C\\F"},
    ]
    for bad in ("CCD:", "CCD:AT-P", "CCO ethanol"):
        with pytest.raises(CmdException):
            boltz.read_ligands(bad)
    pytest.importorskip("rdkit")
    with pytest.raises(CmdException):
        boltz.read_ligands("C1CC")


def test_jobs():
    chains = [("a", UBQ), ("b", PEPTIDE), ("a2", UBQ)]
    jobs = boltz.jobs("my run!", chains, [{"ccd": "ATP"}])
    assert jobs == {
        "my_run_": [
            {"protein": {"id": ["A", "C"], "sequence": UBQ}},
            {"protein": {"id": ["B"], "sequence": PEPTIDE}},
            {"ligand": {"id": "D", "ccd": "ATP"}},
        ]
    }
    jobs = boltz.jobs("x", chains, [{"smiles": "CCO"}], together=False)
    assert list(jobs) == ["x_a", "x_b", "x_a2"]
    assert jobs["x_b"][1] == {"ligand": {"id": "B", "smiles": "CCO"}}
    with pytest.raises(CmdException):
        boltz.jobs("x", [("a", UBQ), ("a", PEPTIDE)], [], together=False)
    with pytest.raises(CmdException):  # the same file name
        boltz.jobs("x", [("a b", UBQ), ("a_b", PEPTIDE)], [], together=False)
    with pytest.raises(CmdException):
        boltz.jobs("x", [("a", UBQ)] * 27, [])


def test_consent_guard(tmp_path, fake):
    """Without an agreement for exactly these sequences and this server,
    no run is made and nothing could be sent."""
    program, _ = fake
    root = tmp_path / "runs"
    chains = [("ubq", UBQ)]
    for consent in (
        None,
        {"digest": boltz.consent_digest(boltz.SERVER, [PEPTIDE])},
        {"digest": boltz.consent_digest("https://example.org", [UBQ])},
    ):
        with pytest.raises(CmdException):
            boltz.prepare(root, "x", program, chains, [], msa="server", consent=consent)
    assert not root.exists()
    consent = {"digest": boltz.consent_digest(boltz.SERVER, [UBQ])}
    folder, record = boltz.prepare(
        root, "x", program, chains, [], msa="server", consent=consent
    )
    assert record["command"][-4:-1] == [
        "--use_msa_server",
        "--msa_server_url",
        boltz.SERVER,
    ]
    entity = json.loads((folder / "input" / "x.yaml").read_text())["sequences"][0]
    assert "msa" not in entity["protein"]
    assert json.loads((folder / "run.json").read_text())["consent"] == consent


def test_alignment_files(tmp_path, fake):
    program, _ = fake
    root = tmp_path / "runs"
    chains = [("ubq", UBQ), ("pep", PEPTIDE)]
    files = [a3m(tmp_path / "u.a3m", UBQ)]
    with pytest.raises(CmdException, match="no alignment file"):
        boltz.prepare(root, "x", program, chains, [], msa_files=files)
    (tmp_path / "p.csv").write_text("key,sequence\n,%s\n1,GSHM-KLLE\n" % PEPTIDE)
    files.append(str(tmp_path / "p.csv"))  # Boltz's CSV, as a server run writes it
    with pytest.raises(CmdException, match=".a3m or .csv"):
        boltz.prepare(
            root, "x", program, chains, [], msa_files=[str(tmp_path / "p.txt")]
        )
    folder, record = boltz.prepare(
        root, "x", program, chains, [], msa_files=files, seed=7
    )
    assert "--use_msa_server" not in record["command"]
    assert record["command"][-3:] == ["--seed", "7", "--no_kernels"]
    entities = json.loads((folder / "input" / "x.yaml").read_text())["sequences"]
    for entity, source in zip(entities, files):
        copy = Path(entity["protein"]["msa"])
        assert (
            copy.parent == folder / "alignments" and copy.suffix == Path(source).suffix
        )
        assert copy.read_bytes() == Path(source).read_bytes()  # verbatim
    folder, _ = boltz.prepare(root, "x", program, chains, [], msa="none")
    entities = json.loads((folder / "input" / "x.yaml").read_text())["sequences"]
    assert {e["protein"]["msa"] for e in entities} == {"empty"}


def test_run(tmp_path, fake, monkeypatch):
    program, use = fake
    root = tmp_path / "with space"
    chains = [("ubq", UBQ), ("pep", PEPTIDE)]

    def run(mode, together=True, files=()):
        monkeypatch.setenv("FAKE_BOLTZ", mode)
        folder, record = boltz.prepare(
            root,
            "x",
            program,
            chains,
            [],
            together,
            "files" if files else "none",
            files,
        )
        use(record)
        return folder, boltz.run(folder, record)

    files = [a3m(tmp_path / "u.a3m", UBQ), a3m(tmp_path / "p.a3m", PEPTIDE)]
    folder, record = run("ok", files=files)
    assert record["status"] == "done", log_tail(folder / "log.txt")

    folder, record = run("ok", together=False)
    assert record["status"] == "done", log_tail(folder / "log.txt")
    assert [r["name"] for r in record["results"]] == ["x_pep", "x_ubq"]
    assert record["results"][0]["confidence"]["confidence_score"] == 0.81
    assert json.loads((folder / "run.json").read_text())["status"] == "done"
    assert "Checking input data." in log_tail(folder / "log.txt")

    folder, record = run("fail")
    assert record["status"] == "failed" and "code 3" in record["error"]
    folder, record = run("empty")  # exit 0 without a structure is no success
    assert record["status"] == "failed" and "no structure for x" in record["error"]

    # a broken confidence file: unavailable, not zero
    folder, record = run("ok")
    path = Path(record["results"][0]["structure"]).parent
    next(path.glob("confidence_*")).write_text("{")
    assert boltz.results(folder)[0]["confidence"] is None


@pytest.mark.skipif(os.name == "nt", reason="checks the child with os.kill")
def test_cancel_stops_children(tmp_path, fake, monkeypatch):
    program, use = fake
    monkeypatch.setenv("FAKE_BOLTZ", "sleep")
    folder, record = boltz.prepare(tmp_path, "x", program, [("u", UBQ)], [], msa="none")
    use(record)
    cancel = threading.Event()
    worker = threading.Thread(target=boltz.run, args=(folder, record, cancel))
    worker.start()
    pid = folder / "child.pid"
    for _ in range(100):
        if pid.exists() and pid.read_text():
            break
        time.sleep(0.1)
    start = time.monotonic()
    cancel.set()
    worker.join(10)
    assert time.monotonic() - start < 2
    assert record["status"] == "cancelled"
    time.sleep(0.2)
    with pytest.raises(ProcessLookupError):
        os.kill(int(pid.read_text()), 0)


def test_program_and_cache(tmp_path, monkeypatch):
    venv = tmp_path / "env"
    (venv / "bin").mkdir(parents=True)
    (venv / "lib/python3.12/site-packages/boltz-2.2.1.dist-info").mkdir(parents=True)
    program = venv / "bin" / "boltz"
    program.write_text("")
    assert boltz.executable(str(program)) == str(program)
    assert boltz.executable(str(tmp_path / "nothing")) is None
    assert boltz.version(program) == "2.2.1"
    assert boltz.installed(program, "cuequivariance_torch") is None
    monkeypatch.setenv("BOLTZ_CACHE", str(tmp_path / "cache"))
    assert not boltz.weights_present()
    (tmp_path / "cache" / "mols").mkdir(parents=True)
    (tmp_path / "cache" / "boltz2_conf.ckpt").write_text("")
    assert boltz.weights_present()


def test_programs_found(tmp_path, monkeypatch):
    """The installed environment first, then PATH, then conda environments;
    an unfinished install and a Python without the packages do not count."""
    from pymol import tasks
    from pymol.tasks import esmfold

    # an environment as this system lays it out
    sub, exe = ("Scripts", ".exe") if os.name == "nt" else ("bin", "")

    def env(folder, *packages):
        (folder / sub).mkdir(parents=True)
        for name in ("boltz", "python"):
            (folder / sub / (name + exe)).write_text("")
            (folder / sub / (name + exe)).chmod(0o755)
        for package in packages:
            (
                folder / "lib/python3.13/site-packages" / (package + "-1.dist-info")
            ).mkdir(parents=True)
        return str(folder / sub / ("boltz" + exe))

    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))  # Path.home() on Windows
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "data"))
    on_path = env(tmp_path / "on path")
    listed = env(tmp_path / "listed", "transformers", "torch")
    globbed = env(home / "miniforge3" / "envs" / "fold", "transformers")
    (home / ".conda").mkdir()
    (home / ".conda" / "environments.txt").write_text(
        "%s\n%s\n" % (tmp_path / "listed", tmp_path / "gone")
    )
    monkeypatch.setenv("PATH", str(tmp_path / "on path" / sub))
    own = env(tasks.engines_dir() / "boltz")
    assert boltz.programs() == [on_path, listed, globbed]  # install not finished
    tasks.complete("boltz").write_text("boltz")
    assert boltz.programs() == [own, on_path, listed, globbed]
    assert boltz.executable() == own and boltz.executable(listed) == listed
    assert esmfold.programs() == [str(tmp_path / "listed" / sub / ("python" + exe))]
    if os.name != "nt":  # there every file counts as a program
        (tmp_path / "on path" / "bin" / "boltz").chmod(0o644)  # not a program
        assert boltz.programs() == [own, listed, globbed]


def test_menu_and_toolbar():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from collections import defaultdict

    from pymol._gui import PyMOLDesktopGUI
    from pymol.Qt import QtWidgets

    QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    from pmg_qt.action_toolbar import ActionToolbar

    data = PyMOLDesktopGUI.get_menudata(mock.MagicMock(), cmd)
    labels = [label for _, label, _ in data]
    assert labels[labels.index("Setting") + 1 : labels.index("Setting") + 3] == [
        "Tasks",
        "Scene",
    ]
    rows = [row[:2] for row in data[labels.index("Tasks")][2]]
    assert rows == [
        ("command", "Predict Structure..."),
        ("command", "Prepare Structure..."),
        ("command", "Prepare Ligands..."),
        ("separator",),
        ("command", "Runs..."),
    ]

    menu = QtWidgets.QMenu("Tasks")
    bar = ActionToolbar(cmd, defaultdict(list), tasks=menu)
    assert bar.tasks.menu() is menu and bar.tasks.text() == "Tasks"
    assert not bar.tasks.icon().isNull()
    widgets = [bar.widgetForAction(a) for a in bar.actions()]
    at = widgets.index(bar.presets)
    assert widgets[at + 1 : at + 3] == [bar.tasks, bar.colors]


@pytest.fixture
def window(tmp_path, monkeypatch):
    """The Tasks window in a stand-in main window, with its own settings."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from pymol.Qt import QtCore, QtWidgets
    from pymol.Qt.utils import loadUi

    QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    import pmg_qt
    from pmg_qt import tasks

    class Settings(QtCore.QSettings):
        """A file of this test: the native format of Windows is the
        registry, which setPath does not redirect, so one test's choices
        reached the next."""

        def __init__(self, *names):
            super().__init__(
                str(tmp_path / "settings.ini"), QtCore.QSettings.Format.IniFormat
            )

    monkeypatch.setattr(QtCore, "QSettings", Settings)
    monkeypatch.setenv("BOLTZ_CACHE", str(tmp_path / "cache"))
    # no engine of this machine: an empty engines folder, nothing on PATH
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "data"))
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

    return tasks.TasksWindow(Main())


def test_window_opens_without_process(window, monkeypatch):
    import subprocess

    with mock.patch.object(subprocess, "Popen", side_effect=AssertionError):
        window.show(2)
        window.form.program.setEditText("/no/such/boltz")
    assert "is not installed" in window.form.programStatus.text()
    assert not window.form.predict.isEnabled()
    assert "No run yet" in window.form.runInfo.text()


def test_window_consent_refused(window, fake, tmp_path, monkeypatch):
    program, _ = fake
    window.form.program.setEditText(program)
    window.form.output.setText(str(tmp_path / "runs"))
    window.form.sequences.setPlainText(UBQ)
    window.form.msa.setCurrentIndex(1)  # the ColabFold server
    monkeypatch.setattr(window, "ask_consent", lambda letters: None)
    window.predict()
    assert window.form.predictStatus.text() == "Nothing was sent."
    assert not (tmp_path / "runs").exists() and not window.runs


def test_window_predicts_and_loads(window, fake, tmp_path, monkeypatch):
    from pymol.Qt import QtWidgets

    program, use = fake
    monkeypatch.setenv("FAKE_BOLTZ", "ok")
    (tmp_path / "cache" / "mols").mkdir(parents=True)
    (tmp_path / "cache" / "boltz2_conf.ckpt").write_text("")
    real = boltz.prepare

    def prepare(*args, **kwargs):
        folder, record = real(*args, **kwargs)
        use(record)
        return folder, record

    monkeypatch.setattr(boltz, "prepare", prepare)
    form = window.form
    form.program.setEditText(program)
    form.output.setText(str(tmp_path / "runs"))
    form.sequences.setPlainText(">ubq\n" + UBQ)
    form.msa.setCurrentIndex(2)  # none
    form.name.setText("test")
    window.predict()
    assert window.running() and form.pages.currentWidget() is form.page_runs
    assert not form.predict.isEnabled()
    for _ in range(300):
        QtWidgets.QApplication.processEvents()
        if not window.running() and window.runs[0].get("elapsed") is not None:
            break
        time.sleep(0.05)
    run = window.runs[0]
    assert run["record"]["status"] == "done"
    assert cmd.get_names() == ["boltz_test", "plddt_legend"]
    colors = []
    cmd.iterate("boltz_test", "colors.append(color)", space={"colors": colors})
    assert colors[0] != colors[1]  # pLDDT 92 and 41
    assert "confidence 0.81" in form.runInfo.text()
    assert "pLDDT 0.85" in form.runInfo.text()
    assert form.pae.pixmap() is not None and not form.pae.pixmap().isNull()
    assert form.load.isEnabled() and form.predict.isEnabled()
    window.load(run)  # again: a new object, the first one stays
    assert "boltz_test01" in cmd.get_names()


def test_quit_while_running(window, fake, tmp_path, monkeypatch):
    """Quitting during a run asks; No keeps it running, Yes stops it and
    the window may close once the process is gone."""
    from pymol.Qt import QtWidgets

    program, use = fake
    monkeypatch.setenv("FAKE_BOLTZ", "sleep")
    (tmp_path / "cache" / "mols").mkdir(parents=True)
    (tmp_path / "cache" / "boltz2_conf.ckpt").write_text("")
    real = boltz.prepare
    monkeypatch.setattr(boltz, "prepare", lambda *a, **k: _use(use, real(*a, **k)))
    window.form.program.setEditText(program)
    window.form.output.setText(str(tmp_path / "runs"))
    window.form.sequences.setPlainText(PEPTIDE)
    window.form.msa.setCurrentIndex(2)
    assert window.close_ok(lambda: None)
    window.predict()
    Button = QtWidgets.QMessageBox.StandardButton
    with mock.patch.object(QtWidgets.QMessageBox, "question", return_value=Button.No):
        assert not window.close_ok(lambda: None)
    assert window.running() and not window.cancel.is_set()
    with mock.patch.object(QtWidgets.QMessageBox, "question", return_value=Button.Yes):
        assert not window.close_ok(lambda: None)
    for _ in range(200):
        QtWidgets.QApplication.processEvents()
        if not window.running():
            break
        time.sleep(0.05)
    QtWidgets.QApplication.processEvents()
    assert window.close_ok(lambda: None)
    assert window.runs[0]["record"]["status"] == "cancelled"


def _use(use, prepared):
    use(prepared[1])
    return prepared


def test_localfold_import(tmp_path):
    """The real Download All archive of localfold.org (ubiquitin, AlphaFold
    2 single sequence, 2026-12-01), and archives that must be refused."""
    import zipfile

    from pymol import testing
    from pymol.tasks import localfold

    root = tmp_path / "runs"
    folder, record = localfold.import_result(
        testing.datafile("localfold_ubq.zip"), root
    )
    assert record["status"] == "done" and record["version"] == "AlphaFold 2 (monomer)"
    (result,) = record["results"]
    assert result["name"] == "af2_1" and result["confidence"]["ptm"] == 0.39
    assert json.loads(Path(result["pae"]).read_text())["pae"][0][0] >= 0
    cmd.load(result["structure"], "lf")
    assert cmd.count_atoms("lf and name CA") == 76
    assert json.loads((folder / "run.json").read_text())["external"]

    for bad in ("../evil.pdb", "/abs.pdb", "a\\..\\b.pdb", "c:/x.pdb"):
        path = tmp_path / "bad.zip"
        with zipfile.ZipFile(path, "w") as z:
            z.writestr(bad, "ATOM")
        with pytest.raises(CmdException, match="unsafe"):
            localfold.import_result(path, root)
    path = tmp_path / "link.zip"
    with zipfile.ZipFile(path, "w") as z:
        info = zipfile.ZipInfo("link.pdb")
        info.external_attr = 0o120777 << 16  # a symbolic link
        z.writestr(info, "/etc/passwd")
    with pytest.raises(CmdException, match="unsafe"):
        localfold.import_result(path, root)
    assert not (tmp_path / "evil.pdb").exists()

    path = tmp_path / "empty.zip"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("README.md", "- model: x\n")
    _, record = localfold.import_result(path, root)
    assert record["status"] == "failed" and not record["results"]
    with pytest.raises(CmdException):
        localfold.import_result(tmp_path / "x.txt", root)


def test_install_steps(tmp_path, monkeypatch):
    from pymol.tasks import install

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    steps = install.steps("boltz")
    assert steps[0][-2:] == ["--clear", str(install.engines_dir() / "boltz")]
    assert install.TORCH in steps[2] and "--ignore-requires-python" in steps[4]
    assert "download_boltz2" in steps[5][-1] and "pymolish-installed" in steps[6][-1]
    install.complete("boltz").parent.mkdir(parents=True)
    install.complete("boltz").write_text("boltz")
    assert "--clear" not in install.steps("boltz")[0]  # a finished one is kept
    assert install.main(["nothing"]) == 2


def test_esmfold_input(tmp_path, fake):
    from pymol.tasks import esmfold

    program, _ = fake
    with pytest.raises(CmdException, match="proteins only"):
        esmfold.prepare(tmp_path, "x", program, [("a", UBQ)], [{"ccd": "ATP"}])
    with pytest.raises(CmdException, match="one chain at a time"):
        esmfold.prepare(tmp_path, "x", program, [("a", UBQ), ("b", PEPTIDE)], [])
    folder, record = esmfold.prepare(
        tmp_path, "x", program, [("a", UBQ), ("b", PEPTIDE)], [], together=False
    )
    assert record["jobs"] == ["x_a", "x_b"]
    assert record["command"][1].endswith("esmfold_worker.py")
    assert (folder / "input.fasta").read_text() == ">x_a\n%s\n>x_b\n%s\n" % (
        UBQ,
        PEPTIDE,
    )


def test_window_engines(window, tmp_path, monkeypatch):
    """Fields an engine cannot use are off; LocalFold copies the input and
    opens the page with no sequence in the address; its archive imports."""
    from pymol import testing
    from pymol.Qt import QtGui, QtWidgets

    form = window.form
    form.output.setText(str(tmp_path / "runs"))
    form.ligands.setPlainText("CCO")
    form.engine.setCurrentText("ESMFold v1")
    assert not form.ligands.isEnabled() and "proteins only" in form.ligands.toolTip()
    assert form.separate.isChecked() and not form.together.isEnabled()
    assert form.msa.currentIndex() == 2 and not form.msa.isEnabled()
    assert "not installed" in form.programStatus.text()
    assert not form.install.isHidden() and not form.predict.isEnabled()

    form.engine.setCurrentText("LocalFold (browser)")
    assert form.program.isHidden() and not form.importResult.isHidden()
    assert form.predict.isEnabled() and "LocalFold" in form.predict.text()
    opened = []
    monkeypatch.setattr(
        QtGui.QDesktopServices, "openUrl", lambda url: opened.append(url)
    )
    form.sequences.setPlainText(">ubq\n" + UBQ)
    window.predict()
    assert [u.toString() for u in opened] == ["https://localfold.org/"]
    assert QtWidgets.QApplication.clipboard().text() == ">ubq\n%s\n" % UBQ

    monkeypatch.setattr(
        QtWidgets.QFileDialog,
        "getOpenFileName",
        lambda *a, **k: (testing.datafile("localfold_ubq.zip"), ""),
    )
    window.import_result()
    run = window.runs[-1]
    assert run["record"]["status"] == "done" and "localfold_af2_1" in cmd.get_names()
    assert "AlphaFold 2 (monomer)" in form.runInfo.text()
    assert "pTM 0.39" in form.runInfo.text() and not form.pae.pixmap().isNull()

    assert not form.ligands.isEnabled() and not form.together.isEnabled()
    assert "LocalFold page" in form.msaNote.text()
    form.engine.setCurrentText("Boltz-2")
    assert (
        form.ligands.isEnabled() and form.together.isEnabled() and form.msa.isEnabled()
    )
    assert not form.program.isHidden() and form.importResult.isHidden()
    # what ESMFold forced is undone: one complex, alignment files
    assert form.together.isChecked() and form.msa.currentIndex() == 0


def test_window_program_list(window, fake, tmp_path, monkeypatch):
    """The Program list holds what was found; the first is the default and
    is not saved as a choice; a chosen or typed path is kept."""
    from pymol.Qt import QtWidgets

    form = window.form
    assert form.program.count() == 0 and form.program.currentText() == ""
    assert "looked in" in form.programStatus.text() and not form.install.isHidden()

    program, _ = fake
    other = str(tmp_path / "other boltz")
    Path(other).write_text("")
    monkeypatch.setattr(boltz, "programs", lambda: [program, other])
    window.fill_programs()
    assert [form.program.itemText(i) for i in range(2)] == [program, other]
    assert form.program.currentText() == program and form.predict.isEnabled()
    assert "2 copies found" in form.programStatus.text() and form.install.isHidden()
    assert window.settings.value("tasks/boltz", "") == ""

    form.program.setCurrentIndex(1)
    assert window.settings.value("tasks/boltz") == other
    assert "Boltz-2 unknown" in form.programStatus.text()
    form.engine.setCurrentText("ESMFold v1")
    assert form.program.count() == 0 and not form.predict.isEnabled()
    form.engine.setCurrentText("Boltz-2")
    assert form.program.currentText() == other  # the choice came back

    titles = []
    monkeypatch.setattr(
        QtWidgets.QFileDialog,
        "getOpenFileName",
        lambda parent, title, *a: (titles.append(title), (program, ""))[1],
    )
    window.choose_program()
    assert titles == ["Choose the program boltz (Boltz-2)"]
    assert form.program.currentText() == program


def test_window_install(window, tmp_path, monkeypatch):
    """Install... runs `python -m pymol.tasks.install <engine>` as a run."""
    from pmg_qt import tasks as gui
    from pymol.Qt import QtWidgets

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "data"))
    window.form.output.setText(str(tmp_path / "runs"))
    window.form.engine.setCurrentText("ESMFold v1")
    monkeypatch.setattr(
        QtWidgets.QMessageBox,
        "question",
        lambda *a: QtWidgets.QMessageBox.StandardButton.Yes,
    )
    ran = []

    def fake_run(folder, record, results, cancel):
        ran.append(record["command"])
        record["status"] = "done"
        return record

    monkeypatch.setattr(gui.tasks, "run", fake_run)
    window.install()
    for _ in range(100):
        QtWidgets.QApplication.processEvents()
        if not window.running() and window.runs[-1].get("elapsed") is not None:
            break
        time.sleep(0.02)
    assert ran == [[sys.executable, "-m", "pymol.tasks.install", "esmfold"]]
    assert window.runs[-1]["record"]["name"] == "Install ESMFold v1"


def test_openfold3(tmp_path, fake):
    """The query OpenFold3 reads, and the best-ranked of its samples."""
    from pymol.tasks import openfold3

    program, _ = fake
    root = tmp_path / "runs"
    with pytest.raises(CmdException, match="consent"):
        openfold3.prepare(root, "x", program, [("u", UBQ)], [], msa="server")
    (tmp_path / "u.csv").write_text("key,sequence\n,%s\n" % UBQ)
    with pytest.raises(CmdException, match=".a3m"):
        openfold3.prepare(
            root, "x", program, [("u", UBQ)], [], msa_files=[str(tmp_path / "u.csv")]
        )
    files = [a3m(tmp_path / "u.a3m", UBQ)]
    folder, record = openfold3.prepare(
        root,
        "x",
        program,
        [("u", UBQ), ("u", UBQ)],
        [{"ccd": "BTN"}, {"smiles": "OCCO"}],
        msa_files=files,
        seed=3,
    )
    query = json.loads((folder / "query.json").read_text())["queries"]["x"]
    assert query["chains"] == [
        {
            "molecule_type": "protein",
            "chain_ids": ["A", "B"],
            "sequence": UBQ,
            "main_msa_file_paths": [str(folder / "alignments" / "msa_0.a3m")],
        },
        {"molecule_type": "ligand", "chain_ids": "C", "ccd_codes": "BTN"},
        {"molecule_type": "ligand", "chain_ids": "D", "smiles": "OCCO"},
    ]
    runner = json.loads((folder / "runner.yml").read_text())
    assert runner["experiment_settings"]["seeds"] == [3]
    assert "low_mem" in runner["model_update"]["presets"]
    assert record["command"][-3:] == ["false", "--output-dir", str(folder / "output")]

    seed = folder / "output" / "x" / "seed_3"
    seed.mkdir(parents=True)
    (folder / "output" / "msas").mkdir()
    for sample, rank in ((1, 0.2), (2, 0.6), (3, 0.4)):
        stem = seed / ("x_seed_3_sample_%d" % sample)
        Path(str(stem) + "_model.cif").write_text(CIF)
        Path(str(stem) + "_confidences_aggregated.json").write_text(
            json.dumps(
                {"sample_ranking_score": rank, "ptm": rank, "chain_ptm": {"A": 1}}
            )
        )
        Path(str(stem) + "_confidences.json").write_text(
            json.dumps({"pae": [[0, 1], [1, 0]]})
        )
    (result,) = openfold3.results(folder)
    assert result["structure"].endswith("sample_2_model.cif")
    assert result["confidence"] == {"sample_ranking_score": 0.6, "ptm": 0.6}
