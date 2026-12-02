"""
ESMFold v1 (Meta, weights facebook/esmfold_v1, MIT) through Hugging Face
transformers, in its own environment (`python -m pymol.tasks.install
esmfold`). One protein chain per prediction, no alignment, no ligands. The
environment's Python runs esmfold_worker.py beside this file.
"""

import json
import os
import threading
from pathlib import Path

from pymol import CmdException

from . import _now, installed, new_run, save_record
from . import programs as found_programs
from . import run as run_job
from .esmfold_worker import MODEL, REVISION

WORKER = Path(__file__).with_name("esmfold_worker.py")
NAME = "ESMFold v1"
PROGRAM = "python"  # of an environment with transformers and torch
DOWNLOAD = "about 8.4 GB from huggingface.co"
LIGANDS = COMPLEX = False
MSA_MODES = ("none",)


def programs():
    """Every Python with ESMFold's packages found on this computer, the
    installed one first."""
    return found_programs("esmfold", PROGRAM, ("transformers", "torch"))


def executable(path=""):
    """The Python of the ESMFold environment."""
    path = path or next(iter(programs()), "")
    return path if os.path.isfile(path) else None


def version(program):
    return "transformers %s" % (installed(program, "transformers") or "?")


def cache():
    hub = (
        os.environ.get("HF_HUB_CACHE")
        or Path(os.environ.get("HF_HOME") or "~/.cache/huggingface").expanduser()
        / "hub"
    )
    return Path(hub) / ("models--" + MODEL.replace("/", "--"))


def weights_present():
    return (cache() / "snapshots" / REVISION / "pytorch_model.bin").is_file()


def prepare(
    root,
    name,
    program,
    chains,
    ligands,
    together=True,
    msa="none",
    msa_files=(),
    consent=None,
    seed=None,
):
    """A new run folder with input.fasta; one job per chain."""
    if ligands:
        raise CmdException(
            "ESMFold folds proteins only: remove the ligands, or use Boltz-2"
        )
    if together and len(chains) > 1:
        raise CmdException(
            "ESMFold here folds one chain at a time: choose Each sequence separately"
        )
    if msa != "none":
        raise CmdException("ESMFold uses no alignment")
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in name) or "prediction"
    jobs = {}
    for label, letters in chains:
        job = (
            safe
            if len(chains) == 1
            else "%s_%s" % (safe, "".join(c if c.isalnum() else "_" for c in label))
        )
        if job in jobs:
            raise CmdException("two sequences have the same name; rename one")
        jobs[job] = letters
    folder = new_run(root, name)
    fasta = folder / "input.fasta"
    fasta.write_text("".join(">%s\n%s\n" % item for item in jobs.items()))
    record = {
        "engine": NAME,
        "program": str(program),
        "version": version(program),
        "model": "%s@%s" % (MODEL, REVISION[:7]),
        "name": name,
        "jobs": list(jobs),
        "chains": [list(c) for c in chains],
        "ligands": [],
        "together": False,
        "msa": "none",
        "seed": None,
        "command": [str(program), str(WORKER), str(fasta), str(folder / "output")],
        "status": "prepared",
        "created": _now(),
    }
    save_record(folder, record)
    return folder, record


def run(folder, record, cancel=None):
    return run_job(folder, record, results, cancel or threading.Event())


def results(folder):
    found = []
    for structure in sorted(Path(folder, "output").glob("*.pdb")):
        name = structure.stem
        if "ATOM" not in structure.read_text(errors="replace"):
            continue
        try:
            scores = json.loads(
                structure.with_name(name + "_confidence.json").read_text()
            )
        except (OSError, ValueError):
            scores = None
        pae = structure.with_name(name + "_pae.npz")
        found.append(
            {
                "name": name,
                "structure": str(structure),
                "confidence": scores,
                "pae": str(pae) if pae.is_file() else None,
            }
        )
    return found
