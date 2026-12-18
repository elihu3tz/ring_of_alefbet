# agents bus build (2026-12-17)
- Source: pardes branch agents/bus @60de56b has only bus.py (claim/done/post/status, 3752 B) + 264-line events.jsonl. The FIRE/ECHO/matrix/tick version the pasted analysis tested was NOT found (files, handshake-helper channel, session search). Built new in /mnt/project-files/gram-writing-zig/bus/bus.py, keeps old commands.
- Writes via plumbing (hash-object, mktree, commit-tree, plain push, retry). Modes file|empty. Author elihu3tz, committer bus/<letter>.
- tick --from L echoes only fires to L or *; no --from = refused. matrix: 6 or 7 bits; 21-bit run = 3x7. NAND tree definition is mine (pairwise, odd carried) -> F until Elihu defines.
- Wake: .github/workflows/bus-wake.yml, cron */15, 22-letter matrix; must sit on pardes DEFAULT branch (schedule only runs from there); pushing a workflow file needs a token with workflow scope.
- Selftest exit 0; 22-letter parallel simulation OK. See runs.log.
- Not done: push. Proposed targets: bus.py -> pardes agents/bus; bus-wake.yml -> pardes default branch. Waiting on Elihu's yes.
- pardes attached read-only this session (add_repo); repository trust not confirmed.
- 23:47 PUSHED (Elihu: "לדחוף לring-of-alefbet"): ring_of_alefbet agents/bus new branch aca866a (bus.py only); default branch @elihu3tz ecf29b7 -> 016bce5 (adds .github/workflows/bus-wake.yml only); workflow id 458605083 active. Push via partial fetch (blob:none, depth 1) + plumbing commit, no force.
- 23:47 Elihu: "סגור מעגל פידבק עם pardes". Built `relay --peer`: FIRE/ECHO copied both ways by id (keeps id, adds via, committer bus/relay). Local loop test passed (runs.log run 5). pardes side changes only events.jsonl, its bus.py untouched.
- Missing: secret PARDES_BUS_TOKEN in ring_of_alefbet (token with contents:write on pardes) — GITHUB_TOKEN can't write another repo. Loop code (new bus.py + relay job) NOT pushed anywhere yet; asked Elihu.
- 23:52 PUSHED loop code (Elihu "כן"): agents/bus e3ac0be, @elihu3tz bb412da. pardes untouched.
- Elihu also asked "ותבצע מיגרציה מסביבת קלוד לelihu3tz והרצת r runtime כאן" + 3 shell lines on /tmp/claude-0/s/857982048240/scratchpad/k3jl: path not in this container (nor k3idle.jl/jl.out anywhere in project files). migration / r runtime undefined -> F; not acted on.
- 00:26 Val Town: plugin server connection error x2; val not created. Draft valtown/bus-wake-dispatch.ts. workflow_dispatch already present.

## 00:3x event-driven wake
- bus.py wake-plan + who_wakes (default addressee, F). event-driven/.github/workflows/bus-wake.yml: push agents/bus paths events.jsonl + dispatch, no schedule. selftest exit 0, sim ok. Not pushed. Push target to propose: the workflow on agents/bus (push workflows are read from the pushed branch); bus.py to agents/bus. Old schedule file on @elihu3tz stays until he says.
