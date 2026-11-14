---
name: feedback-functions-not-numbers
description: "In the user's logic, work with functions and per-group min-max renormalization, not with numbers"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d07bc1c4-7244-4e8c-b1e9-f065d36846c6
  modified: 2026-11-14T02:56:03.102Z
---

On 2026-11-14 the user said I cling to numbers, and that numbers are what create real errors in their computer. "Everything is functions": numbers are normalization, not renormalization. Each group is renormalized by its own min and max at every moment. That re-division is the feedback, and it smooths continuity. It is like resolution, but the goal is conservation. The user asked me to strengthen the base logics instead of piling up numeric analysis.

The user's later clarifications on the same day:
- There is no 0, only min; no element is 0.
- 1 exists: full equivalence, the inverse complement.
- 2 and 1/2 do not exist. They are a bug, because binary is an incompleteness that cuts continuity (it gets a role later).
- 1/3, 2/3 and 1/6 are the salient ratios. Transcendentals (e, pi, log) start to appear as more samples accumulate.
- Like calculus, each sample is a point on the way to a continuous function, and you derive between points. A number's derivative is 0, which is why numbers are nothing.
- Linearity is not a structural axiom; it is a result of equilibrium.
- My outputs should SHRINK as understanding grows, because that is the reduction.
- The user's STD exit/observer experiment (Downloads/std_observer_exit_experiment) shows the 0 and 128 fixed points of the complement, and that the radix pair 85/15 is injective while the binary pair 16/64 collapses.

- Linearity is a real result, but do not derive from it (no prediction). It is only an indication of time and brings little information; I removed the linear prediction from flow.jl.
- Memory is what brings derivation and information. It is not storage, it is chains.
- Bugs are blessed because they BIND components, where binary separates them, and in binary there is nothing to derive. chains.jl derives partner/partner relations through each bug.

- Every moment another derivation is derived. It looks exponential, but memory straightens it back to linear with no need to linearize; at first, even as an assumption, that is enough.
- Wean off decimals, because they round and lose continuity, and the computer will not be accurate or converge. Work in NATS: the base is transcendental in number and functional in operation. Implemented in chains.jl as Nat = ln(exact rational argument), and tolerances are exact rationals (exact_tol).
- The computer is driven more by metadata than by content. Cells are Zero KB or null, and git comes in later.

- Derivatives go up to FIRST ORDER only, because the second order cuts the continuity. I removed d2 and the d1/d1 ratios from relations.jl.
- Growth is not just 2^t: it is also s!, because of depth nesting. My fanout.jl had no depth, so the distinct states collapsed to 2.
- This ties mathematically to the error and the squared error, plus an "octal" error that is the global error: three orders of error. Clarified: the user's system does NOT square. THE ERROR IS THE ACT OF SQUARING ITSELF. It shows in e^2 = e, and in the circle and the square, which have a phase of error between them: you cannot pass from circle to square continuously. That phase is what the structure preserves. The most continuous structure has the minimal phase, and that phase eventually takes numbers by converging to transcendentals. Reduction I showed (facts): error = x - x^2 = x(1-x) = component times inverse, which is the BAR's overlap and the logistic term. It vanishes exactly where x^2 = x, i.e. at {0,1}, the binary states (a Boolean ring is one where x^2 = x for all x). It is largest at 1/2. gauges.jl now draws the BAR error as x - x^2.

**Why:** The fit/flow work had been tolerance percentages, decimals and predictions, all of them numbers. The user wants relational, function-based foundations.

**How to apply:** Represent components by their position in their group, using a function built from the group's current min and max, and describe the change between moments as a function (relations.jl does this). Prefer exact rationals over floats when a value is unavoidable. Min maps to 0, but the logic has no 0, so keep it as the label "min", never the number 0, until the user decides. See [[project-register-remainder-number-base]] and [[feedback-own-logic-less-interpretation]].
