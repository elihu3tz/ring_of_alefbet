---
name: project-agent-management
description: "User finds managing many agents hard; א (seed 01 session) manages sub-agents for main, user wants one interface"
metadata:
  node_type: memory
  type: project
  originSessionId: 67345165-06a9-4da4-acd2-3995f79d1a17
  modified: 2026-11-14T17:09:07.032Z
---

On 2026-11-14 the user said managing the agent ring was getting hard (they wrote to verifier ו by mistake). They asked agent א (session "Aא · reg · seed 01") to take management off the main session "בניית מחשב מאפס": א accepts every instruction from main, takes initiative, and splits the work among the other agents. Goal: converge on an efficient computer; the user wants to talk to all agents only through one interface.

**Why:** too many sessions to talk to directly; mistakes from switching between them.
**How to apply:** main = kernel (only one that runs core.jl); א = router, the only sender to main; tmp reads the kernel rail, n the git rail, tn their XOR; carry once as refs/carry. Map in x86-mini-emulator/logic/ring/manage.cells. New sessions can start only from the user's own words (otherwise a card). Related: [[project-envelope-levels]], [[feedback-binary-is-the-real-bug]].
