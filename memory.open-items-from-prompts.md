---
name: open-items-from-prompts
description: "BUG list - user requests from prompts.in that core.jl does not implement or contradicts (audit 2026-11-14); held open, read before claiming anything done"
metadata:
  node_type: memory
  type: project
  originSessionId: d07bc1c4-7244-4e8c-b1e9-f065d36846c6
  modified: 2026-11-14T13:28:51.478Z
---

An audit of all 108 prompts (logic/std/prompts.in, pNN = line number) against core.jl and the other files. Each line is an open bug; none is closed.

The rules core.jl CONTRADICTS:
- Decisions everywhere: if/elseif, `==` used as a verdict, `a>0 && b<0`, and pay()'s pass/fail. The rule was "do not decide at all" (p46, p47).
- 0 is used: `==0` skips, `0//1`, `init=0`, the shift range -2:2. The rule was "there is no 0, only min", with the inverse mod min/max = max/min (p40, p93).
- Float64, round(digits=3) and ComplexF64. The rule was nats or exact (p36, p43).
- A linear fit stored(τ) = a + b·τ. The rule was do not derive linearity (p42).
- step! splits in two, x2. The rule was to wean off x2 and /2 (p92).
- Literals 6, 1000, 3, 10, -2:2. The rule was to replace values with calls (p91).

NOT DONE:
- π mode: not 2π, renormalize by π only, the half-circle junction between gitkeep (return/vertex) and note (print/vortex) at 1:2 (p75, p83, p84, p91).
- Heavy use of `re`.
- 75:25 calibration, Hebrew at about 4x, mod 15/85.
- Agent load register plus remainder (p88).
- A runtime, memory and log per membership, in parallel.
- log and console.log per component.
- .gitignore turning into history through feedback.
- log/exp after cis (p86).
- Kirchhoff I=VR (p51).
- Observing file and format volumes inside core.
- Build, feedback and library modes (p94).

PARTIAL:
- u8/u16 tokens are ASCII-only, so Hebrew is dropped.
- dynlib.so: the originals were kept on purpose, as 6+1.
- pay() basis lacks n, n!, /tmp and λ, and the "counted from" offset acts as a constant.
- rewrite! still calls rm on the name.
- marshal, zig, go, Qiskit and gdbm are not called from core.
- STD (ftu_std, exit_256) is not called from core; only fanout.jl calls it.
- Fanout lives outside core, with no triples.
- hex7 = hex6/hex8 = hex8/hex6 is not modeled.
- The BAR and the 80-cell line exist only in gauges.
- The N-input NAND does not compile.
- min/max renormalization of the real counts is only symbolic.
- The 1/4 and 3/4 observations are printed but not fed back.
- hardmax works on floats.
- Whether the frontier really grows as s! is unverified.

Progress (2026-11-14, both done in one pass at the user's request):
- π junction: a structure closure leaves a gitkeep cell (return/circle), a phase closure leaves a note in refs/notes/wave (wave). The relation chooses; there is no if. Observed gitkeep:note = 5:4, not 1:2.
- cover! reads cells through a READ table (no if-chain), and closures go through a RELATIONS list.
- Floats, the linear fit, softmax, round and the -2:2 shift are gone. z is Complex{Rational}. Shares are printed as fractions (1//8, 7//9).
- sleep uses a call, ceil(now, Second), and the default ticks is factorial(3).
- Byte tokens now keep non-ASCII (Hebrew).
- hardmax lists every tie instead of picking the first.
- STILL OPEN: step!'s one-with-whole check is still a branch, and a·den = num·b counts 0:0 as a hit, so 0 is back in through the ratios and needs the inverse mod.

TOP 5 NEXT (the auditor's view):
1. Remove the binary cuts and the 0s from core.
2. Exact or nats instead of floats, and drop the linear fit.
3. π mode and the half-circle junction.
4. Wire STD and the fanout into core.
5. Make u8/u16 work for Hebrew, and add the load register with 75:25.
