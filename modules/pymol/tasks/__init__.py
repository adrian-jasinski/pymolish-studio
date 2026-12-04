"""
Tasks: runs of separately installed tools (docs/plans/41-tasks.md). Run
folders, a JSON record and one external process. No Qt and no model library
is imported here; each tool runs from its own environment.
"""

import datetime
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from pymol import CmdException

STATES = ("running", "done", "failed", "cancelled")


def engines_dir():
    """Where `python -m pymol.tasks.install` puts each engine's environment."""
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local"
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    return Path(base) / "pymolish-studio" / "engines"


def complete(engine):
    """The marker the last install step writes: without it an environment may
    hold half-written files from an interrupted install."""
    return engines_dir() / engine / "pymolish-installed.txt"


def programs(engine, program, packages=()):
    """Every copy of an engine's program found on this computer, as paths:
    the environment `python -m pymol.tasks.install` made first, then PATH,
    then conda environments. A copy counts only with `packages` in its
    environment. File checks only: no process is started."""
    name = program + (".exe" if os.name == "nt" else "")
    # ponytail: conda on Windows keeps python.exe in the environment's root,
    # which is not looked at; such a Python is chosen by its path
    sub = "Scripts" if os.name == "nt" else "bin"
    folders = [engine_program(engine, program).parent] * complete(engine).is_file()
    folders += os.get_exec_path()
    try:  # conda, mamba and micromamba list their environments here
        listed = (Path.home() / ".conda" / "environments.txt").read_text()
    except OSError:
        listed = ""
    folders += [Path(line.strip(), sub) for line in listed.splitlines() if line.strip()]
    folders += [env / sub for env in sorted(Path.home().glob("*/envs/*"))]
    found = []
    for folder in folders:
        path = Path(folder, name)
        if (
            str(path) not in found
            and path.is_file()
            and os.access(path, os.X_OK)
            and all(installed(path, package) for package in packages)
        ):
            found.append(str(path))
    return found


def engine_program(engine, program):
    """A program of an engine environment, e.g. ("boltz", "python")."""
    folder = engines_dir() / engine
    if os.name == "nt":
        return folder / "Scripts" / (program + ".exe")
    return folder / "bin" / program


def installed(program, package):
    """Version of a package in the environment of the program, read from
    its dist-info folder (no process is started); None if it is not there."""
    # as given first: a venv's python is a link out of the venv
    for venv in (
        Path(program).absolute().parent.parent,
        Path(program).resolve().parent.parent,
    ):
        for info in [
            *venv.glob("lib/python*/site-packages/%s-*.dist-info" % package),
            *venv.glob("Lib/site-packages/%s-*.dist-info" % package),
        ]:
            return info.name[len(package) + 1 : -len(".dist-info")]
    return None


def new_run(root, name):
    """A new, empty folder <root>/<date>-<time>-<name>."""
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)[:40]
    stem = time.strftime("%Y%m%d-%H%M%S-") + (safe or "run")
    for i in range(100):
        path = Path(root).expanduser() / (stem + ("-%d" % i if i else ""))
        try:
            path.mkdir(parents=True)
            return path
        except FileExistsError:
            continue
    raise CmdException("cannot create a run folder in %s" % root)


def save_record(run, record):
    """run.json, replaced whole, so a reader never sees half a file."""
    temporary = Path(run, "run.json.tmp")
    temporary.write_text(json.dumps(record, indent=1))
    os.replace(temporary, Path(run, "run.json"))


def run_process(args, log, cancel, env=None):
    """Run args (a list, never a shell line) with its output into the file
    log. Stops the process and its children when cancel is set. Returns the
    exit code, None when cancelled."""
    with open(log, "ab") as out:
        try:
            process = subprocess.Popen(
                [str(a) for a in args],
                stdin=subprocess.DEVNULL,
                stdout=out,
                stderr=subprocess.STDOUT,
                env=env,
                start_new_session=os.name != "nt",
                creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
            )
        except OSError as exc:
            raise CmdException("cannot start %s: %s" % (args[0], exc)) from exc
        while True:
            try:
                return process.wait(timeout=0.2)
            except subprocess.TimeoutExpired:
                if cancel.is_set():
                    kill_tree(process)
                    process.wait()
                    return None


def run(folder, record, results, cancel):
    """Run a prepared record["command"] (in a worker thread) with its output
    in log.txt; `results(folder)` lists what it made. The record, also saved
    as run.json, ends done, failed or cancelled: done only when every job of
    record["jobs"] has a structure."""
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
            "%s exited with code %d" % (Path(record["command"][0]).name, code)
            if code
            else "no structure for %s" % ", ".join(missing),
        )
    else:
        record["status"] = "done"
    record["finished"] = _now()
    save_record(folder, record)
    return record


def _now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def kill_tree(process):
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/PID", str(process.pid), "/T", "/F"],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def log_tail(log, size=20000):
    """The end of a log, with progress bars (\\r) reduced to their last
    state."""
    try:
        with open(log, "rb") as f:
            f.seek(max(0, os.path.getsize(log) - size))
            text = f.read().decode(errors="replace")
    except OSError:
        return ""
    return "\n".join(line.rstrip("\r").rsplit("\r", 1)[-1] for line in text.split("\n"))
