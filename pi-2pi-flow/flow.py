#!/usr/bin/env python3
"""flow.py <dir of ring.els.out> <pi_2pi.pyc> <out dir>: pi-2pi on the current of a plumbing fire. A simulation, no physical measurement.
Owner, 2026-12-31T02:10:37Z: "הזרם בplumbing"; 02:10:51Z: "למה לא לחבר לזרם?"
Read, not computed here: ring.els.out of plumbing/plumb.py cir(), each arc two branches in parallel, p = pi and q = 2pi, I_total = I_pi + I_2pi.
The arcs of the fire are written as pi_2pi.py writes its own, marshal of (mos, next mos, nA), in base 85 and in base 16/15.
Then pi_2pi.pyc runs its two modes in parallel on a ring of the same number of mos, and each mode meets the fire in the base of the other one.
Exit 0 when both meet, 125 when not, 2 when the fire left no currents."""
import base64, marshal, re, subprocess, sys
from pathlib import Path
src, pyc, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
c = lambda *x: print("CHNK|" + "|".join(map(str, x)), flush=True)
f = next(iter(sorted(src.rglob("ring.els.out"))), None)
v = {k.lower(): float(x) for k, x in re.findall(r"^\s*(v\w+)#branch\s*=\s*(\S+)", f.read_text(), re.M | re.I)} if f else {}
n = sum(bool(re.fullmatch(r"vp\d+", k)) for k in v)
if n < 2: c("flow", "plumbing", "ring.els.out " + ("read" if f else "missing"), "arcs=%d" % n, "exit=2"); sys.exit(2)
p, q = [v["vp%d" % k] for k in range(n)], [v["vq%d" % k] for k in range(n)]; t = [a + b for a, b in zip(p, q)]
rng = lambda z: "%.6f..%.6fmA" % (min(z) * 1e3 + 0, max(z) * 1e3 + 0)
c("flow", "plumbing", "arcs=%d" % n, "I_pi=" + rng(p), "I_2pi=" + rng(q), "I_total=" + rng(t))
b = marshal.dumps([(k, (k + 1) % n, round(t[k] * 1e9)) for k in range(n)], 2)
def write(name, w, base): (out / name).write_text("CHNK|write|flow|%s|bytes=%d|base=%s|chars=%d\n" % (w, len(b), base, len(w)))
write("flow.85.chnk", base64.b85encode(b).decode(), "85")
write("flow.16.chnk", b.hex() + "/" + "".join("0123456789abcde"[x % 15] for x in b), "16/15")
ps = {m: subprocess.Popen([sys.executable, "-I", pyc, m, str(n)], stdout=open(out / (m + ".chnk"), "w")) for m in ("pi", "2pi")}
dead = any([x.wait() for x in ps.values()]); bad = dead
for m in ps: print("".join(l for l in open(out / (m + ".chnk")) if not l.startswith("CHNK|write|")), end="", flush=True)
for m, a in (("pi", ("pi.chnk", "flow.16.chnk")), ("2pi", ("flow.85.chnk", "2pi.chnk"))):
    r = 2 if dead else subprocess.run([sys.executable, "-I", pyc, "meet", *(str(out / x) for x in a)], stdout=subprocess.DEVNULL).returncode
    c("flow", "plumbing and " + m, "n=%d" % n, "==" if r == 0 else "!=", "exit=%d" % r); bad = bad or r != 0
c("flow", "pi-2pi on the plumbing current", "exit=%d" % (125 if bad else 0)); sys.exit(125 if bad else 0)
