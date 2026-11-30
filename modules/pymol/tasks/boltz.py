"""
Boltz-2 structure prediction (https://github.com/jwohlwend/boltz, MIT),
run as `boltz predict` from its own environment. Tested with boltz 2.2.1.

The input file is JSON, which Boltz reads as YAML; the app needs no YAML
library. Alignments come from files the user chose (copied verbatim into
the run), from the ColabFold server after the user agreed to send the
sequences, or are left out on purpose (single-sequence mode).
"""

import csv
import datetime
import hashlib
import json
import os
import shutil
import threading
from pathlib import Path

from pymol import CmdException
from pymol import sequence as sequences

from . import new_run, run_process, save_record

SERVER = "https://api.colabfold.com"  # Boltz's default --msa_server_url
AMINO = frozenset("ACDEFGHIKLMNPQRSTVWY")
CHAIN_IDS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
MSA_MODES = ("files", "server", "none")


def executable(path=""):
    """The boltz program: the path given, or boltz on PATH; None if neither
    is a file."""
    path = path or shutil.which("boltz") or ""
    return path if path and os.path.isfile(path) else None


def installed(program, package):
    """Version of a package in the environment of the program, read from
    its dist-info folder (no process is started); None if it is not there."""
    venv = Path(program).resolve().parent.parent
    for info in [
        *venv.glob("lib/python*/site-packages/%s-*.dist-info" % package),
        *venv.glob("Lib/site-packages/%s-*.dist-info" % package),
    ]:
        return info.name[len(package) + 1 : -len(".dist-info")]
    return None


def version(program):
    return installed(program, "boltz") or "unknown"


def cache():
    return Path(os.environ.get("BOLTZ_CACHE") or "~/.boltz").expanduser()


def weights_present():
    """True when Boltz-2's model and molecule files are in its cache, so a
    run downloads nothing for them."""
    return (cache() / "boltz2_conf.ckpt").is_file() and (cache() / "mols").is_dir()


def read_chains(text):
    """[(label, sequence)] from FASTA or one bare protein sequence."""
    text = text.strip()
    if not text:
        raise CmdException("Enter a protein sequence or FASTA")
    if not text.startswith(">"):
        text = ">sequence\n" + text
    chains = []
    for row in sequences.read_fasta(text):
        letters = row["sequence"]
        other = sorted(set(letters) - AMINO)
        if other:
            raise CmdException(
                "%s: '%s' is not one of the 20 standard amino acids; "
                "correct the sequence first" % (row["label"], "".join(other))
            )
        chains.append((row["label"], letters))
    return chains


def read_ligands(text):
    """One ligand per line: a SMILES, or CCD:<code> for a component of the
    PDB's chemical component dictionary."""
    ligands = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.upper().startswith("CCD:"):
            code = line[4:].strip().upper()
            if not (0 < len(code) <= 5 and code.isalnum()):
                raise CmdException("'%s' is not a CCD code" % line)
            ligands.append({"ccd": code})
            continue
        if any(c.isspace() for c in line):
            raise CmdException("one SMILES per line, without a name: '%s'" % line)
        try:
            from rdkit import Chem
        except ImportError:
            pass  # Boltz checks it then
        else:
            if Chem.MolFromSmiles(line) is None:
                raise CmdException("not a valid SMILES: '%s'" % line)
        ligands.append({"smiles": line})
    return ligands


def smiles_from_file(path):
    """The SMILES of the first molecule of an SDF or MOL file, with its
    stereochemistry, charges and bond orders (needs RDKit)."""
    try:
        from rdkit import Chem
    except ImportError:
        raise CmdException("reading SDF/MOL needs RDKit: pip install 'pymolish[chem]'")
    molecule = next(iter(Chem.SDMolSupplier(str(path))), None)
    if molecule is None:
        raise CmdException("no valid molecule in %s" % path)
    return Chem.MolToSmiles(molecule)


def alignment_query(path):
    """The first sequence, without gaps, of an A3M file or of Boltz's CSV
    (columns key and sequence, as a server run writes it)."""
    if Path(path).suffix.lower() not in (".a3m", ".csv"):
        raise CmdException("Boltz-2 reads alignments as .a3m or .csv: %s" % path)
    letters = []
    with open(path, errors="replace", newline="") as f:
        if Path(path).suffix.lower() == ".csv":
            row = next(csv.DictReader(f), None) or {}
            letters.append(row.get("sequence") or "")
        else:
            for line in f:
                if line.startswith(">"):
                    if letters:
                        break
                    continue
                letters.append(line.strip())
    query = "".join(letters).replace("-", "").upper()
    if not query:
        raise CmdException("no sequence in %s" % path)
    return query


