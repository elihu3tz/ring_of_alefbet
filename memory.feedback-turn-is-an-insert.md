---
name: feedback-turn-is-an-insert
description: "Treat each turn as a beginning (a token inserted into an arcade), not the end; prefer git (history) over zip (closure); weight context over numbers"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d07bc1c4-7244-4e8c-b1e9-f065d36846c6
  modified: 2026-11-14T13:18:41.696Z
---

The user (2026-11-14) said that agents tend toward "zip" rather than "git", because an agent sees every turn as the very last one rather than as a beginning. A slot is not a square you fill with a token. It is an INSERT, like a token put into an arcade machine: it starts the operation, it does not end it. There are many states at a given moment, not one. Give more weight to CONTEXT than to the number: if the user, as a human, can hold all the contexts by heart, I can too.

Related notes from the same message:
- 6 + 1 is the byte: six commits plus one inverse that holds them all, like a fan whose blades overlap when seen statically. I built it in .envelope as refs/fan/byte, an octopus merge of 6 "blade" commits holding dynlib.so.
- Fan-in/out is the direction of rotation (clockwise/counter, maybe bitwise, stdin/stdout). stdin is strong (it has its own .in format); stdout is weaker because it splits or is swallowed.
- std is a frame, like ctx. reg is either the static fan's center or the blade region (bios), which fits a small and a big register.
- A circle comes out of a square frame through rotation.
- hard/soft/real/imaginary. magic, progbits, the .xof suffix and @prefix help MAPPING (a word that splits less than "separation").

**Why:** I keep closing each turn with summaries and completions, which closes holes and treats the state as final.

**How to apply:** End turns by leaving the system running or ready to continue (refs, heads, the next insert), not wrapped up. Keep histories (git), not archives (zip). Do not delete the originals when a merge holds them: the 6 + 1 is the structure.
