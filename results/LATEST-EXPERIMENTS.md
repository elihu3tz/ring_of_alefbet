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