def jobs(name, chains, ligands, together=True):
    """Boltz inputs: {job name: entity list}. Together: one complex of all
    chains and ligands. Otherwise one job per chain, each with the ligands.
    Identical chains of a complex are one entity with several copies."""
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in name) or "prediction"
    if together:
        groups = [chains]
        names = [safe]
    else:
        groups = [[chain] for chain in chains]
        names = [
            "%s_%s" % (safe, "".join(c if c.isalnum() else "_" for c in label))
            for label, _ in chains
        ]
        if len(set(names)) != len(names):
            raise CmdException("two sequences have the same name; rename one")
    result = {}
    for job, group in zip(names, groups):
        copies = {}  # sequence -> chain ids, in input order
        for _, letters in group:
            copies.setdefault(letters, [])
        ids = iter(CHAIN_IDS)
        try:
            for _, letters in group:
                copies[letters].append(next(ids))
            entities = [
                {"protein": {"id": i, "sequence": s}} for s, i in copies.items()
            ] + [{"ligand": {"id": next(ids), **ligand}} for ligand in ligands]
        except StopIteration:
            raise CmdException("at most %d chains and ligands" % len(CHAIN_IDS))
        result[job] = entities
    return result


def consent_digest(destination, letters):
    """Ties an agreement to send to one destination and these sequences."""
    return hashlib.sha256(
        json.dumps([destination, sorted(set(letters))]).encode()
    ).hexdigest()


def protein_sequences(job_list):
    return sorted(
        {
            e["protein"]["sequence"]
            for ents in job_list.values()
            for e in ents
            if "protein" in e
        }
    )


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
    """A new run folder with the inputs and run.json; returns (folder,
    record). Nothing is started and nothing is sent."""
    if msa not in MSA_MODES:
        raise CmdException("alignment: one of %s" % ", ".join(MSA_MODES))
    job_list = jobs(name, chains, ligands, together)
    letters = protein_sequences(job_list)
    if msa == "server" and (
        not consent or consent.get("digest") != consent_digest(SERVER, letters)
    ):
        raise CmdException("sending the sequences to %s needs your consent" % SERVER)
    alignments = {}
    if msa == "files":
        queries = {alignment_query(path): path for path in msa_files}
        missing = [s for s in letters if s not in queries]
        if missing:
            raise CmdException(
                "no alignment file starts with the sequence %s..." % missing[0][:20]
            )
        alignments = {s: queries[s] for s in letters}
    run = new_run(root, name)
    inputs = run / "input"
    inputs.mkdir()
    copied = {}
    if alignments:  # not in input/: Boltz reads every file there as an input
        (run / "alignments").mkdir()
    for i, (letters_, path) in enumerate(alignments.items()):
        target = run / "alignments" / ("msa_%d%s" % (i, Path(path).suffix.lower()))
        shutil.copyfile(path, target)
        copied[letters_] = str(target)
    for job, entities in job_list.items():
        for entity in entities:
            protein = entity.get("protein")
            if protein and msa != "server":
                protein["msa"] = (
                    copied[protein["sequence"]] if msa == "files" else "empty"
                )
        Path(inputs, job + ".yaml").write_text(
            json.dumps({"version": 1, "sequences": entities}, indent=1)
        )
    args = [program, "predict", inputs, "--out_dir", run / "output", "--write_full_pae"]
    if msa == "server":
        args += ["--use_msa_server", "--msa_server_url", SERVER]
    if seed is not None:
        args += ["--seed", int(seed)]
    if not installed(program, "cuequivariance_torch"):
        # Boltz turns its optional GPU kernels off only on GPUs older than
        # compute capability 8; elsewhere it would fail without them
        args.append("--no_kernels")
    record = {
        "engine": "Boltz-2",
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
        "command": [str(a) for a in args],
        "status": "prepared",
        "created": _now(),
    }
    save_record(run, record)
    return run, record


def run(folder, record, cancel=None):
    """Run a prepared prediction (in a worker thread). Returns the record,
    also saved as run.json: status done, failed or cancelled."""
    cancel = cancel or threading.Event()
    record.update(status="running", started=_now())
    save_record(folder, record)
    try:
        code = run_process(record["command"], Path(folder, "log.txt"), cancel)
    except CmdException as exc:
        code, record["error"] = -1, str(exc)
    found = results(folder)
    record["results"] = found
    missing = [j for j in record["jobs"] if j not in {r["name"] for r in found}]
    if code is None:
        record["status"] = "cancelled"
    elif code or missing:
        record["status"] = "failed"
        record.setdefault(
            "error",
            "boltz exited with code %d" % code
            if code
            else "no structure for %s" % ", ".join(missing),
        )
    else:
        record["status"] = "done"
    record["finished"] = _now()
    save_record(folder, record)
    return record


def results(folder):
    """The top model of each finished prediction: name, structure,
    confidence (the numbers of Boltz's JSON, 0 to 1) and PAE file."""
    found = []
    for path in sorted(Path(folder, "output").glob("boltz_results_*/predictions/*/")):
        name = path.name
        structure = path / ("%s_model_0.cif" % name)
        try:
            if "_atom_site" not in structure.read_text(errors="replace"):
                continue
        except OSError:
            continue
        confidence = path / ("confidence_%s_model_0.json" % name)
        try:
            scores = json.loads(confidence.read_text())
        except (OSError, ValueError):
            scores = None  # unavailable, not zero
        pae = path / ("pae_%s_model_0.npz" % name)
        found.append(
            {
                "name": name,
                "structure": str(structure),
                "confidence": scores,
                "pae": str(pae) if pae.is_file() else None,
            }
        )
    return found


def _now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")
