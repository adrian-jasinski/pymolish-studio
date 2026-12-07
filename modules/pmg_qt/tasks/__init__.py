"""
Tasks window: the Prediction, Preparation, Ligands and Runs pages
(docs/plans/41-tasks.md, 42-ligand-preparation.md). One run at a time: a
prediction in a separately installed program, or a preparation in a worker
thread; closing the window does not stop it.
"""

import html
import importlib.util
import json
import sys
import threading
import time
from pathlib import Path

from pymol import CmdException, sequence, tasks
from pymol.Qt import QtCore, QtGui, QtWidgets
from pymol.Qt.utils import AsyncFunc, getMonospaceFont
from pymol.tasks import (
    boltz,
    esmfold,
    ligprep,
    localfold,
    log_tail,
    openfold3,
    prepare,
)

Qt = QtCore.Qt
DOCS = (
    "https://github.com/adrian-jasinski/pymolish-studio/blob/master/"
    "docs/structures.md#predict-a-structure"
)
ENGINES = {  # the Engine list: label -> adapter
    "Boltz-2": boltz,
    "ESMFold v1": esmfold,
    "OpenFold3": openfold3,
    "LocalFold (browser)": localfold,
}
ADAPTERS = {e.NAME: e for e in ENGINES.values()}  # run.json "engine" -> adapter
MSA_LABELS = (  # in the order of boltz.MSA_MODES
    "Alignment files (A3M or CSV): nothing is sent",
    "Search on the ColabFold server: sends the sequences",
    "None: single sequence, less accurate",
)
MSA_NOTES = (
    "One file per different chain; its first sequence must be that chain.",
    "You see what is sent, and to where, before anything leaves this computer.",
    "Without an alignment, natural proteins are usually predicted less well.",
)
CHARGES = (  # the Charges list of the Ligands page: label, ligprep's word
    ("States for the pH", "ph"),
    ("Neutral", "neutral"),
    ("As given", "given"),
)
PAE_MAX = 30.0  # Å: white in the PAE picture, 0 is green
PAE_SIDE = 180  # pixels
SCORES = (  # keys of the engines' confidence files, on their own scales
    ("confidence_score", "confidence"),
    ("ranking_score", "ranking"),
    ("sample_ranking_score", "ranking"),
    ("complex_plddt", "pLDDT"),
    ("mean_plddt", "pLDDT"),
    ("avg_plddt", "pLDDT"),
    ("plddt", "pLDDT"),
    ("ptm", "pTM"),
    ("iptm", "ipTM"),
)


