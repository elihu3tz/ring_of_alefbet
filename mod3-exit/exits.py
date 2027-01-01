#!/usr/bin/env python3
"""exits.py <ymlc.sh> <dir of mod3_inversion.py>: every exit from 0 to 255, by analyze_inversion (the owner's program, unchanged).
Owner, 2026-12-31T00:28:37Z: "בדוק גם עבור כל exit מ0 עד 255"; 2026-12-29: "הexit של צד אחד זה $status ושל השני זה 255-$status".
Each code is handed out by a script inside the envelope and read back as ymlc.sh returns it: forward 0 to 255 gives a, reverse 255 to 0 gives b, so b = 255-$status.
Reverse as in mod3-inversion/run.py: a' = reversed(b), b' = reversed(a). Exit: 0 every code came back as it went out, 125 one did not."""
import contextlib, io, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[2])
import mod3_inversion as M

def fire(x):
    """The exit of one envelope whose script says exit x; its own line must say the same, since ymlc.sh has an exit 2 of its own."""
    with tempfile.TemporaryDirectory() as d:
        s = Path(d, "x"); s.write_text("exit %d\n" % x)
        r = subprocess.run(["bash", sys.argv[1], str(s)], env=dict(os.environ, TMPDIR=d), capture_output=True, text=True)
    return r.returncode if r.stdout.splitlines()[-1:] == ["CHNK|shell|ymlc.pack|exit=%d" % r.returncode] else None

def eq(x, y): return "==" if x == y else "!="
def text(a, b):
    s = io.StringIO()
    with contextlib.redirect_stdout(s): M.analyze_inversion(a, b)
    return s.getvalue()

up, down = list(range(256)), list(range(255, -1, -1))
with ThreadPoolExecutor(4) as p: a = list(p.map(fire, up)); b = list(p.map(fire, down))
came = [a == up, b == down]
print("CHNK|exit|forward 0..255|came back%s%d/256" % (eq(came[0], True), sum(x == y for x, y in zip(a, up))))
print("CHNK|exit|reverse 255..0|came back%s%d/256" % (eq(came[1], True), sum(x == y for x, y in zip(b, down))))
if None in a + b: sys.exit(125)
pairs = {}
for x, y in zip(a, b):
    k = (x % 3, y % 3); pairs[k] = pairs.get(k, 0) + 1
    print("CHNK|exit|$status=%d|255-$status=%d|mod3|%d->%d|sum mod3=%d" % (x, y, *k, (x + y) % 3))
print("CHNK|mod3|" + "|".join("%d->%d=%d" % (*k, n) for k, n in sorted(pairs.items())))
f, g = text(a, b), text(b[::-1], a[::-1])
print("CHNK|output|forward|begin"); print(f, end=""); print("CHNK|output|forward|end")
print("CHNK|256|forward%sreverse|the whole output of the program" % eq(f, g))
rc = 0 if all(came) else 125
print("CHNK|mod3-exit|exit=%d" % rc); sys.exit(rc)
