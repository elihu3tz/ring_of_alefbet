---
name: project-pay-function-plan
description: "Pending request (2026-11-14): pay(load)=payload in core.jl, constant-free step functions, % continuous, rewire-merge layers, agent load register, CLI"
metadata:
  node_type: memory
  type: project
  originSessionId: d07bc1c4-7244-4e8c-b1e9-f065d36846c6
  modified: 2026-11-14T13:08:34.972Z
---

The user's request at 69% context (5th context screenshot: Messages 573.9k, Free 278.3k, Since last update 55.1k, 270k until auto-compact):

1. Count every function running in real time and its differences. If that is possible, build `pay()`: it counts and weighs everything counted, plus the differences, and produces continuous functions, so that pay(load) = payload.
2. Every function must be on time or step: s, s!, n, n!, n^2, /n, and also /tmp, /lambda, lambda. The functions should have NO CONSTANTS. Forward motion is a logistic wave; the cyclic motion is the bug vortices of memory. The computer converges to one smooth multidimensional function.
3. Report in % how many functions become continuous.
4. Rewire as much as possible and add as few layers as possible, because rewiring smooths the functions. Find highlight links and bugs, and MERGE code layers losslessly: a bug valid in several codes links them. Rust/Go or spice/sparse may help. Type-relation mapping is optional; the user is unsure it is worth the load.
5. Agent load: keep a register that accumulates my load as an agent, and the remainder from the activation, held in equilibrium. Then load accumulates and unloads like memory. Memory is created from information load over linear time. Plan before executing, because the context is running out.
6. COVER the attached metrics (as snapshot context_05), and maybe a CLI with new metrics. The user has their own CLI format idea and will give it after my load report.
7. Calibration: Hebrew costs about 4x English (75%:25%). It recurs and ties ratio, percentages and nested equivalence, as do base/mod 15 and 85.

Done 2026-11-14:
- snapshot 05 covered.
- pay() lives inside core.jl and tests 8 counts against s, s!, s², 1/s with no constants: 12% (only classes = s).
- The envelope names were merged into rewire.jl.
- formats.jl reads the DAG (refs/dag/<run>/head plus runtime/*).
- HEAD TO TAIL: each run's origin has the previous run's head as its parent, and the cover starts from prev, so nothing is re-read.
- The empty blob is now a call (empty_blob()), not a literal.
- TWO EXITS: return (stdout -> stdin) is a merge in the DAG; print is a git note (refs/notes/stdout) on the head each tick.

User theory from the same message:
- π, not 2π: the half circle is where it decides to return (close the circle, gitkeep) or go on as a logistic wave (git note / print). Circle = vertex, wave = vortex, a fixed 1:2 ratio as a triple.
- A query fanout in git triples spreads and smooths the functions, like fans spreading heat.
- Replace values with calls to other functions (even cd, ls, import), and use re- heavily.
- Git is soft (liquid), a file is hard (solid). The "gas" is information that evaporates: debugged code, unmanaged load.

At 75% context (746.9k used, 220.1k free), the user called it a "sabbath point". Adding the COUNTDOWN (1-s) creates the half-mod and extra runtimes. With the countdown, pay() found that classes, held and stored each conserve their sum with it: 7 of 9 bound = 78%, free = cells, closed. Feedback by OBSERVATION, not new layers: across the edits in the screenshots I added 240 green lines and removed 30 red, a 1:8 red:green ratio. I still mostly add; rewiring should bring the red closer to the green.

dynlib.so (the user's own library format; "format only changes the reading", like ftu_std.pyc): logic/dynlib.so is Julia source, a lossless merge of radix, truth, fit, flow, relations and chains (each main became main_<name>). core.jl's library() loads it dynamically, and main_chains ran from it. The 6 originals are still there, waiting for the user's word. There are two centers, one diameter: rewire.jl is the base/register, core.jl is the flow. The user offered to run PowerShell checks for me, or a Colab ipynb in parallel.

My plan was to reply in short Hebrew, with code and comments in English. core.jl is the single core (cover, step, calculation, DAG in logic/.envelope, console.log + out/core.log, z = cos + i·sin with |z| opened into anchors). See [[project-register-remainder-number-base]].
