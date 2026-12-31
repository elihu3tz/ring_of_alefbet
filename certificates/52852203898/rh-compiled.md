# Run certificate: rh-compiled

The Riemann library, from its published compiled files

| | |
|---|---|
| Name | Elihu Atzmoni, Israel |
| Root | `$elihu3tz` |
| Environment | `$els` |
| Issued, UTC | 2026-12-31T00:50:14Z |
| Run | [52852203898](https://github.com/elihu3tz/ring_of_alefbet/actions/runs/52852203898), job 163612394344 |
| Commit | `1e63e8165a2315f3454e25df1773d3ce7e06d313` |
| Started, UTC | 2026-12-30T22:22:34Z |
| Ended, UTC | 2026-12-31T00:36:15Z |
| Job | exit 0 |

Source: Lean source by Levent Alpöge (Anthropic), leanprover-community/riemann-hypothesis at 40e56bab026552e089d7afcfeff08d2defb9c005; compiled files from homeowmorphism/riemann-hypothesis-original at dfb571ff830b527224f1af09b00c7cccfc3b7ab3.

## What the run shows

- The source files are the pinned ones, and none of them holds the word `sorry` or an `axiom` line.
- The five final theorems, `riemannHypothesis` among them, depend on `propext`, `Classical.choice` and `Quot.sound` only, as Lean 4.33.1 reads them from the compiled files.
- `src/Main.lean` was compiled in this run, exit 0. The same file with a wrong proof term is refused, exit 1.

## What it does not show

- The library under `Main.lean` was compiled elsewhere and loaded here. This run did not compile it again and did not replay it through the kernel.
- This is not an independent verification of the proof.

## Lines of the log

```
CHNK|pin|research/lean/riemann-hypothesis=40e56bab026552e089d7afcfeff08d2defb9c005|research/lean/navier-stokes=ad53419de079eb8f95f60313473374624a348546|==
CHNK|rh|source==40e56bab026552e089d7afcfeff08d2defb9c005|added=src/Challenge.lean|files=175187|tree=b41b516b1f7baee4d83ced235ecc71fd43c97695
CHNK|rh|src/Main.lean|md5=3e957bf6a747eead6f5c2a80e8f661ca|sha256=017645ca448f2fd1f6fd5c4c2cb2c6e96e472725be13f6e180ca6e1574360939
CHNK|rh|src/Statements.lean|md5=98d1d918d05d19043752989890a20c6f|sha256=79ef7ca776e42abe1f46caee13ea09bd19f1e2d0b1620d8d5d200258f33b47bf
CHNK|rh|files with the word sorry, Challenge.lean aside=0|sorryAx=0|axiom lines=0
CHNK|rh|lake build --no-build Main|exit=0
'riemannHypothesis' depends on axioms: [propext, Classical.choice, Quot.sound]
'riemannZeta_eq_zero_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'LFunction_ne_zero_of_half_lt_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'LFunction_eq_zero_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'LFunction_eq_zero_re_of_isPrimitive' depends on axioms: [propext, Classical.choice, Quot.sound]
CHNK|rh|axioms|exit=0|md5=da5a321377813cda8d7bd227c35fcdf8|sha256=78c5b0c0bcab4e980170663bbd696076009a7ed6bdcb32d830bd9b0a7cc24609
CHNK|rh|src/Main.lean|compiled here|exit=0
CHNK|rh|Main.lean with the wrong proof term|exit=1
```
