# Latest successful experiments — Ring of Alefbet

**Experiment owner:** elihu3tz. Published from experiment branch to main at the owner's request, 2026-11-26T05:44:36.102Z UTC.

The files in this directory are byte-for-byte Git blob copies of the experiment records. No numerical results or certificates have been changed. Original third-party research attribution remains unchanged.

## Results

| Experiment | Result | Evidence |
|---|---|---|
| Canonical flow | 30/30, max residual 2.28987778427836e-06 | [Summary](canonical-flow-summary.json), [JSONL](canonical-flow-results.jsonl), [run 45760320377](https://github.com/elihu3tz/ring_of_alefbet/actions/runs/45760320377) |
| Pinned room input | 30/30 | [Summary](canonical-flow-room-summary.json), [JSONL](canonical-flow-room-results.jsonl), [run 45761081692](https://github.com/elihu3tz/ring_of_alefbet/actions/runs/45761081692) |
| Reverse order | 30/30 | [Summary](canonical-flow-reverse-summary.json), [JSONL](canonical-flow-reverse-results.jsonl), [run 45761581625](https://github.com/elihu3tz/ring_of_alefbet/actions/runs/45761581625) |
| Bounded Lean 3 / Lean 4 retry | 120/120 numerical checks and 4/4 integer certificates (all exit 0) | [Run 45762373574 summary](runs/45762373574/canonical-flow-parallel-summary.json), [four lane records](runs/45762373574/parallel-lanes/), [Actions log](https://github.com/elihu3tz/ring_of_alefbet/actions/runs/45762373574) |
| Symbolic transcendental flow | 40/40 exact-zero checks, 0 unresolved | [Summary](transcendental-vortex-summary.json), [JSONL](transcendental-vortex.jsonl), [run 45762844218](https://github.com/elihu3tz/ring_of_alefbet/actions/runs/45762844218) |

## Historical observations (preserved separately)

The original parallel run 45762120767 had 120/120 numerical passes but only 2/4 certificate passes (Lean 3 exit 1). A later collection of that older run rewrote the shared summary path on the experiment branch after the successful retry. Both records are now preserved under run-specific directories: [original run](runs/45762120767/canonical-flow-parallel-summary.json) and [successful retry](runs/45762373574/canonical-flow-parallel-summary.json). The later symbolic rerun repeated 40/40 but its record step reported exit 1 because there were no changes to commit; the existing result is preserved.

Source snapshots: `3addbfb6f3f1525290d84092057dfea7f83f1f3b` (latest experiment record) and `f424d8cf1327a8ad761039500656f145f8b97f8d` (successful bounded retry). See [attribution](ATTRIBUTION.md). The Lean certificates check integer bounds on reported numerical measurements and ordering, not a proof of the Navier–Stokes PDE. The symbolic identities also do not prove global existence or physical turbulence transitions.

## Riemann finite numerical benchmark — 26 November 2026

Owned by elihu3tz. Run 45764322780, attempt 1, source commit `912f0ef490de2964e7fc2518fad48d0885e7ad88`, result commit `4041da692ceac8e30a142bb13284e8be347a543c`.

- [Result summary](riemann/runs/45764322780/attempt-1/summary.json) — 30/30 forward + 30/30 reverse; Lean 4 certificate exits 0 and 0; canonical SHA-256 matches.
- [GitHub Actions log](https://github.com/elihu3tz/ring_of_alefbet/actions/runs/45764322780)
- [Benchmark source](https://github.com/elihu3tz/ring_of_alefbet/blob/912f0ef490de2964e7fc2518fad48d0885e7ad88/research/riemann/finite_benchmark.py)

These are finite numerical checks on selected known zeros, with integer checks on reported measurements in Lean. They do not establish the Riemann Hypothesis or verify the published proof.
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

## Current gate — XOR / NOT / NAND (supersedes equality gate above)

```mermaid
flowchart TD
    H["Git Bare Repository"] --> C["Commit"]
    H --> N["Git Note"]
    N --> C
    N --> B["Blob"]
    B --> P["Git Pack"]
    C --> A{"Commit exists?"}
    B --> D{"Blob exists?"}
    N --> E{"Link valid?"}
    A --> X{{XOR}}
    D --> X
    X --> NX{{NOT}}
    A --> G{{NAND}}
    D --> G
    E --> G
    NX --> G
    G -->|0| T["FIX · Closed"]
    G -->|1 or U| F["fix · Open"]
    T -->|Reference| H
    F -->|Recheck| H
```

A=C (exact commit object), D=B (exact blob object, loose or packed), E=N (native note attached to commit referencing the blob, both endpoints verified). Membership in the commit tree and pack index membership are separately reported; neither replaces the note predicate. NAND = NOT(C NAND B NAND N NAND NOT(C XOR B)), with U propagated using three-valued logic. Only 111 closes; 000 no longer closes. A confirmed zero forces NAND=1; an unresolved NAND stays U/open. Reference/Recheck are output labels, not automatic remote writes or executions.

Remote observation at update: C=1; B=U (binary retrieval failed UTF-8 decoding, no independent object verification); N=0 (27 exposed native notes trees inspected, no note attached to the target commit). XOR=U, NOT_XOR=U, NAND=1, **fix · Open**. Pack membership=U remotely. The older tree-membership result B=0 used a different predicate and is preserved above. No native note or binary data was invented.

The revised read-only evaluator was tested on all 27 logic inputs and six temporary bare-repository checks, including a packed blob and a valid note pointing to a blob outside the commit tree. CI remains independent.

## Complementary feedback loop — NOT(NAND)

```mermaid
flowchart TD
    H["Git Bare Repository"] --> G{{NAND}}
    G -->|0| F["FIX · Closed"]
    G --> I{{NOT}}
    I -->|0| R["FIX_INVERSE · Closed"]
    I -->|1 or U| W["Inverse · Open"]
    F -->|Reference| H
    R -->|Record recheck| H
    W -->|Await evidence| H
```

Define inverse output Q = NOT(NAND), preserving NOT(U)=U. Inverse closure (Q=0) records a determined primary open condition; it does not validate the original link. Primary closure and inverse closure cannot both be true in the same evaluation. Any unresolved input remains reported even when a known zero determines the NAND output. A snapshot of C=1, B=U, N=0 gives NAND=1 and Q=0, thus primary open and inverse feedback closed (recheck recorded); B remains unverified. Feedback edges are reported states only, not an automatic workflow trigger, ref update, or repeated execution.

Tested independently on 27 input combinations and two temporary bare-repository native-note cases. No mathematical proof is asserted.

## Final HOT closure — bitwise NOT (supersedes prior scalar inverse closure)

```mermaid
flowchart TD
    A["111 · HOT-3 · FIX CLOSED"] --> N{{NOT all three bits}}
    N --> B["000 · HOT-0 · fix CLOSED"]
    B --> M{{NOT all three bits}}
    M --> A
```

- FIX = 111 = HOT-3 = CLOSED.
- fix = 000 = HOT-0 = CLOSED.
- HOT-1, HOT-2 and any input containing U remain Open.
- NOT(HOT-k) = HOT-(3-k) for fully resolved inputs; NOT(U)=U per bit.
- The forward NAND checks original bits; the inverse NAND checks all three complemented bits. A scalar NOT(NAND) alone is not sufficient to close the inverse circuit.
- The current recorded remote snapshot 1U0 maps to 0U1, so both closure checks remain open (no false inverse closure).

All 27 combinations passed tests including NOT(NOT(bits)) = bits, complementary HOT counts and mutually exclusive closure. This is a state-classification circuit, not a proof and not an automatic Git/CI trigger.

## Bug classification — Boolean NOT

Canonical mapping: `NOT(true) = false`, `NOT(false) = true`, `NOT(U) = U`. A confirmed defect (bug_present=true) is marked bug_free=false. Unknown root cause remains U. A failed CI job is marked ci_pass=false, not automatically bug_present=true. Do not reinterpret failures as successful checks or change raw GitHub run conclusions.

Verified CI observations:
- Run 45948616372: 13 failed jobs, zero successful; ci_pass=false, root_cause=U.
- Run 45949012032: two failed jobs, zero successful; ci_pass=false, root_cause=U.
- Run 45933900605: 12 successful jobs; ci_pass=true for that run only.
- The exposed open GitHub issue list filtered by the bug label was empty; this does not establish that the repository has no defects.

HOT closure is a separate logical classification; NOT does not overwrite evidence or establish mathematical proof.

## MOS/FET parallel π modes — direct-current measurement reference

Recorded 2026-11-27 at the owner's request.

The two Git join refs are verified:
- π (half turn): `refs/join/pi` = `f23992a5d25ffb2f26ce520a32f329847732989b`.
- 2π (full turn): `refs/join/2pi` = `9b570a9f2eeee610245bc83e411616dc89151975`.

They contain the same two commit parents in reverse order. This is Git topology evidence, not an electrical measurement.

For actual parallel electrical branches, the signed total current obeys `I_total = I_pi + I_2pi`. If both branch currents are measured as 0.5 mA in the same reference direction, the total is 1 mA. Equal branch currents are an example, not an observed fact.

| Predicate | FTU |
|---|---|
| Two Git join refs verified | T |
| Physical parallel electrical connection verified | U |
| Direct measured total current = 1 mA | U |

The inspected MOS/FET stdout records provide no direct current measurement. A physical measurement or its recorded instrument evidence is required. Do not convert Git connectivity, HOT/NOT classifications, CI conclusions, or computed digest values into amperes.