class TasksWindow:
    def __init__(self, window):
        self.window = window
        self.cmd = window.cmd
        self.settings = QtCore.QSettings("pymolish", "pymolish-studio")
        self.form = form = window.load_form("tasks")
        self.dialog = form._dialog
        self.runs = []  # {"folder", "record", "started", "objects"}
        self.worker = None
        self.cancel = threading.Event()
        self.msa_files = []
        self.chosen = None  # (together, alignment) while an engine forces them
        self.timer = QtCore.QTimer(self.dialog, interval=1000)
        self.timer.timeout.connect(self.show_run)

        form.engine.addItems(list(ENGINES))
        form.engine.setCurrentText(self.settings.value("tasks/engine", "Boltz-2"))
        form.output.setText(
            self.settings.value("tasks/output", str(Path.home() / "pymolish-tasks"))
        )
        form.msa.addItems(MSA_LABELS)
        form.log.setFont(getMonospaceFont())
        form.fromStructure.setMenu(QtWidgets.QMenu(form.fromStructure))
        form.fromStructure.menu().aboutToShow.connect(self.fill_chains)

        form.engine.currentTextChanged.connect(self.show_engine)
        form.program.currentTextChanged.connect(self.show_program)
        form.install.clicked.connect(self.install)
        form.importResult.clicked.connect(self.import_result)
        form.chooseProgram.clicked.connect(self.choose_program)
        form.importFasta.clicked.connect(self.import_fasta)
        form.importLigand.clicked.connect(self.import_ligand)
        form.msa.currentIndexChanged.connect(self.show_msa)
        form.chooseMsa.clicked.connect(self.choose_msa)
        form.chooseOutput.clicked.connect(self.choose_output)
        form.predict.clicked.connect(self.predict)
        form.runs.currentRowChanged.connect(lambda _: self.show_run())
        form.cancel.clicked.connect(self.cancel.set)
        form.load.clicked.connect(lambda: self.load(self.current()))
        form.openFolder.clicked.connect(
            lambda: QtGui.QDesktopServices.openUrl(
                QtCore.QUrl.fromLocalFile(str(self.current()["folder"]))
            )
        )
        form.openRun.clicked.connect(self.open_run)
        self.found = ([], [])  # contents and findings of the inspected object
        self.inspected, self.ready = "", False
        form.inspect.clicked.connect(self.fill_structures)
        form.structure.currentTextChanged.connect(self.show_structure)
        form.structureState.valueChanged.connect(lambda _: self.inspect())
        form.findings.currentRowChanged.connect(self.select_finding)
        form.findings.itemActivated.connect(lambda _: self.select_finding(zoom=True))
        form.prepare.clicked.connect(self.prepare)
        form.ligandCharges.addItems([label for label, _ in CHARGES])
        form.ligandCharges.currentIndexChanged.connect(lambda _: self.show_ligands())
        form.ligandInput.textChanged.connect(self.show_ligands)
        form.ligandFile.clicked.connect(self.add_ligand_file)
        form.prepareLigands.clicked.connect(self.prepare_ligands)
        form.pages.currentChanged.connect(self.show_page)
        self.show_engine()
        self.show_ligands()
        self.show_run()
        self.dialog.resize(640, 680)

    def show(self, page=0):
        self.form.pages.setCurrentIndex(page)
        self.show_page()
        self.dialog.show()
        self.dialog.raise_()
        self.dialog.activateWindow()

    # Prediction page

    def engine(self):
        return ENGINES[self.form.engine.currentText()]

    def key(self):
        """The engine's name for settings and for pymol.tasks.install."""
        return self.engine().__name__.rsplit(".", 1)[-1]

    def show_engine(self):
        """Fields the engine cannot use are off, with the reason as tooltip."""
        form, engine = self.form, self.engine()
        self.settings.setValue("tasks/engine", form.engine.currentText())
        browser = engine is localfold
        for widget in (form.label_program, form.program, form.chooseProgram):
            widget.setVisible(not browser)
        form.importResult.setVisible(browser)
        form.predict.setText("Copy Input and Open LocalFold" if browser else "&Predict")
        ligands = not browser and engine.LIGANDS
        for widget in (form.ligands, form.importLigand):
            widget.setEnabled(ligands)
            widget.setToolTip(
                ""
                if ligands
                else "Add ligands on the LocalFold page"
                if browser
                else "%s folds proteins only" % engine.NAME
            )
        # what an engine forces is undone for the next engine that can do all
        modes = () if browser else engine.MSA_MODES
        if not browser and engine.COMPLEX and len(modes) == len(boltz.MSA_MODES):
            if self.chosen:
                form.together.setChecked(self.chosen[0])
                form.separate.setChecked(not self.chosen[0])
                form.msa.setCurrentIndex(self.chosen[1])
                self.chosen = None
        elif self.chosen is None:
            self.chosen = (form.together.isChecked(), form.msa.currentIndex())
        if not browser and not engine.COMPLEX:
            form.separate.setChecked(True)
        form.together.setEnabled(not browser and engine.COMPLEX)
        form.separate.setEnabled(not browser)
        if modes and boltz.MSA_MODES[form.msa.currentIndex()] not in modes:
            form.msa.setCurrentIndex(boltz.MSA_MODES.index(modes[0]))
        form.msa.setEnabled(len(modes) > 1)
        form.seed.setEnabled(not browser and engine is not esmfold)
        self.show_msa()
        self.fill_programs()

    def fill_programs(self):
        """The Program list: every copy of the engine found on this computer.
        Shown is the one chosen earlier, else the first found."""
        form, engine = self.form, self.engine()
        found = [] if engine is localfold else engine.programs()
        with QtCore.QSignalBlocker(form.program):
            form.program.clear()
            form.program.addItems(found)
            form.program.setEditText(
                self.settings.value("tasks/" + self.key(), "") or "".join(found[:1])
            )
        self.show_program()

    def show_program(self):
        """Installed or not, model files there or not. Only file checks:
        opening the window starts no process and contacts nothing."""
        form, engine = self.form, self.engine()
        form.install.setVisible(False)
        if engine is localfold:
            form.programStatus.setText(
                'Folds in your web browser on <a href="%s">%s</a> (WebGPU: '
                "Chrome or Edge 113+, Safari 18+); Tasks cannot follow or stop "
                "it. Its own alignment search sends the sequences to "
                "api.colabfold.com; Single sequence sends nothing."
                % (localfold.URL, localfold.URL)
            )
            form.predict.setEnabled(True)
            return
        text = form.program.currentText().strip()
        program = engine.executable(text)
        # the first found is the default, not a choice: a later install wins
        self.settings.setValue(
            "tasks/" + self.key(), "" if text == form.program.itemText(0) else text
        )
        if not program:
            status = (
                "%s is not installed%s: looked in pymolish's engines folder, "
                "on PATH and in conda environments. It runs from its own "
                "environment: Install... sets one up, Choose... takes one of "
                'yours, or see <a href="%s">how to install it</a>.'
                % (engine.NAME, " at this path" if text else "", DOCS)
            )
            form.install.setVisible(not text)
            form.install.setEnabled(
                not getattr(sys, "frozen", False) and not self.running()
            )
            if getattr(sys, "frozen", False):
                form.install.setToolTip("Not from this bundle: see the instructions")
        else:
            status = "%s %s. " % (engine.NAME, html.escape(engine.version(program)))
            if engine.weights_present():
                status += "Model files found in %s." % html.escape(str(engine.cache()))
            else:
                status += "Model files missing: the first run downloads %s." % (
                    engine.DOWNLOAD
                )
            if form.program.count() > 1:
                status += " %d copies found: the Program list has them." % (
                    form.program.count()
                )
        form.programStatus.setText(status)
        form.predict.setEnabled(bool(program) and not self.running())

    def install(self):
        """python -m pymol.tasks.install <engine>, as a run on the Runs page."""
        engine, key = self.engine(), self.key()
        answer = QtWidgets.QMessageBox.question(
            self.dialog,
            "Install %s?" % engine.NAME,
            "This sets up %s in its own environment in %s: PyTorch for NVIDIA "
            "cards (about 4 GB) from download.pytorch.org and pypi.org, then "
            "the model files, %s. It can take half an hour."
            % (engine.NAME, tasks.engines_dir() / key, engine.DOWNLOAD),
        )
        if answer != QtWidgets.QMessageBox.StandardButton.Yes:
            return
        try:
            folder = tasks.new_run(self.form.output.text(), "install_" + key)
        except (CmdException, OSError) as exc:
            self.form.predictStatus.setText(str(exc))
            return
        record = {
            "engine": "install",
            "name": "Install " + engine.NAME,
            "status": "prepared",
            "jobs": [],
            "command": [sys.executable, "-m", "pymol.tasks.install", key],
        }
        self.start(
            folder,
            record,
            lambda: tasks.run(folder, record, lambda _: [], self.cancel),
        )

    def choose_program(self):
        name, _ = QtWidgets.QFileDialog.getOpenFileName(
            self.dialog,
            "Choose the program %s (%s)" % (self.engine().PROGRAM, self.engine().NAME),
        )
        if name:
            self.form.program.setEditText(name)

    def fill_chains(self):
        menu = self.form.fromStructure.menu()
        menu.clear()
        try:
            rows = sequence.structure_rows("all", _self=self.cmd)
        except CmdException:
            rows = []
        for row in rows:
            label = "%s/%s" % (row["source"][0], row["source"][2] or "-")
            menu.addAction(
                "%s (%d residues)" % (label, len(row["sequence"])),
                lambda r=row, l=label: self.add_sequence(l, r["sequence"]),
            )
        if not rows:
            menu.addAction("No protein loaded").setEnabled(False)

    def add_sequence(self, label, letters):
        text = self.form.sequences.toPlainText().strip()
        if text and not text.startswith(">"):
            text = ">sequence\n" + text
        self.form.sequences.setPlainText(
            (text + "\n" if text else "") + ">%s\n%s\n" % (label, letters)
        )

    def import_fasta(self):
        name, _ = QtWidgets.QFileDialog.getOpenFileName(
            self.dialog, "Import FASTA", "", "FASTA (*.fasta *.fa *.faa *.txt);;All (*)"
        )
        if name:
            try:
                rows = sequence.read_fasta(Path(name).read_text(errors="replace"))
            except (CmdException, OSError) as exc:
                self.form.predictStatus.setText(str(exc))
                return
            for row in rows:
                self.add_sequence(row["label"], row["sequence"])

    def import_ligand(self):
        name, _ = QtWidgets.QFileDialog.getOpenFileName(
            self.dialog, "Add a ligand", "", "Molecule (*.sdf *.mol);;All (*)"
        )
        if name:
            try:
                smiles = boltz.smiles_from_file(name)
            except (CmdException, OSError) as exc:
                self.form.predictStatus.setText(str(exc))
                return
            text = self.form.ligands.toPlainText().strip()
            self.form.ligands.setPlainText((text + "\n" if text else "") + smiles)

    def show_msa(self):
        index = self.form.msa.currentIndex()
        note = MSA_NOTES[index]
        if self.engine() is localfold:
            note = "Chosen on the LocalFold page."
        elif self.engine() is esmfold:
            note = "ESMFold needs no alignment: its language model reads the sequence."
        elif index == 0 and self.msa_files:
            note = "Chosen: " + ", ".join(
                html.escape(Path(p).name) for p in self.msa_files
            )
        self.form.msaNote.setText(note)
        self.form.chooseMsa.setEnabled(index == 0)

    def choose_msa(self):
        names, _ = QtWidgets.QFileDialog.getOpenFileNames(
            self.dialog, "Choose alignments", "", "Alignments (*.a3m *.csv)"
        )
        if names:
            self.msa_files = names
            self.show_msa()

    def choose_output(self):
        name = QtWidgets.QFileDialog.getExistingDirectory(
            self.dialog, "Folder for the runs", self.form.output.text()
        )
        if name:
            self.form.output.setText(name)

    def ask_consent(self, letters):
        """The agreement to send these sequences to the ColabFold server,
        for this run only; None if the user says no."""
        box = QtWidgets.QMessageBox(self.dialog)
        box.setWindowTitle("Send sequences for an alignment?")
        box.setIcon(QtWidgets.QMessageBox.Icon.Question)
        box.setText(
            "Boltz-2 will send %d protein sequence%s to %s, a public server "
            "shared by everyone, to search for an alignment. Nothing else is "
            "sent: no ligands, no structures, no file names.\n\nA sequence "
            "that was sent cannot be taken back."
            % (len(letters), "" if len(letters) == 1 else "s", boltz.SERVER)
        )
        box.setDetailedText(
            "".join(">%d\n%s\n" % (i + 1, s) for i, s in enumerate(letters))
        )
        send = box.addButton(
            "Send sequences", QtWidgets.QMessageBox.ButtonRole.AcceptRole
        )
        own = box.addButton(
            "Use my alignment", QtWidgets.QMessageBox.ButtonRole.ActionRole
        )
        box.addButton(QtWidgets.QMessageBox.StandardButton.Cancel)
        box.exec()
        if box.clickedButton() is own:
            self.form.msa.setCurrentIndex(0)
        if box.clickedButton() is not send:
            return None
        return {
            "destination": boltz.SERVER,
            "sequences": letters,
            "digest": boltz.consent_digest(boltz.SERVER, letters),
            "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }

    def predict(self):
        form, engine = self.form, self.engine()
        if self.running():
            return
        if engine is localfold:
            return self.open_localfold()
        name = form.name.text().strip() or "prediction"
        msa = boltz.MSA_MODES[form.msa.currentIndex()]
        together = form.together.isChecked()
        seed = form.seed.value()
        try:
            program = engine.executable(form.program.currentText().strip())
            if not program:
                raise CmdException("%s is not installed" % engine.NAME)
            chains = boltz.read_chains(form.sequences.toPlainText())
            ligands = boltz.read_ligands(form.ligands.toPlainText())
            consent = None
            if msa == "server":
                consent = self.ask_consent(sorted({s for _, s in chains}))
                if consent is None:
                    form.predictStatus.setText("Nothing was sent.")
                    return
            if not engine.weights_present():
                answer = QtWidgets.QMessageBox.question(
                    self.dialog,
                    "Download the model files?",
                    "%s downloads its model files (%s) to %s before this "
                    "first run. Nothing of your input is sent for that."
                    % (engine.NAME, engine.DOWNLOAD, engine.cache()),
                )
                if answer != QtWidgets.QMessageBox.StandardButton.Yes:
                    return
            self.settings.setValue("tasks/output", form.output.text())
            folder, record = engine.prepare(
                form.output.text(),
                name,
                program,
                chains,
                ligands,
                together,
                msa,
                self.msa_files,
                consent,
                None if seed < 0 else seed,
            )
        except (CmdException, OSError) as exc:
            form.predictStatus.setText(str(exc))
            return
        form.predictStatus.setText("")
        self.start(folder, record, lambda: engine.run(folder, record, self.cancel))

    def open_localfold(self):
        """The input on the clipboard, the page in the browser; never the
        sequences in the address."""
        try:
            chains = boltz.read_chains(self.form.sequences.toPlainText())
        except CmdException as exc:
            self.form.predictStatus.setText(str(exc))
            return
        QtWidgets.QApplication.clipboard().setText(localfold.fasta(chains))
        QtGui.QDesktopServices.openUrl(QtCore.QUrl(localfold.URL))
        self.form.predictStatus.setText(
            "The sequences are on the clipboard: paste them into LocalFold's "
            "sequence box, add ligands there, fold, press Download All, then "
            "Import Result... here."
        )

    def import_result(self):
        name, _ = QtWidgets.QFileDialog.getOpenFileName(
            self.dialog,
            "Import a LocalFold result",
            str(Path.home() / "Downloads"),
            "LocalFold result (*.zip *.pdb *.cif)",
        )
        if not name:
            return
        try:
            folder, record = localfold.import_result(name, self.form.output.text())
        except (CmdException, OSError) as exc:
            self.form.predictStatus.setText(str(exc))
            return
        run = self.add_run(folder, record)
        self.form.pages.setCurrentWidget(self.form.page_runs)
        if record["status"] == "done":
            self.load(run)
        self.show_run()

    # Preparation page

    def show_page(self):
        if self.form.pages.currentWidget() is self.form.page_prepare:
            self.fill_structures()

    def fill_structures(self):
        """The loaded molecules into the Structure list; the chosen one stays."""
        form = self.form
        chosen = form.structure.currentText()
        names = self.cmd.get_object_list()
        with QtCore.QSignalBlocker(form.structure):
            form.structure.clear()
            form.structure.addItems(names)
            if chosen in names:
                form.structure.setCurrentText(chosen)
        if form.structure.currentText() == chosen:
            self.inspect()
        else:
            self.show_structure()

    def show_structure(self):
        """Another structure: the state it shows now is the one proposed."""
        form, name = self.form, self.form.structure.currentText()
        with QtCore.QSignalBlocker(form.structureState):
            form.structureState.setMaximum(
                max(1, self.cmd.count_states("%" + name) if name else 1)
            )
            form.structureState.setValue(self.cmd.get_object_state(name) if name else 1)
        self.inspect()

    def inspect(self):
        """Fill Keep and Findings for the chosen structure and state.
        ponytail: in the GUI thread, 1.0 s for 1AON (59,192 atoms); move it
        to a worker when larger structures are prepared."""
        form = self.form
        self.inspected = name = form.structure.currentText()
        self.found, self.ready = ([], []), False
        form.contents.clear()
        form.findings.clear()
        if name:
            try:
                contents, findings, self.ready = prepare.inspect(
                    name, form.structureState.value(), _self=self.cmd
                )
            except CmdException as exc:
                contents, findings = [], [(exc.message, "")]
            self.found = (contents, findings)
            for text, _ in contents:
                item = QtWidgets.QListWidgetItem(text, form.contents)
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Checked)
            form.findings.addItems(
                [text for text, _ in findings] or ["Nothing that needs a repair."]
            )
        form.preparedName.setPlaceholderText(name + "_prepared" if name else "")
        form.prepareStatus.setText(
            "The copy is a new object; %s is not changed." % name
            if name
            else "Load a structure first."
        )
        form.prepare.setEnabled(self.ready and not self.running())

    def select_finding(self, row=None, zoom=False):
        """The atoms of the chosen finding as (sele)."""
        findings = self.found[1]
        row = self.form.findings.currentRow() if row is None else row
        if 0 <= row < len(findings) and findings[row][1]:
            atoms = "%%%s and (%s)" % (self.inspected, findings[row][1])
            self.cmd.select("sele", atoms)
            if zoom:
                self.cmd.zoom(atoms, 5)

    def prepare(self):
        form = self.form
        if self.running() or not self.inspected:
            return
        options = {
            "obj": self.inspected,
            "state": form.structureState.value(),
            "leave_out": [
                selection
                for row, (_, selection) in enumerate(self.found[0])
                if form.contents.item(row).checkState() != Qt.CheckState.Checked
            ],
            "missing_atoms": form.fixAtoms.isChecked(),
            "hydrogens": form.fixHydrogens.isChecked(),
            "ph": form.ph.value(),
            "nonstandard": form.fixNonstandard.isChecked(),
            "relax": form.relax.isChecked(),
            "name": form.preparedName.text().strip(),
        }
        try:
            folder, record = prepare.start(form.output.text(), options)
        except (CmdException, OSError) as exc:
            form.prepareStatus.setText(str(exc))
            return
        self.start(
            folder,
            record,
            lambda: prepare.run(folder, record, self.cancel, _self=self.cmd),
        )

    # Ligands page

    def show_ligands(self):
        """The count of ligands, the pH fields only where they count, and
        Prepare only with RDKit and something to prepare."""
        form = self.form
        count = len(ligprep.read_text(form.ligandInput.toPlainText()))
        form.ligandCount.setText("%d ligand%s" % (count, "" if count == 1 else "s"))
        by_ph = CHARGES[form.ligandCharges.currentIndex()][1] == "ph"
        for widget in (
            form.label_ligandPh,
            form.ligandPh,
            form.label_ligandPhRange,
            form.ligandPhRange,
        ):
            widget.setEnabled(by_ph)
        missing = importlib.util.find_spec("rdkit") is None
        form.ligandStatus.setText(
            "Ligand preparation needs RDKit: pip install 'pymolish[chem]'"
            if missing
            else "The result is a new group with an object per ligand and a "
            "state per structure. "
            "Charge states follow typical pKa values of common groups, not a "
            "prediction for the molecule: review them."
        )
        form.prepareLigands.setEnabled(
            bool(count) and not missing and not self.running()
        )

    def add_ligand_file(self):
        """The molecules of the chosen files as lines of the box."""
        names, _ = QtWidgets.QFileDialog.getOpenFileNames(
            self.dialog,
            "Add ligands",
            "",
            "Molecules (*.sdf *.sd *.mol *.mol2 *.smi *.smiles *.csv *.txt);;All (*)",
        )
        unread = 0
        for name in names:
            try:
                rows = ligprep.read_file(name)
            except (CmdException, OSError, ValueError) as exc:
                self.form.ligandStatus.setText("%s: %s" % (Path(name).name, exc))
                return
            unread += len([smiles for smiles, _ in rows if not smiles])
            self.form.ligandInput.appendPlainText(
                "\n".join(("%s %s" % row).strip() for row in rows if row[0])
            )
        if unread:
            self.form.ligandStatus.setText(
                "%d molecules could not be read and were not added." % unread
            )

    def prepare_ligands(self):
        form = self.form
        if self.running():
            return
        options = {
            "charges": CHARGES[form.ligandCharges.currentIndex()][1],
            "ph": form.ligandPh.value(),
            "ph_range": form.ligandPhRange.value(),
            "tautomer": form.ligandTautomers.isChecked(),
            "stereo": form.ligandStereo.isChecked(),
            "desalt": form.ligandDesalt.isChecked(),
            "limit": form.ligandMax.value(),
            "conformers": form.ligandConformers.value(),
            "max_weight": form.ligandWeight.value(),
            "name": form.ligandName.text().strip(),
        }
        try:
            folder, record = ligprep.start(
                form.output.text(), form.ligandInput.toPlainText(), options
            )
        except (CmdException, OSError) as exc:
            form.ligandStatus.setText(str(exc))
            return
        self.start(folder, record, lambda: ligprep.run(folder, record, self.cancel))

    def close_ok(self, close):
        """Before quitting: False while a prediction runs. Asks whether to
        stop it; once it has stopped, `close` is called again."""
        if not self.running():
            return True
        if not self.cancel.is_set():
            answer = QtWidgets.QMessageBox.question(
                self.window,
                "Stop the prediction?",
                "A prediction is running. Stop it and quit? Choose No to "
                "keep it running.",
            )
            if answer != QtWidgets.QMessageBox.StandardButton.Yes:
                return False
            self.cancel.set()
        QtCore.QTimer.singleShot(200, close)
        return False

    # Runs page

    def running(self):
        return bool(self.worker and self.worker.isRunning())

    def current(self):
        row = self.form.runs.currentRow()
        return self.runs[row] if 0 <= row < len(self.runs) else None

    def add_run(self, folder, record):
        run = {"folder": folder, "record": record, "started": None, "objects": {}}
        self.runs.append(run)
        self.form.runs.addItem("")
        self.form.runs.setCurrentRow(len(self.runs) - 1)
        return run

    def start(self, folder, record, job):
        """job() runs in a worker thread and returns the finished record."""
        run = self.add_run(folder, record)
        run["started"] = time.monotonic()
        self.cancel.clear()
        self.worker = AsyncFunc(
            job, finishslot=lambda result: self.finished(run, *result)
        )
        self.form.predict.setEnabled(False)
        self.form.prepare.setEnabled(False)
        self.form.prepareLigands.setEnabled(False)
        self.form.pages.setCurrentWidget(self.form.page_runs)
        self.timer.start()
        self.show_run()
        self.worker()

    def finished(self, run, _record, error):
        self.timer.stop()
        run["elapsed"] = time.monotonic() - run["started"]
        if error:
            run["record"].update(status="failed", error=str(error))
        self.fill_programs()  # a new install is in the list; Predict usable again
        self.show_page()  # Prepare usable again, the prepared copy in the list
        self.form.prepare.setEnabled(self.ready)
        self.show_ligands()
        if run["record"]["status"] == "done":
            self.load(run)
        self.show_run()

    def load(self, run):
        """Each prediction of a run into a new object, colored by pLDDT,
        which every engine here writes into the B-factor column (0 to 100).
        Prepared ligands into a new group: an object per ligand, a state
        per structure, the first ligand shown and the others switched off
        (they lie on top of each other)."""
        from pymol.fetching import color_plddt

        record = run["record"] if run else {}
        if record.get("engine") == ligprep.NAME:
            group = self.cmd.get_unused_name(
                record["options"].get("name") or "ligands", 0
            )
            self.cmd.group(group)
            text = Path(run["folder"], ligprep.OUTPUT).read_text()
            for nth, (ligand, records) in enumerate(ligprep.by_ligand(text)):
                name = self.cmd.get_unused_name(self.cmd.get_legal_name(ligand), 0)
                self.cmd.load_raw(records, "sdf", name, zoom=-1 if nth == 0 else 0)
                self.cmd.group(group, name)
                if nth:
                    self.cmd.disable(name)
            run["objects"][ligprep.OUTPUT] = group
            return self.show_run()
        adapter = run and ADAPTERS.get(run["record"].get("engine"))
        if not adapter:
            return
        prefix = adapter.__name__.rsplit(".", 1)[-1]
        for result in adapter.results(run["folder"]):
            name = self.cmd.get_unused_name("%s_%s" % (prefix, result["name"]), 0)
            self.cmd.load(result["structure"], name)
            if self.cmd.count_atoms(name):
                color_plddt(name, _self=self.cmd)
                run["objects"][result["name"]] = name
        self.show_run()

    def open_run(self):
        folder = QtWidgets.QFileDialog.getExistingDirectory(
            self.dialog, "Open a run folder", self.form.output.text()
        )
        if not folder:
            return
        try:
            record = json.loads(Path(folder, "run.json").read_text())
        except (OSError, ValueError) as exc:
            self.form.runInfo.setText("Not a run folder: %s" % exc)
            return
        if record.get("status") in ("prepared", "running"):
            record["status"] = "not finished (interrupted?)"
        adapter = ADAPTERS.get(record.get("engine"))
        record["results"] = adapter.results(folder) if adapter else []
        self.add_run(Path(folder), record)
        self.show_run()

    def show_run(self):
        form = self.form
        for row, run in enumerate(self.runs):
            form.runs.item(row).setText(
                "%s · %s · %s"
                % (run["record"]["name"], run["record"]["status"], _elapsed(run))
            )
        run = self.current()
        active = run is not None and run["record"]["status"] == "running"
        form.busy.setVisible(active)
        form.cancel.setEnabled(active and not self.cancel.is_set())
        form.load.setEnabled(
            bool(
                run
                and (
                    run["record"].get("results")
                    or (run["record"].get("report") or {}).get("structures")
                )
            )
        )
        form.openFolder.setEnabled(run is not None)
        if run is None:
            form.runInfo.setText("No run yet. Predictions you start appear here.")
            form.log.setPlainText("")
            form.pae.clear()
            return
        log = log_tail(Path(run["folder"], "log.txt"))
        if log != form.log.toPlainText():
            form.log.setPlainText(log)
            form.log.verticalScrollBar().setValue(
                form.log.verticalScrollBar().maximum()
            )
        form.runInfo.setText(_info(run, log))
        _show_pae(form.pae, run, self.cmd)


