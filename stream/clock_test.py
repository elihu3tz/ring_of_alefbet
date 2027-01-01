#!/usr/bin/env python3
"""clock_test.py <empty dir>: the monitor against a clock of three entries made here from the rows of 144 s: as landed, with the middle entry out, with one shot of it turned. Exit: 0 when it answers 0, 125, 125."""
import hashlib, os, subprocess, sys
sys.dont_write_bytecode = True; here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); import stream as S
d = os.path.abspath(sys.argv[1]); rc = 0; A0 = 1798509600
for name, want in (("as landed", 0), ("one entry out", 125), ("one shot turned", 125)):
    b = "%s/%s.git" % (d, name.replace(" ", "-")); subprocess.run(["git", "init", "-q", "--bare", b], check=True); E = S.Envelope(b[:-4], b)
    for i in range(3):
        if i == 1 and want and "out" in name: continue
        a, z = A0 + 48 * i + 1, A0 + 48 * i + 48; t = "".join(S.label(l, S.STASH) for s in range(a, z + 1) for l in S.rows(s, S.WANT if s == z else None))
        m = "CHNK|fire|wave|id=T.%d|from=%s|to=%s|rows=%d|sha2=%s|gap=0s|exit=0%s|on time=48/48|late=0us|env=ubuntu|%s" % (i, S.stamp(a), S.stamp(z), t.count("\n"), hashlib.sha256(t.encode()).hexdigest()[:16], S.STASH, S.T.RAN)
        if i == 1 and "turned" in name: t = t.replace("shot=1", "shot=0", 1)
        (E.tree / "console.log").write_text(t, encoding="utf-8"); E.git("stash", "push", "-q", "-m", m, at=z); w = E.out("rev-parse", "refs/stash"); c = E.out("commit-tree", w + "^{tree}", "-p", "HEAD", "-p", w, "-m", m, at=z); E.move(c, m, z)
    E.git("push", "-q", b, "HEAD:" + S.REF); r = subprocess.run([sys.executable, "-B", here + "/wave_fire.py", b, d + "/m", "--against", b[:-4]], capture_output=True, text=True); rc = rc or (0 if r.returncode == want else 1)
    print("CHNK|%s|%s|%s|exit=%d%s%d" % ("counter" if want else "clock", name, "; ".join(l.split("|", 2)[2][:90] for l in r.stdout.splitlines() if "!=" in l and "assert" not in l) or "all ==", r.returncode, "==" if r.returncode == want else "!=", want), flush=True)
sys.exit(rc)
