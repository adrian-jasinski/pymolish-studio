// The core as a Pyodide wheel (plan 40b): load it in Node and check it works.
// Drawing needs WebGL 2 and is checked by the page in pymolish-wasm.
//
//   npm install --no-save pyodide@314.0.8
//   node testing/pyodide/smoke.mjs dist/pymolish-*-wasm32.whl
import { loadPyodide } from "pyodide";
import { resolve } from "node:path";

const py = await loadPyodide();
await py.loadPackage(["numpy", resolve(process.argv[2])]);
py.runPython(`
import pymol2

p = pymol2.SingletonPyMOL()
p.start()
cmd = p.cmd
cmd.load("$PYMOL_DATA/demo/1tii.pdb")
assert cmd.count_atoms("1tii") == 5684, cmd.count_atoms("1tii")
cmd.dss()
assert cmd.count_atoms("ss H") > 1000, cmd.count_atoms("ss H")
cmd.show_as("cartoon")
cmd.save("/tmp/1tii.cif")
assert open("/tmp/1tii.cif").read().count("ATOM") > 5000
cmd.png("/tmp/1tii.png", 200, 150, ray=1)
assert open("/tmp/1tii.png", "rb").read(4) == b"\\x89PNG"
print("pymolish", cmd.get_version()[0], "works in Pyodide")
`);