def _elapsed(run):
    if run.get("started") is None:
        return "earlier"
    seconds = run.get("elapsed") or time.monotonic() - run["started"]
    return "%d:%02d" % divmod(int(seconds), 60)


def _info(run, log):
    record = run["record"]
    engine = record.get("engine", "?")
    lines = [
        "<b>%s</b> (%s), %s"
        % (
            html.escape(record["name"]),
            html.escape(" ".join(filter(None, [engine, record.get("version")]))),
            html.escape(record["status"]),
        )
    ]
    if record["status"] == "running":
        stage = next((l for l in reversed(log.splitlines()) if l.strip()), "starting")
        lines.append("Now: " + html.escape(stage[:120]))
    msa = record.get("msa")
    if record.get("external"):
        lines.append("Folded in the browser, then imported; its README says what ran.")
    elif engine in ADAPTERS:
        lines.append(
            "One complex" if record.get("together") else "Each sequence separately"
        )
    if engine in ADAPTERS and not record.get("external"):
        lines.append(
            "Alignment: "
            + {
                "files": "your files",
                "server": "searched on %s (you agreed at %s)"
                % (boltz.SERVER, (record.get("consent") or {}).get("time", "?")),
                "none": "none (single-sequence mode)",
            }.get(msa, "?")
        )
    if record.get("error"):
        lines.append("Error: " + html.escape(record["error"]))
    lines += [html.escape(line) for line in record.get("summary") or ()]
    if run["objects"] and not record.get("results"):
        lines.append("Loaded as " + html.escape(", ".join(run["objects"].values())))
    for result in record.get("results") or ():
        scores = result.get("confidence")
        text = (
            ", ".join(
                "%s %.2f" % (label, scores[key])
                for key, label in SCORES
                if isinstance(scores.get(key), (int, float))
            )
            if scores
            else "confidence not available"
        )
        name = run["objects"].get(result["name"], result["name"])
        lines.append(
            "%s: %s (as %s gives them)" % (html.escape(name), text, html.escape(engine))
        )
    if record.get("results"):
        lines.append("A prediction is a model, not a measured structure.")
    url = QtCore.QUrl.fromLocalFile(str(run["folder"])).toString()
    lines.append('Folder: <a href="%s">%s</a>' % (url, html.escape(str(run["folder"]))))
    return "<br>".join(lines)


