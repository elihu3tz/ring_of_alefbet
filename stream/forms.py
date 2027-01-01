#!/usr/bin/env python3
"""forms.py <empty dir>: the owner's two pictures of 2026-12-29 02:24Z as two git dirs, shot by shot. "עם גבול (stach מהירייה) ובלי".
The same 12 commits, one more that is connected to nothing, and nine shots, each on the commit its dotted line reaches (our reading of the pictures):
  closed = every shot is an entry of git stash, the tube; open = every shot is a move of HEAD only, the line with the arrow.
Each shot is one cycle of 2*pi, 6 s; shot 8 is the control bit, locked to UTC, and shot 9 opens the next frame ("אפשר שיריה 8 תהיה ביט בקרה ומתואמת עם utc", 02:28Z).
Exit: 0 every pair as expected, 125 otherwise."""
import os, re, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stream as S
TREE = [("c1", None), ("c2", "c1"), ("c3", "c1"), ("c5", "c3"), ("c4", "c5"), ("c6", "c5"), ("c7", "c6"), ("H", "c6"), ("c9", "H"), ("c10", "c9"), ("c11", "c9"), ("c12", "c9"), ("U", None)]
SHOTS = ["c1", "c3", "c4", "c5", "H", "H", "U", "U", "c12"]; T0 = 1798509600; N0 = T0 // 6; rc = 0
def eq(*a, form=""):
    global rc
    *n, x, y = a; rc = rc or (0 if x == y else 125); print("CHNK|forms|" + "|".join(n) + "|%s%s%s" % (x, "==" if x == y else "!=", y) + (form if x == y else "|exit=125") + "|" + S.T.RAN, flush=True)
def build(d, closed):
    E = S.Envelope(d, ""); at = T0 - 3600; c = {}; tree = E.out("rev-parse", "HEAD^{tree}")
    for n, p in TREE: c[n] = E.out("commit-tree", tree, *(["-p", c[p]] if p else []), "-m", n, at=at); at += 60
    for n in ("c2", "c4", "c7", "c10", "c11", "c12"): E.git("update-ref", "refs/heads/" + n, c[n])
    E.git("update-ref", "refs/heads/clock", c["H"]); E.git("update-ref", "refs/heads/at", c["H"]); E.git("symbolic-ref", "HEAD", "refs/heads/at"); text = []   # HEAD through a branch: a detached HEAD writes no line for a second shot on the same commit
    for k, n in enumerate(SHOTS):
        a = T0 + 6 * k; m = "CHNK|fire|shot=%d|on=%s|%s%s|%s" % (k + 1, n, "control bit %d" % S.value(N0 + k) if k == 7 else "value=%d" % S.value(N0 + k), S.STASH, S.T.RAN); E.git("update-ref", "-m", S.label(m, S.OPEN), "HEAD", c[n], at=a + 6); E.git("read-tree", "-u", "--reset", "HEAD")
        t = m + "\n"; text.append(t.strip())
        if closed: (E.tree / "console.log").write_text(t, encoding="utf-8"); E.git("stash", "push", "-q", "-m", m, at=a + 6)
    E.git("symbolic-ref", "-m", "return", "HEAD", "refs/heads/clock"); E.git("update-ref", "-d", "refs/heads/at"); return E, c, text
def fires(E, ref):
    p = E.git("reflog", "show", "--format=%H|%gs", ref, ok=False); return [l.split("|", 1) for l in p.stdout.splitlines() if "CHNK|fire|" in l][::-1]
A, ca, text = build(sys.argv[1] + "/closed", True); B, cb, _ = build(sys.argv[1] + "/open", False); name = {v: k for k, v in ca.items()}
eq("both", "12 commits on the tree, the 13th on no branch", A.out("rev-list", "--count", "--branches", "^envelope"), B.out("rev-list", "--count", "--branches", "^envelope"))
st, op = fires(A, "stash"), fires(B, "HEAD")
for k, ((w, m), (h, o)) in enumerate(zip(st, op)):
    on = A.out("rev-parse", w + "^1"); eq("shot %d" % (k + 1), "closed", "stash@{%d} on" % (len(st) - 1 - k), name[on], SHOTS[k], form=S.STASH); eq("shot %d" % (k + 1), "open", "HEAD on", name[h], SHOTS[k], form=S.OPEN)
v = [int(re.search(r"(?:value=|control bit )(\d)", m)[1]) for _, m in st]; eq("shot 8", "closed", "control bit", v[7], S.xor(v[:7]), form=S.STASH); eq("shot 8", "closed", "falls at", A.out("log", "-1", "--format=%ct", st[7][0]), str(T0 + 48), form=S.STASH)
eq("both", "nine shots", "%d,%d" % (len(st), len(op)), "9,9")
see = lambda E: "%s,%s,%s" % ("log" if ca["U"] in E.out("log", "--branches", "--format=%H").split() else "-", "reflog HEAD" if ca["U"] in [h for h, _ in fires(E, "HEAD")] else "-", "stash" if ca["U"] in [E.out("rev-parse", w + "^1") for w, _ in fires(E, "stash")] else "-")
eq("unconnected commit", "closed", "seen in", see(A), "-,reflog HEAD,stash", form=S.STASH); eq("unconnected commit", "open", "seen in", see(B), "-,reflog HEAD,-", form=S.OPEN)
for E in (A, B): E.git("-c", "gc.reflogExpire=now", "-c", "gc.reflogExpireUnreachable=now", "gc", "-q", "--prune=now")
keep = lambda E: "commit %s, shots %d, contents %d" % ("kept" if E.git("cat-file", "-e", ca["U"], ok=False).returncode == 0 else "gone", len(fires(E, "stash")) + len(fires(E, "HEAD")), sum(E.out("show", w + ":console.log") == text[k] for k, (w, _) in enumerate(fires(E, "stash"))))
eq("after git gc, old reflog lines expired", "closed", keep(A), "commit kept, shots 9, contents 9", form=S.STASH); eq("after git gc, old reflog lines expired", "open", keep(B), "commit gone, shots 0, contents 0", form=S.OPEN)
print("CHNK|forms|exit=%d|%s" % (rc, S.T.RAN)); sys.exit(rc)
