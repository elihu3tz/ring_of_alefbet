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

## `lean_setup.R`: ELS receipt check, matching `els-lean.yml`

It runs the same check as the "ELS Lean 3 and 4 receipt" workflow
(`elihu3tz/ring-of-ma`, `.github/workflows/els-lean.yml`):

- Same pinned versions, installed through elan: `leanprover-community/lean:3.51.1` and
  `leanprover/lean4:v4.33.1`.
- It reads the receipt, asserts 4 files, 8 lanes and `payload_execution` false, and builds
  the same `Certificate.lean`: the file and lane bit masks must equal 15 and 255.
  - `Certificate3.lean` uses `nat` / `dec_trivial`.
  - `Certificate4.lean` uses `Nat` / `by decide`.
- Lean 4 is compiled locally.
- Lean 3 is compiled locally if its toolchain installs. If it doesn't, the script reads
  the latest successful `els-lean.yml` run, checks that its `verify (3)` job succeeded,
  downloads the `els-lean-3` artifact, and checks that its `Certificate.lean` matches
  `Certificate3.lean` byte for byte.
- Output lines: `LEAN4=local`, then `LEAN3=local`, `LEAN3=ci:<run id>` or `LEAN3=FAIL`, then
  `ELS_RECEIPT=T; PAYLOAD_EXEC=F` on success.
- Any failed command or failed check stops the script with a non-zero exit. In a notebook
  it raises an error instead.

Settings (environment variables):

- `ELS_RECEIPT`: path to the receipt. Default `els/lean-receipt.json`, so it can run from
  a ring-of-ma checkout.
- `ELS_REPO`: repository that runs the workflow. Default `elihu3tz/ring-of-ma`.
- `GITHUB_TOKEN`: needed for the CI fallback when the `gh` CLI isn't installed.
  Downloading an artifact always needs authentication.

```bash
ELS_RECEIPT=../ring-of-ma/els/lean-receipt.json Rscript lean_setup.R
```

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
- Lean versions: the issue's `3.11.0` and `stable` are replaced by the versions
  `els-lean.yml` pins (3.51.1, 4.33.1).
- Failed commands no longer pass silently: `system(intern = TRUE)` only raised a warning,
  so Rscript exited 0 even when an install failed.