def _show_pae(label, run, cmd):
    """Predicted aligned error of the first prediction: 0 Å green, 30 Å
    white, with lines between the chains of the loaded object. Built once
    per result and object: a refresh only shows it again."""
    results = [r for r in run["record"].get("results") or () if r.get("pae")]
    key = results and (results[0]["pae"], run["objects"].get(results[0]["name"]))
    if run.get("pae_key") != key:
        run["pae_key"] = key
        run["pae_pixmap"] = key and _pae_pixmap(results[0], key[1], cmd)
    if not run["pae_pixmap"]:
        label.clear()
        return
    label.setPixmap(run["pae_pixmap"])
    label.setToolTip(
        "Predicted aligned error of %s: green 0 Å to white %d Å or more; "
        "black lines separate chains" % (results[0]["name"], PAE_MAX)
    )


def _pae_pixmap(result, name, cmd, size=PAE_SIDE):
    import numpy

    try:
        path = result["pae"]
        if path.endswith(".json"):  # LocalFold's full_data, a list of rows
            matrix = numpy.array(json.loads(Path(path).read_text())["pae"], float)
        else:
            matrix = numpy.load(path)["pae"]
    except (OSError, KeyError, TypeError, ValueError):
        return None
    if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1] or not len(matrix):
        return None
    n = len(matrix)
    step = max(1, n // size)
    if step > 1:  # the mean of each block: the picture has `size` pixels
        m = n // step * step
        matrix = matrix[:m, :m].reshape(m // step, step, m // step, step).mean((1, 3))
    t = numpy.clip(matrix / PAE_MAX, 0, 1)
    rgb = numpy.ascontiguousarray(
        numpy.stack([t * 255, 100 + t * 155, t * 255], -1).astype(numpy.uint8)
    )
    k = len(t)
    image = QtGui.QImage(rgb.data, k, k, 3 * k, QtGui.QImage.Format.Format_RGB888)
    pixmap = QtGui.QPixmap.fromImage(image.copy()).scaled(
        size,
        size,
        Qt.AspectRatioMode.IgnoreAspectRatio,
        Qt.TransformationMode.FastTransformation,
    )
    sizes = _chain_tokens(cmd, name)
    if sum(sizes) == n:
        painter = QtGui.QPainter(pixmap)
        painter.setPen(QtGui.QColor("black"))
        edge = 0
        for chain in sizes[:-1]:
            edge += chain
            x = round(edge * size / n)
            painter.drawLine(x, 0, x, size)
            painter.drawLine(0, x, size, x)
        painter.end()
    return pixmap


def _chain_tokens(cmd, name):
    """Boltz's tokens per chain: one per residue of a polymer, one per heavy
    atom of anything else. Empty without a loaded object."""
    if not name or not cmd.count_atoms(name):
        return []
    return [
        cmd.count_atoms("%s and chain %s and polymer and guide" % (name, chain))
        + cmd.count_atoms(
            "%s and chain %s and not polymer and not hydro" % (name, chain)
        )
        for chain in cmd.get_chains(name)
    ]
