# Colab & C-Shell Runner

From issue #72. `Code.gs` is a Google Apps Script bound to a Google Sheet. It adds a
"🚀 Colab & C-Shell Runner" menu and sidebar, and writes three files into a new
time-stamped folder under `Colab_CShell_Runs/` in Google Drive:

- `run_pipeline.tcsh`: a tcsh wrapper with the hex7 colour palette. It compiles the
  `.py` files to `.pyc` and runs `run_pipeline.pyc`.
- `run_pipeline.py`: the pipeline (gate/clock model, complex phasors, HDF5 relational store).
- `atzmoni_equivalence_pipeline.ipynb`: a Colab notebook that installs tcsh, runs a
  `%%script tcsh` cell, writes the pipeline with `%%writefile`, compiles it and runs the `.pyc`.

`lean_setup.R` is the R-kernel Lean 3 / Lean 4 snippet that was pasted into the middle
of the script in the issue. It is kept here as a separate file.

Run the exported package locally:

```tcsh
chmod +x run_pipeline.tcsh
./run_pipeline.tcsh
```

## Changes from the issue text

- Restored the missing `function exportCShellPackageToDrive()` header and its folder
  creation (`getOrCreateFolder_`).
- Moved the R/Lean snippet out of the JavaScript into `lean_setup.R`.
- `%%csh` is not a Colab cell magic: it is now `%%script tcsh`, and that cell is actually
  added to the notebook (before, it was defined but never used).
- The notebook writes the pipeline once with `%%writefile` instead of embedding a second
  `'''`-escaped copy.
- tcsh: check `which python3` before capturing its output, because `$status` after a
  backtick substitution in `set` is unreliable.
- Lean: `elan run <toolchain> lean <file>` (the `lean` command was missing), plus valid
  Lean syntax (`/\`, `->`, `fun h, ...` in Lean 3, `fun h => ...` in Lean 4).
