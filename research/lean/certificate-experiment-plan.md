# Certificate experiment — plan on the user's repository

Status: design only. No theorem execution or witness claimed.

## Immutable research source
- Navier–Stokes submodule: ad53419de079eb8f95f60313473374624a348546.
- Original targets: lean/Challenge.lean, lean/CertificateChallenge.lean, lean/CoerciveChallenge.lean.
- The first target is IsCertificate (not merely the standard Navier–Stokes residual); CertificateHypothesis is an existential claim and certificate_orbit is conditional on it.

## Input (room)
Record a candidate three-dimensional self-similar velocity profile W, pressure q, period P, isometry/symmetries, parameter box, and the other actual certificate data. A missing candidate or bound stays U. Keep the source and input commit pinned.
For the user's transcendental parameterization, treat exp(a), log(a), and n*pi as parameter scales, with a>1 and n a positive integer. Do not identify amplitude parameter a with rescaled time s; the latter must satisfy the periodicity requirement.

## Execution (existing experiment branch; GitHub Actions only)
1. Check the original self-similar residual, divergence, regularity, decay, nontriviality and time/symmetry conditions against the candidate.
2. Track exact symbolic expressions where possible; use rigorous bounds only when supplied or justified. A finite sample is not a proof of a universal inequality.
3. Address the original certificate obligations: weighted defect bounds, coercivity and frozen form; size and smallness inequalities; slope inverse, offsets and inclusion; nontriviality.
4. Use independent forward/reverse examination orders for the same obligations. These are not inverse PDE evolution or autonomous agent execution.
5. Lean 4.33.1 + pinned Mathlib is the formal target. Lean 3 can independently check specifically ported scalar lemmas, but is not a substitute for the Lean 4 theorem.
6. Keep a per-obligation T/F/U record with source declaration, candidate commit, evidence and exact blocker.

## Output references
- guard: individual obligations and blockers (static result record).
- supervisor: combined manifest and remaining obligations (static result record).
No live agent dispatch or modification of the original research.
A conclusion on breakdown_on_space is not claimed unless an actual witness and all required formal obligations are established.
