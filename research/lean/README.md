# FTU / Lean research links (experiment)

This experiment adds **two external Lean repositories** as immutable Git submodule references. No proof files are copied into this repository, no Lean code is executed, and main is unchanged.

## Pinned external commits
- Navier-Stokes: https://github.com/tristanbuckmaster/navier-stokes at `ad53419de079eb8f95f60313473374624a348546`, source in `lean/`; Lean 4.33.1. Formal claims in the project are conditional on external certificate data/computation not contained in that repository.
- Riemann hypothesis (original Alpöge/Claude release): https://github.com/leanprover-community/riemann-hypothesis at `40e56bab026552e089d7afcfeff08d2defb9c005`, branch `original`; mathematical review is ongoing.

Submodule SHA records are **references**, not an endorsement or verification of the theorems. These projects are not assumed to be equivalent or proven connected. A possible shared investigation is to compare proof graphs, statement/axiom dependencies, kernel-checking workflows, and observer outputs without changing the original sources.

FTU status:
- reg: external SHA pins (fixed)
- rem: future independent verification (U)
- execution: NOT_PERFORMED
- payload import: BY_REFERENCE
