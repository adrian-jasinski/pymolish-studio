"""
OpenFold3 (https://github.com/aqlaboratory/openfold-3, Apache-2.0; an
AlphaFold3 reproduction, not the AlphaFold2 one called OpenFold) in its own
environment (`python -m pymol.tasks.install openfold3`), run as
`run_openfold predict`. Tried with openfold3 0.5.1 and its default
parameters, of3-ob-2025-06-30-174k. Proteins with ligands, alignment from
A3M files, the ColabFold server or none; the low-memory preset, so it fits
an 8 GB card.
"""

import json
import os
import shutil
import threading
from pathlib import Path

from pymol import CmdException

from . import _now, installed, new_run, save_record
from . import programs as found_programs
from . import run as run_job
from .boltz import SERVER, alignment_query

NAME = "OpenFold3"
PROGRAM = "run_openfold"
DOWNLOAD = "about 2.3 GB from OpenFold3's AWS bucket"
LIGANDS = COMPLEX = True
MSA_MODES = ("files", "server", "none")


def programs():
    """Every run_openfold found on this computer, the installed one first."""
    return found_programs("openfold3", PROGRAM)


def executable(path=""):
    path = path or next(iter(programs()), "")
    return path if os.path.isfile(path) else None


def version(program):
    return installed(program, "openfold3") or "?"


def cache():
    return Path(os.environ.get("OPENFOLD_CACHE") or "~/.openfold3").expanduser()


def weights_present():
    return any(cache().glob("*.pt"))


def prepare(
    root,
    name,
    program,
    chains,
    ligands,
    together=True,
    msa="files",
    msa_files=(),
    consent=None,
    seed=None,
):
    """A new run folder with query.json and runner.yml; nothing is sent."""
    from .boltz import consent_digest, jobs

    job_list = jobs(name, chains, ligands, together)
    letters = sorted({s for _, s in chains})
    if msa == "server" and (
        not consent or consent.get("digest") != consent_digest(SERVER, letters)
    ):
        raise CmdException("sending the sequences to %s needs your consent" % SERVER)
    alignments = {}
    if msa == "files":
        queries = {}
        for path in msa_files:
            if Path(path).suffix.lower() != ".a3m":
                raise CmdException("OpenFold3 reads alignments as .a3m: %s" % path)
            queries[alignment_query(path)] = path
        missing = [s for s in letters if s not in queries]
        if missing:
            raise CmdException(
                "no alignment file starts with the sequence %s..." % missing[0][:20]
            )
        alignments = {s: queries[s] for s in letters}
    folder = new_run(root, name)
    copied = {}
    if alignments:
        (folder / "alignments").mkdir()
    for i, (letters_, path) in enumerate(alignments.items()):
        copied[letters_] = str(folder / "alignments" / ("msa_%d.a3m" % i))
        shutil.copyfile(path, copied[letters_])
    queries = {}
    for job, entities in job_list.items():
        query = []
        for entity in entities:
            if "protein" in entity:
                chain = {
                    "molecule_type": "protein",
                    "chain_ids": entity["protein"]["id"],
                    "sequence": entity["protein"]["sequence"],
                }
                if msa == "files":
                    chain["main_msa_file_paths"] = [copied[chain["sequence"]]]
            else:
                ligand = entity["ligand"]
                chain = {"molecule_type": "ligand", "chain_ids": ligand["id"]}
                if "ccd" in ligand:
                    chain["ccd_codes"] = ligand["ccd"]
                else:
                    chain["smiles"] = ligand["smiles"]
            query.append(chain)
        queries[job] = {"chains": query, "use_msas": msa != "none"}
    Path(folder, "query.json").write_text(json.dumps({"queries": queries}, indent=1))
    runner = {
        "model_update": {"presets": ["predict", "low_mem"]},
        "msa_computation_settings": {"server_url": SERVER},
    }
    if seed is not None:
        runner["experiment_settings"] = {"seeds": [int(seed)]}
    # JSON is YAML: the app needs no YAML library
    Path(folder, "runner.yml").write_text(json.dumps(runner, indent=1))
    record = {
        "engine": NAME,
        "program": str(program),
        "version": version(program),
        "name": name,
        "jobs": list(job_list),
        "chains": [list(c) for c in chains],
        "ligands": ligands,
        "together": together,
        "msa": msa,
        "msa_files": {s: str(p) for s, p in alignments.items()},
        "consent": consent if msa == "server" else None,
        "seed": seed,
        "command": [
            str(program),
            "predict",
            "--query-json",
            str(folder / "query.json"),
            "--runner-yaml",
            str(folder / "runner.yml"),
            "--use-msa-server",
            "true" if msa == "server" else "false",
            "--output-dir",
            str(folder / "output"),
        ],
        "status": "prepared",
        "created": _now(),
    }
    save_record(folder, record)
    return folder, record


def run(folder, record, cancel=None):
    return run_job(folder, record, results, cancel or threading.Event())


def results(folder):
    """Per query the sample OpenFold3 ranks best: structure, its aggregated
    scores and the file with its PAE."""
    found = []
    output = Path(folder, "output")
    for query in sorted(output.iterdir()) if output.is_dir() else ():
        best = None  # msas/ and files have no seed_* samples
        for aggregated in query.glob("seed_*/*_confidences_aggregated.json"):
            stem = aggregated.name[: -len("_confidences_aggregated.json")]
            structure = aggregated.with_name(stem + "_model.cif")
            try:
                scores = json.loads(aggregated.read_text())
                rank = float(scores["sample_ranking_score"])
                if "_atom_site" not in structure.read_text(errors="replace"):
                    continue
            except (OSError, ValueError, KeyError, TypeError):
                continue
            if best is None or rank > best[0]:
                pae = aggregated.with_name(stem + "_confidences.json")
                best = (rank, structure, scores, pae)
        if best:
            found.append(
                {
                    "name": query.name,
                    "structure": str(best[1]),
                    "confidence": {
                        k: v
                        for k, v in best[2].items()
                        if not isinstance(v, (dict, list))
                    },
                    "pae": str(best[3]) if best[3].is_file() else None,
                }
            )
    return found
