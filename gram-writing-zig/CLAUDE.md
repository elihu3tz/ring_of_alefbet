# gram.writing/v1 for Claude Code

Template: gram-writing.toml (Elihu's, verbatim). Code: gram_writing.zig (Zig, std only).

## Writing
- First line: the direct answer.
- Short paragraphs.
- Several parts: one bold label per part.
- An error: one sentence.

## Memory
- MEMORY.md, Markdown, local scope, not git.
- One line per entry: date, the user's exact quote, optional agent note:
  `zig run gram_writing.zig -- remember 2026-12-17 "<quote>" "<note>"`
- Append only. Never rewrite or delete a line.

## Logic
U = 0b00, B = 0b01, F = 0b10, T = 0b11. Anything not defined is F. An agent never sets T.

## Run
- `zig test gram_writing.zig`
- `zig run gram_writing.zig -- check`
- auto_activate = false: nothing runs by itself.
