"""
LocalFold (https://localfold.org; code Beerware, model weights under their
own licenses) folds in the user's browser on WebGPU. Tasks opens the page,
puts the input on the clipboard as FASTA and imports what the page's
"Download All" saves: a zip in the AlphaFold 3 server's layout, with the
structure as <name>_model_0.pdb. Read from LocalFold's web/fold-archive.js
at commit f98fc00 (2026-11-18).
"""

import json
import shutil
import stat
import zipfile
from pathlib import Path, PurePosixPath

from pymol import CmdException

from . import new_run, save_record

NAME = "LocalFold"
URL = "https://localfold.org/"
MAX_MEMBERS = 5000
MAX_BYTES = 2 << 30  # unpacked; an archive of one fold is a few MB


def _check_member(info):
    """Refuse anything that would land outside the run folder or is not a
    plain file."""
    name = info.filename
    parts = PurePosixPath(name).parts
    if (
        not parts
        or name.startswith(("/", "\\"))
        or "\\" in name
        or ":" in name
        or ".." in parts
        or stat.S_ISLNK(info.external_attr >> 16)
    ):
        raise CmdException("unsafe file name in the archive: %r" % name)


def import_result(path, root):
    """A LocalFold archive (.zip), or one .pdb/.cif it saved, into a new run
    folder. Nothing in it is run. Returns (folder, record)."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in (".zip", ".pdb", ".cif"):
        raise CmdException("choose LocalFold's .zip, or a .pdb or .cif file")
    if suffix == ".zip":
        try:
            archive = zipfile.ZipFile(path)
        except (OSError, zipfile.BadZipFile) as exc:
            raise CmdException("not a readable zip: %s" % exc) from exc
        with archive:
            members = archive.infolist()
            if len(members) > MAX_MEMBERS:
                raise CmdException("the archive has %d files" % len(members))
            if sum(m.file_size for m in members) > MAX_BYTES:
                raise CmdException("the archive unpacks to more than 2 GB")
            for info in members:
                _check_member(info)
            folder = new_run(root, "localfold_" + path.stem)
            try:
                archive.extractall(folder / "output")
            except (OSError, zipfile.BadZipFile) as exc:
                raise CmdException("cannot unpack %s: %s" % (path.name, exc)) from exc
    else:
        folder = new_run(root, "localfold_" + path.stem)
        (folder / "output").mkdir()
        shutil.copyfile(path, folder / "output" / path.name)
    found = results(folder)
    record = {
        "engine": NAME,
        "name": path.stem,
        "version": model(folder),
        "source": str(path),
        "external": "folded in the browser; imported here",
        "results": found,
        "status": "done" if found else "failed",
    }
    if not found:
        record["error"] = "no structure with atoms in %s" % path.name
    save_record(folder, record)
    return folder, record


def model(folder):
    """The model the archive's README names, else "unknown"."""
    for readme in Path(folder, "output").rglob("README.md"):
        for line in readme.read_text(errors="replace").splitlines():
            if line.startswith("- model: "):
                return line[len("- model: ") :].strip()[:100]
    return "unknown"


def results(folder):
    """Each structure: its scores (as LocalFold wrote them) and PAE file."""
    found = []
    output = Path(folder, "output")
    for structure in sorted(output.rglob("*")):
        if structure.suffix.lower() not in (".pdb", ".cif"):
            continue
        name = structure.stem
        if name.endswith("_model_0"):
            name = name[: -len("_model_0")]
        elif any(output.rglob("*_model_0.pdb")):
            continue  # ensembles and per-model copies of an archive
        try:
            text = structure.read_text(errors="replace")
        except OSError:
            continue
        if "ATOM" not in text and "HETATM" not in text and "_atom_site" not in text:
            continue
        summary = structure.with_name(name + "_summary_confidences_0.json")
        try:
            scores = json.loads(summary.read_text())
        except (OSError, ValueError):
            scores = None
        full = structure.with_name(name + "_full_data_0.json")
        found.append(
            {
                "name": name,
                "structure": str(structure),
                "confidence": scores,
                "pae": str(full) if full.is_file() else None,
            }
        )
    return found


def fasta(chains):
    """The input as FASTA: pasted into LocalFold it fills one row per chain."""
    return "".join(">%s\n%s\n" % (label, letters) for label, letters in chains)
