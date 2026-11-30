"""
Tasks: runs of separately installed tools (docs/plans/41-tasks.md). Run
folders, a JSON record and one external process. No Qt and no model library
is imported here; each tool runs from its own environment.
"""

import json
import os
import signal
import subprocess
import time
from pathlib import Path

from pymol import CmdException

STATES = ("running", "done", "failed", "cancelled")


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
