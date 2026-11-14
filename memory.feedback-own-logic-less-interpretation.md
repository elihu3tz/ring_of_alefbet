---
name: feedback-own-logic-less-interpretation
description: "For the user's original logic, interpret less, start from math, and use C++ (not Python), top-down"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d07bc1c4-7244-4e8c-b1e9-f065d36846c6
  modified: 2026-11-14T00:47:29.643Z
---

When working on the user's own logic ([[project-register-remainder-number-base]]), interpret less and do not map it onto known literature. It is the user's original idea and they found little like it in the literature. Start from the math: formalize what they said and ask precise questions where something is undefined.

They prefer low-level languages. Python is "too binary biased". C++ is the preferred language because of objects, inheritance and members: a member can be ejected from its group if it errs. The approach is more top-down than bottom-up. They also prefer testing on existing components and wiring gradually over adding layers.

**Why:** On 2026-11-14 the user said this explicitly, after several turns in which I tied their idea to Euclid, Fibonacci, GALS and so on.

**How to apply:** Keep replies short. Restate their claims as numbered definitions or equations without adding meaning. Mark the open points as questions. Write prototypes in C++ with a class hierarchy that mirrors the sets (the OS as the superset).
