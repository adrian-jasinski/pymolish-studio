"""
Install folding engines, each into its own environment made with this
Python (3.13 for pymolish), under tasks.engines_dir():

    python -m pymol.tasks.install boltz

./install, install.cmd and the Tasks window run this. The recipes pin what
was tried (docs/plans/41-tasks.md); the model files are fetched at the end,
so a prediction needs no download.
"""

import subprocess
import sys

from . import complete, engine_program, engines_dir
from .esmfold_worker import MODEL, REVISION

TORCH = "torch==2.11.0"
# CUDA 12.8 builds: the oldest that run on RTX 50 cards. macOS takes PyPI's.
TORCH_INDEX = (
    []
    if sys.platform == "darwin"
    else [
        "--index-url",
        "https://download.pytorch.org/whl/cu128",
    ]
)
# Boltz 2.2.1 declares Python < 3.13 and pins versions that have no 3.13
# wheels: numpy, scipy, dm-tree, biopython and gemmi are moved to ones that
# have them; the rest is Boltz's own list.
BOLTZ = [
    "numpy>=2.0,<2.2",
    "numba==0.61.0",
    "hydra-core==1.3.2",
    "pytorch-lightning==2.5.0",
    "rdkit>=2024.3.2",
    "dm-tree==0.1.9",
    "requests==2.32.3",
    "pandas>=2.2.2",
    "types-requests",
    "einops==0.8.0",
    "einx==0.3.0",
    "fairscale==0.4.13",
    "mashumaro==3.14",
    "modelcif==1.2",
    "wandb==0.18.7",
    "click==8.1.7",
    "pyyaml==6.0.2",
    "biopython==1.85",
    "scipy==1.18.1",
    "gemmi==0.6.7",
    "scikit-learn==1.6.1",
    "chembl_structure_pipeline==1.2.2",
]
ENGINES = {
    # name: (pip install argument lists after torch, Python that fetches the models)
    "boltz": (
        [BOLTZ, ["--no-deps", "--ignore-requires-python", "boltz==2.2.1"]],
        "from pathlib import Path; from boltz.main import download_boltz2, "
        "get_cache_path; download_boltz2(Path(get_cache_path()))",
    ),
    "openfold3": (
        [["openfold3==0.5.1"]],
        # its own setup: the parameters (2.3 GB) and Biotite's CCD
        "import os, subprocess, sys; subprocess.run([os.path.join(os.path.dirname("
        "sys.executable), 'setup_openfold'), '--non-interactive'], check=True)",
    ),
    "esmfold": (
        [["transformers==5.24.1", "accelerate==1.16.0"]],
        "from huggingface_hub import snapshot_download; "
        "snapshot_download(%r, revision=%r)" % (MODEL, REVISION),
    ),
}


def steps(engine):
    """The commands that install one engine, in order. An environment that
    was never finished is emptied first."""
    python = str(engine_program(engine, "python"))
    pip = [python, "-m", "pip", "install"]
    packages, fetch = ENGINES[engine]
    venv = [sys.executable, "-m", "venv", str(engines_dir() / engine)]
    if not complete(engine).is_file():
        venv.insert(3, "--clear")
    return [
        venv,
        pip + ["--upgrade", "pip"],
        pip + [TORCH] + TORCH_INDEX,
        *[pip + args for args in packages],
        [python, "-c", fetch],
        [python, "-c", "open(%r, 'w').write(%r)" % (str(complete(engine)), engine)],
    ]


def main(names):
    if getattr(sys, "frozen", False) or not names or set(names) - set(ENGINES):
        print("Usage: python -m pymol.tasks.install %s" % " ".join(ENGINES))
        print("Run it with the Python of a pymolish installed with pip.")
        return 2
    for name in names:
        for args in steps(name):
            print("+ " + subprocess.list2cmdline(args), flush=True)
            try:
                subprocess.run(args, check=True)
            except (OSError, subprocess.CalledProcessError) as exc:
                print("Installing %s stopped: %s" % (name, exc), flush=True)
                return 1
        print("Installed %s in %s" % (name, engines_dir() / name), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
