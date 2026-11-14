---
name: feedback-bugs-are-memory-not-debugged
description: "In the user's logic a bug is a memory element: never offer to \"fix\" or debug it; preserve it, ideally as compiled bytecode"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d07bc1c4-7244-4e8c-b1e9-f065d36846c6
  modified: 2026-11-14T01:47:45.743Z
---

In the user's logic ([[project-register-remainder-number-base]]), a bug is not something you debug. It is a memory element: the split itself, and a node in virtual memory. The user wants bugs kept as compiled code, as Python bytecode, which is a marshaled code object. This works because CPython has a marshal layer written in C (Python/marshal.c), behind every .pyc file.

**Why:** On 2026-11-14 I offered to "fix" a bug in their std_node run_std.ps1: `--bases 2,5,10` gets split by PowerShell into an array. The user answered by asking whether I understand that a bug is not debugged but is a memory element.

Second correction, same day: I reported a bug as having "closed" when the meeting that created it stopped. The user answered: "You must never close bugs. Bugs are the memory." A bug, once born, persists forever. A recurrence adds to the same bug ("met again"); it never ends, resolves or disappears. Code must hold bugs cumulatively (fit.jl's bug_memory / bugs_held), never compute them only from the current state, and never use words like "closed", "resolved" or "gone" about a bug.

**How to apply:** In their code and logic, record, place or link a bug, and never remove or fix it, unless the user explicitly asks for a fix. When a bug shows up, offer to preserve it (log it, place it, or compile it to a code object and marshal it). This applies to their logic project. Ordinary tooling problems, such as a failed install, are still normal problems to solve. See also [[feedback-own-logic-less-interpretation]].
