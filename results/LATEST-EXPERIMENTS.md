# Latest experiments — Sparse audit reference

Coordination: ROA-SPARSE-45777064640

## Historical results

[Original research index (preserved snapshot)](https://github.com/elihu3tz/ring_of_alefbet/blob/3fe759a980d305b8dd94206aba49256103dd2655/results/LATEST-EXPERIMENTS.md).

## User-supplied evidence reference

- REF: `results/LATEST-EXPERIMENTS.md`
- COMMIT: [`a21fd5f39689c5ac1ec73f47b90310861b580499`](https://github.com/elihu3tz/ring_of_alefbet/commit/a21fd5f39689c5ac1ec73f47b90310861b580499)
- BLOB: [`96756907c27db2d47326faf2a38f87dfb3ba61b2`](https://api.github.com/repos/elihu3tz/ring_of_alefbet/git/blobs/96756907c27db2d47326faf2a38f87dfb3ba61b2)
- Workflow blob independently observed at source commit: `88fd91675cc1f4a662c580f696820e35cd7debcd`.
- Baseline run: [45777064640](https://github.com/elihu3tz/ring_of_alefbet/actions/runs/45777064640)
- Sparse run: [45857528724](https://github.com/elihu3tz/ring_of_alefbet/actions/runs/45857528724)

The supplied blob identifier is recorded as a reference at the owner's request. Its contents could not be decoded as UTF-8; its path and association with the source commit have not been independently verified (U). This reference does not assert a successful workflow, a verified upload, or a mathematical proof. No binary payload is executed or substituted for this Markdown file.

## Equality gate — Commit / Blob / Note

```mermaid
flowchart TD
    H["Git Bare Repository"] --> C["Commit"]
    H --> B["Blob"]
    H --> N["Note"]
    C --> G{"Equality Gate"}
    B --> G
    N --> G
    G -->|111| X["FIX · Closed"]
    G -->|000| Y["fix · Closed"]
    G -->|Mixed or U| O["Open"]
    X --> H
    Y --> H
```

Predicate order: C = exact commit object exists; B = exact supplied blob is present in the commit tree; N = native Git note attached to that commit refers to the supplied blob (or is that blob). A zero is a verified absence in the inspected snapshot; unavailable evidence remains U. Closure means the three predicates agree, not that a theorem is proved. Feedback is a recorded observation, not an automatic push or workflow trigger.

Verified remote snapshot: C=1, B=0 (923 tree entries, not truncated), N=0 (all 27 exposed native notes refs inspected; no matching attachment). Gate: **100 / Open**. The Markdown reference above exists but is not itself a native Git note.

Read-only evaluator: [research/roa_equality_gate.py](../research/roa_equality_gate.py). Run with a local bare repository, full commit SHA, and full blob SHA. The caller must fetch the intended notes refs separately to obtain the desired snapshot. Tested on all 27 three-valued combinations and four temporary bare-repository cases.

## CI evidence

[Run 45933900605](https://github.com/elihu3tz/ring_of_alefbet/actions/runs/45933900605), source commit `a21fd5f39689c5ac1ec73f47b90310861b580499`: all 12 jobs completed successfully, including certificate and r3-proof. CI status is separate from the equality gate and is not proof of a Millennium problem. This run predates the gate implementation.
