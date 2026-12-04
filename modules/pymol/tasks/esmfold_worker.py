"""
ESMFold v1 (Meta's weights facebook/esmfold_v1, MIT) through Hugging Face
transformers. Run with the Python of the esmfold environment, never by
pymolish itself (it imports torch):

    python esmfold_worker.py input.fasta output_folder

For each FASTA record: <name>.pdb (pLDDT 0 to 100 in the B-factor column),
<name>_confidence.json (mean pLDDT, pTM) and <name>_pae.npz. Single
sequences only: no alignment, no ligands, one chain per record.
"""

import json
import sys
from pathlib import Path

MODEL = "facebook/esmfold_v1"
REVISION = "75a3841ee059df2bf4d56688166c8fb459ddd97a"  # pinned: the one tried


def records(path):
    name, letters, found = None, [], []
    for line in Path(path).read_text().splitlines():
        if line.startswith(">"):
            if name:
                found.append((name, "".join(letters)))
            name, letters = line[1:].strip(), []
        elif line.strip():
            letters.append(line.strip())
    if name:
        found.append((name, "".join(letters)))
    return found


def main(fasta, out):
    import numpy
    import torch
    from transformers import AutoTokenizer, EsmForProteinFolding

    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    cuda = torch.cuda.is_available()
    print("Loading %s on %s" % (MODEL, "the GPU" if cuda else "the CPU"), flush=True)
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    model = EsmForProteinFolding.from_pretrained(MODEL, revision=REVISION)
    model.eval()
    if cuda:
        # the language model in half precision, as transformers' own ESMFold
        # example does; the rest of the weights move to the GPU when used, so
        # the model fits a GPU smaller than its 8 GB of weights
        model.esm = model.esm.half()
        from accelerate import cpu_offload

        cpu_offload(model, execution_device=torch.device("cuda"))
    model.trunk.set_chunk_size(64)
    for name, letters in records(fasta):
        print("Folding %s (%d residues)" % (name, len(letters)), flush=True)
        tokens = tokenizer([letters], return_tensors="pt", add_special_tokens=False)
        with torch.no_grad():
            output = model(**tokens)
        # transformers writes pLDDT from 0 to 1 into the B-factor column;
        # AlphaFold DB, Boltz and color_plddt use 0 to 100
        output["plddt"] = output["plddt"] * 100
        pdb = model.output_to_pdb(output)[0]
        plddt = output["plddt"][0, :, 1].float().cpu().numpy()  # CA
        (out / (name + ".pdb")).write_text(pdb)
        scores = {
            "plddt": round(float(plddt.mean()), 2),
            "ptm": round(float(output["ptm"]), 4),
        }
        (out / (name + "_confidence.json")).write_text(json.dumps(scores))
        pae = output["predicted_aligned_error"][0].float().cpu().numpy()
        numpy.savez_compressed(out / (name + "_pae.npz"), pae=pae)
        print(
            "Done %s: mean pLDDT %.1f, pTM %.3f"
            % (name, scores["plddt"], scores["ptm"]),
            flush=True,
        )


if __name__ == "__main__":
    main(*sys.argv[1:3])
