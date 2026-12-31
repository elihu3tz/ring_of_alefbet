#!/usr/bin/env python3
"""mode.py: the ring of one plumbing fire in mode pi, in mode 2pi, and with both in parallel. root=$elihu3tz | env=$els
Owner, 2026-12-31T01:49:13Z: "נסו במוד pi ו2pi במקביל"
In plumbing/plumb.py cir() an arc is two branches in parallel, p = pi and q = 2pi, two fets in series on each, and a gate is 5 V where its
mos verified. So a mode is that same netlist with the gates of the other branch at 0 V. A branch that is off leaves its inner nodes floating,
and there the default matrix solver of ngspice gave no answer for pi alone (tried in a copy); so a cut netlist also has the line
".options klu", another solver for the same circuit. With both branches the netlist is his, byte for byte.
  mode.py cut pi|2pi|both <ring.els.cir> <dir>     writes <dir>/ring.els.cir
  mode.py sum <pi.out> <2pi.out> <both.out>        I_pi + I_2pi against the parallel run, arc by arc
Exit 0: ==; 125: !=; 2: a mode with no currents."""
import re, sys
from pathlib import Path
OFF = {"pi": "q", "2pi": "p", "both": None}
chnk = lambda *x: print("CHNK|" + "|".join(map(str, x)), flush=True)
eq = lambda x: "==" if x else "!="

def cut(mode, src, out):
    t = Path(src).read_text(); n = len(re.findall(r"^\* arc ", t, re.M)); k = 0
    if OFF[mode]: t, k = re.subn(r"^(VG%s\d+[12] \S+ \S+ dc) 5$" % OFF[mode], r"\1 0", t, flags=re.M)
    if k: t = t.replace("\n.options ", "\n.options klu\n.options ", 1)
    Path(out).mkdir(parents=True, exist_ok=True); (Path(out) / "ring.els.cir").write_text(t)
    ok = n > 0 and k == (2 * n if OFF[mode] else 0)
    chnk("mode", mode, "arcs=%d" % n, "gates at 0 V=%d/%d" % (k, 4 * n), "solver=" + ("klu" if k else "as it is"), eq(ok)); return 0 if ok else 125

def arcs(p):
    v = {k.lower(): float(x) for k, x in re.findall(r"^\s*(v\w+)#branch\s*=\s*(\S+)", Path(p).read_text(), re.M | re.I)}
    n = sum(k.startswith("vp") for k in v); return [(v["vp%d" % i], v["vq%d" % i]) for i in range(n)]

def total(a, b, c):
    P, Q, B = arcs(a), arcs(b), arcs(c); mA = lambda z: "%.6fmA" % (1e3 * z + 0)
    if not (P and Q and B): chnk("mode", "arcs", "pi=%d" % len(P), "2pi=%d" % len(Q), "both=%d" % len(B), "exit=2"); return 2
    for name, R in (("pi", P), ("2pi", Q), ("both", B)):
        chnk("mode", name, "arcs=%d" % len(R), "I_pi=" + mA(R[0][0]), "I_2pi=" + mA(R[0][1]), "I_total=" + mA(sum(R[0])), "every arc " + eq(max(abs(sum(x) - sum(R[0])) for x in R) < 1e-9))
    same = len(P) == len(Q) == len(B) > 0
    d = max(abs(sum(p) + sum(q) - sum(t)) for p, q, t in zip(P, Q, B)) if same else float("inf")
    ok = same and d < 1e-9
    chnk("mode", "I_pi + I_2pi", mA(sum(P[0]) + sum(Q[0])), "parallel=" + mA(sum(B[0])), "max_difference=%.1e A" % d, eq(ok), "exit=%d" % (0 if ok else 125))
    return 0 if ok else 125

if __name__ == "__main__": sys.exit({"cut": cut, "sum": total}[sys.argv[1]](*sys.argv[2:]))
