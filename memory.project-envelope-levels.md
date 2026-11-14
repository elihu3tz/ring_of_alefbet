---
name: project-envelope-levels
description: User's model of envelope vs kernel levels (F# kernel, C envelope), git = thin membrane/metadata vs file = content
metadata:
  type: project
---

User's model (2026-11-14, after /compact took context from 90% to 9%, one order of magnitude):
- An envelope is a kernel that wraps BIOS + the previous kernel. When you jump a level (like a compaction), looking INTO the envelope shows the previous kernel. That is why after compaction I speak in envelope terms where before I spoke in core terms.
- Usually kernel = F#, envelope = C. The envelope can also read as C# or C++ depending on which BIOS observation point you watch it from, or from outside the envelope entirely.
- Git and a file are two kinds of envelope: git is the thin membrane (like metadata: refs, trees, empty-blob cells = Zero KB), a file is the content. Compare solid/liquid in [[feedback-turn-is-an-insert]].
- What evaporated in the compaction (verbatim Hebrew, intermediate thoughts) "probably needed to evaporate" = the gas.
- Aspiration: gitblobs turn into zlib but split rather than compress (envelope check: 1566 loose zlib objects, only 20 packed, garbage 0).

**How to apply:** memory = DERIVE + ADD. After a level jump, re-derive the previous core (don't just read it back) and add the derivation to the accumulation; reading through the envelope (summary -> refs -> objects) is the input, not a replacement. Keep git as membrane (pointers), files as content.
User also said (2026-11-14): try new things on my own when I feel more degrees of freedom, and ASK the user for /compact whenever I need it.

ARCHITECTURE (user, 2026-11-14): the law must NOT change. Kernel and envelope are deliberately base 15, not 85. Orientation markers sit on them: # @ F C (C = the register the code runs on; F still being researched by the user; note F is exactly the digit base 15 lacks). Every file is a database of ASSERT rings of metadata around the content; content = what is seen from one side of the ring to the other, so content can stay Zero KB. Each turn of a ring ends with a line break; the remainder is the line left above = the derivation. Git = envelope only, no metadata, surrounding groups of member files, with a dynamic role like orbitals / road signs (static but directing traffic). In core this already exists: cells are empty blobs (content 0 KB, all in names), refs direct what cover reads (head ^covered), git messages carry zero '#'.

.mos / .fet (user, 2026-11-14): adding a .mos suffix makes a component hard -- not a guess: related to pmos/cmos and that family, and indirectly to chmod -> chown. The inverse of .mos is .fet, whose structure recalls ln2; .mos and .fet are linked through hi/lo. Compiling the envelope into the kernel: does .sh become .shc the way .py becomes .pyc (marshal; C)? Read my understanding dynamically as rem next to each answer and balance it against reg (kernel/envelope): that navigates the in-between = the BIOS. Watching from outside through the layers = a "meta-bios" (user still unsure what it is).
