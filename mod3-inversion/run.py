#!/usr/bin/env python3
"""run.py <code dir of the 63 pack> <code dir of the 64 pack> <check_pulses.pyaml>
Calls analyze_inversion of mod3_inversion.py (the owner's program, unchanged) forward and in reverse.
a, b: the two sides of "fuse a->b", one hop per station: the last fuse of a station, the first fuse of the next. A reading by Claude; the program names no a and b.
Forward: 63. Reverse: 64, by the owner's "64 זה הכיוון ההפוך על הכל". Reverse of a hop a->b is b->a, last hop first: a' = reversed(b), b' = reversed(a). A reading by Claude."""
import contextlib, importlib, io, re, sys
from pathlib import Path
import yaml
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mod3_inversion as M

def rows(code):
    sys.path.insert(0, code)
    for m in ("rows", "fuse_machine_tpu"): sys.modules.pop(m, None)
    r = [(x["index"], x["station"]) for x in importlib.import_module("rows").ROWS]
    sys.path.pop(0)
    return r

def hops(r):
    st = {}
    for i, s in r: st.setdefault(s, []).append(i)
    f = list(st.values())
    return [x[-1] for x in f], [f[(k + 1) % len(f)][0] for k in range(len(f))]

def back(a, b): return b[::-1], a[::-1]
def eq(x, y): return "==" if x == y else "!="

def run(name, a, b):
    s = io.StringIO()
    with contextlib.redirect_stdout(s): M.analyze_inversion(a, b)
    t = s.getvalue()
    k = [(m[1], m[2], float(m[3])) for m in re.finditer(r"^k=([+-]\d+): .*==0:([\d.]+) inv_score:([+-][\d.]+)", t, re.M)]
    d = dict(inv=float(re.search(r"^inv_score\(k=0\)=(\S+)", t, re.M)[1]), scan=k, best=re.search(r"best_shift_for_sum0=(\S+)", t)[1], p=re.search(r"perm_p_value=(\S+)", t)[1])
    ha, hb = M.mod3_hist(a), M.mod3_hist(b); d["count"] = ha[1] - ha[2] - hb[1] + hb[2]
    print("CHNK|run|%s|hops=%d|inv_score=%+.3f=%+d/%d|best_shift=%s|perm_p=%s" % (name, len(a), d["inv"], d["count"], len(a), d["best"], d["p"]))
    return d, t

r63, r64, Y = rows(sys.argv[1]), rows(sys.argv[2]), yaml.safe_load(open(sys.argv[3], encoding="utf-8"))["pulses"]
assert (len(r63), len(r64)) == (63, 64)
a, b = Y["a"], Y["b"]
ok = [hops(r63[:56]) == (a, b)]
print("CHNK|hops|19|check_pulses.pyaml%sfirst 56 rows of the pack" % eq(ok[0], True))
print("CHNK|a|" + ",".join(map(str, a))); print("CHNK|b|" + ",".join(map(str, b)))
print("CHNK|b==a+1|%d/19|the last hop closes the ring, 55->0" % sum(y == x + 1 for x, y in zip(a, b)))

f, tf = run("19|forward", a, b); g, tg = run("19|reverse", *back(a, b))
for n, t in (("forward", tf), ("reverse", tg)):
    print("CHNK|output|19|%s|begin" % n); print(t, end=""); print("CHNK|output|19|%s|end" % n)

# by the arithmetic alone: these two hold for any a, b
ok += [[x[:2] for x in f["scan"]] == [x[:2] for x in g["scan"]], all(x[2] == -y[2] for x, y in zip(f["scan"], g["scan"]))]
print("CHNK|19|forward against reverse|sum0 on every k|%s|arithmetic" % eq(ok[1], True))
print("CHNK|19|forward against reverse|inv_score on every k|x%s-x|arithmetic" % eq(ok[2], True))
print("CHNK|19|forward%sreverse|inv_score|%+.3f|%+.3f" % (eq(f["inv"], g["inv"]), f["inv"], g["inv"]))

# the parts of the reverse, each by itself
run("19|sides swapped", b, a); run("19|order reversed", a[::-1], b[::-1]); run("19|1<->2 turned", [-x for x in a], [-x for x in b])

# 63 forward, 64 reverse; the other two tell the direction from the added fuse
R = {}
for n, r in (("63", r63), ("64", r64)):
    h = hops(r); R[n, "f"], _ = run(n + "|forward", *h); R[n, "r"], _ = run(n + "|reverse", *back(*h))
x, y = R["63", "f"]["inv"], R["64", "r"]["inv"]
c, e = R["63", "f"]["count"], R["64", "r"]["count"]
print("CHNK|63 forward%s64 reverse|inv_score|%+.3f|%+.3f|sign|%s|count before dividing by hops|%d%s%d" % (eq(x, y), x, y, "turned" if x * y < 0 else "same", abs(c), eq(abs(c), abs(e)), abs(e)))
sys.exit(0 if all(ok) else 125)
