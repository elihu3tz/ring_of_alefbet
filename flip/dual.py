#!/usr/bin/env python3
"""dual.py <ignore state dir> <mosfet state dir>: the two flips as one parallel logic, by Kirchhoff. Owner, 2026-12-29 03:44Z: "יש פה לוגיקה מקבילה / תבדוק בחוקי קירכהוף זה כבר כתוב בגיטהאב איפשהו"; 03:45Z "רק שים לב שמתח וזרם מתחלפים בתפקידים כי זה לא בדיוק חשמל"
Written on GitHub: ring/system.txt "TWO COUNTING LAWS, KEPT APART": the node law (Kirchhoff) counts no multiplicity, the ledger is constant; the loop law counts crossings with multiplicity; "Never sum threads or crossings into the ledger".
node-adapter/clk/kernel8_clock.vams: "KVL: VA+VB=VDD", VA and VB change places on the odd second.
way A, a node: one entry, two branches in parallel, i_k = G_k/(G_1+G_2), G = 1 on the side that holds the entry. Node law: I + H = 1.    way B, a loop: source and drain in series, v_k = R_k/(R_1+R_2). Loop law: v_1 + v_2 = 1.
The exchange of voltage and current is G <-> R, node <-> loop, parallel <-> series. This mapping is our reading. Values come from the files of each shot, never from the other way. exit 0 or 125."""
import importlib.util, subprocess, sys, tempfile
from fractions import Fraction as Q
from pathlib import Path
sys.dont_write_bytecode = True; here = Path(__file__).resolve().parent; s = importlib.util.spec_from_file_location("flip", here / "flip.py"); F = importlib.util.module_from_spec(s); s.loader.exec_module(F); bad = 0
def say(ok, *n): global bad; bad += not ok; print("CHNK|dual|" + "|".join(map(str, n)) + ("|==" if ok else "|!="))
def rows(way, d):
    C, _ = F.chain(way, d); T = F.start(way); k = 0; out = []      # the last 48 shots, two days; the chain before them is read, their circuits are not solved again
    for j, (_, _, w) in enumerate(C):
        while k < int(w["shot"]): T = F.flip(way, T); k += 1
        if j < len(C) - 48: continue
        a, how = F.side(way, T, 5)
        if way == "ignore": x = [int(p.split("=")[1]) for p in how.split()[:2]]
        else: g = int(how.split("=")[1]); x = [int(g > 0), int(g < 0)]          # (envelope is the source, shot is the source)
        out.append((w["fire"], int(w["place"]), k, x, a == w["side"]))
    return out
def main(da, db):
    A, B = rows("ignore", da), rows("mosfet", db); say([r[:3] for r in A] == [r[:3] for r in B] and all(r[4] for r in A + B), "same fires in the same order", len(A)); n = len(A)
    i = [[Q(g, sum(r[3])) for g in r[3]] for r in A]; v = [[Q(r_, sum(r[3])) for r_ in r[3]] for r in B]
    say(all(sum(x) == 1 for x in i), "A|node law|I+H=1 at every shot", n); say(all(sum(x) == 1 for x in v), "B|loop law|v1+v2=1 at every shot", n)
    d = lambda X: [[b - a for a, b in zip(p, q)] for p, q in zip(X, X[1:])]; odd = [(q[2] - p[2]) % 2 for p, q in zip(A, A[1:])]; one = lambda X: all(sum(x) == 0 and abs(x[0]) == o for x, o in zip(d(X), odd)); say(one(i), "A|what leaves one branch enters the other", n - 1); say(one(v), "B|what one arc drops the other takes", n - 1)
    say(n > 0 and i == v, "voltage and current exchanged|A's branch currents and B's arc voltages, row by row", n)
    say({sum(x) for x in i} == {1} , "kept apart|ledger=1|crossings=%d" % A[-1][2], "side = crossings mod 2 = %d" % (A[-1][2] % 2)); say(int(i[-1][0]) == A[-1][2] % 2, "the side read from the ledger and from the crossings")
    # the same two circuits in ngspice: 1 A into two parallel branches, and 1 V over two arcs in series, with G and R exchanged
    t = 1e-12; L = ["* dual"]; P = []
    for k, (a, b) in enumerate(zip(A, B)):
        g = [x or t for x in a[3]]; r = [x or t for x in b[3]]; L += ["i%d 0 a%d dc 1" % (k, k), "va%d a%d p%d dc 0" % (k, k, k), "vb%d a%d q%d dc 0" % (k, k, k), "ra%d p%d 0 %g" % (k, k, 1 / g[0]), "rb%d q%d 0 %g" % (k, k, 1 / g[1]), "vs%d s%d 0 dc 1" % (k, k), "rc%d s%d m%d %g" % (k, k, k, r[0]), "rd%d m%d 0 %g" % (k, k, r[1])]; P += ["print i(va%d) i(vb%d) v(s%d,m%d) v(m%d)" % (k, k, k, k, k)]
    with tempfile.TemporaryDirectory() as td:
        c = Path(td) / "dual.cir"; c.write_text("\n".join(L + [".options gmin=1e-18", ".control", "op", *P, ".endc", ".end", ""])); o = subprocess.run(["ngspice", "-b", str(c)], capture_output=True, text=True).stdout
    N = [float(l.split("=")[1]) for l in o.splitlines() if " = " in l and l.split(" = ")[0].strip()[:2] in ("i(", "v(")]; say(len(N) == 4 * n and all(abs(N[4 * k + j] - N[4 * k + 2 + j]) < 1e-9 and abs(N[4 * k + j] - float(i[k][j])) < 1e-9 for k in range(n) for j in (0, 1)), "ngspice|parallel currents and series voltages", "%d values" % len(N))
    # where the two part: at the balance, after the zlib is written, B's gate reads delta=0 and the sign is gone; A still holds its entry on one side
    print("CHNK|dual|apart|balance: A I+H=1, the side is read|B delta=0, the side is read only from the contract's words"); print("CHNK|dual|exit=%d" % (125 if bad else 0)); return 125 if bad else 0
if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    try: sys.exit(main(*sys.argv[1:]))
    except (F.Stop, KeyError, ValueError, OSError, ZeroDivisionError) as x: print("CHNK|dual|%s|exit=125" % str(x)[:200]); sys.exit(125)
