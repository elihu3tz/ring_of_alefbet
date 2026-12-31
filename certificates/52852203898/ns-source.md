# Run certificate: ns-source

The Navier–Stokes package, compiled from source for 45 minutes

| | |
|---|---|
| Name | Elihu Atzmoni, Israel |
| Root | `$elihu3tz` |
| Environment | `$els` |
| Issued, UTC | 2026-12-31T00:50:14Z |
| Run | [52852203898](https://github.com/elihu3tz/ring_of_alefbet/actions/runs/52852203898), job 163612393735 |
| Commit | `1e63e8165a2315f3454e25df1773d3ce7e06d313` |
| Started, UTC | 2026-12-30T22:22:49Z |
| Ended, UTC | 2026-12-30T23:10:34Z |
| Job | exit 0 |

Source: Lean source by Levent Alpöge and Tristan Buckmaster, tristanbuckmaster/navier-stokes at ad53419de079eb8f95f60313473374624a348546.

## What the run shows

- The nine statement files were compiled in this run, exit 0.
- 854 compiled files were present when the 45 minutes ended, out of 2,271 Lean files, with no error line.

## What it does not show

- The statement files state their theorems with `sorry`, by design. The proofs are in `Solution.lean`, and `lake build Solution` was stopped by the time limit, exit 124.
- The numerical certificate that the paper relies on is not in the package and was not checked.

## Lines of the log

```
CHNK|pin|research/lean/riemann-hypothesis=40e56bab026552e089d7afcfeff08d2defb9c005|research/lean/navier-stokes=ad53419de079eb8f95f60313473374624a348546|==
CHNK|ns-source|Challenge CertificateChallenge CoerciveChallenge ExtendedCertificateChallenge ExtendedCoerciveChallenge FractionalChallenge FractionalCertificateChallenge FractionalCellSystemChallenge CellLayerChallenge|compiled here|exit=0
CHNK|ns-source|lake build Solution|box=2700s|exit=124|compiled=854|lean files=2271|error lines=0|sorry lines=0
```
