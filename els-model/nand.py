#!/usr/bin/env python3
"""nand.py: half of the boolean circle, the NAND half, on els. Owner, 2026-12-29 03:21Z: "NAND וXOR" / "els על NAND"; 03:27Z: "אפשר לדחוף רק חצי מעגל?".
A = els-model holds, B = verilog-ams holds: the files are the ones pushed as 0030842 and f06dce8, by one sha2 over their sha2 list, and the last row of the side's own log says exit=0.
NAND(A,B)=0 is closed, as in plumbing/hour.py. This half says closed or open. Whether one side broke or both is said by the XOR half, which is not in this file.
With WAVE_LOG=<file>, as in .github/workflows/wave-ams.yml, the last row of the run that has just ended has to say exit=0 too.
The log of B in the repository was written in a container; run 52440403627 with env .els gave the same rows. Exit: 0 closed, 125 open."""
import hashlib, os, re, sys
top = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ran = "ran=" + os.environ.get("RAN", "container"); sha = lambda b: hashlib.sha256(b).hexdigest()
SIDES = {"A": ("els-model", "C.marshal E.marshal F.clipy F.py F.pyc F.yml F.ymlc els.chnk els.cpp els.py els.zig run.sh", "els.chnk", "aa9202489f6908937c5514db7cc741d75231d8e5816f82a04c9378462b9048de"), "B": ("verilog-ams", "check.chnk check.py va2cir.py wave.vams", "check.chnk", "63e2090c8ef81a3ce825b8c3f9048da2086b12314ed95cbd8df3b7ceee3434f6")}
def holds(d, names, log, pin):
    try: b = {n: open(os.path.join(top, d, n), "rb").read() for n in names.split()}
    except OSError: return 0, "a file is missing"
    s = sha("".join("%s  %s\n" % (sha(b[n]), n) for n in sorted(b)).encode()); last = b[log].decode("utf-8", "replace").splitlines()[-1:]
    return int(s == pin and bool(last) and "exit=0" in last[0].split("|")), "%d files|sha2 %s%s%s" % (len(b), s[:16], "==" if s == pin else "!=", pin[:16])
def live(p):
    try: l = open(p, encoding="utf-8").read().splitlines()[-1:]
    except OSError: l = []
    ok = bool(l) and "exit=0" in l[0].split("|"); return int(ok), "this run: exit=0" if ok else "this run: its last row is not exit=0"
v = {k: holds(*x) for k, x in SIDES.items()}
if os.environ.get("WAVE_LOG"): q = live(os.environ["WAVE_LOG"]); v["B"] = v["B"][0] & q[0], v["B"][1] + "|" + q[1]
n = 1 - (v["A"][0] & v["B"][0]); e = 125 if n else 0
for k in v: print("CHNK|half|NAND|%s=%d|%s|%s|%s" % (k, v[k][0], SIDES[k][0], v[k][1], ran))
print("CHNK|half|NAND|els on NAND(%d,%d)=%d|%s|half a circle: the XOR half is not in this file|%sexit=%d|%s" % (v["A"][0], v["B"][0], n, "open" if n else "closed", "" if n else "root=$elihu3tz|co-authored|env=$els|", e, ran)); sys.exit(e)
