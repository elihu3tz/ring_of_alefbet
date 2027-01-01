#!/usr/bin/env python3
"""check.py <ih.toml>: every field of the owner's ih.toml, counted again and compared. exit 0 all ==, 125 one is !=
Owner, 2026-12-30T15:46:09Z: "בצע בדיקה בסביבת $els שורש $elihu3tz". ih.toml is his text as written.
Gates: only NAND is a gate here; XOR, AND and NOT are built of it, as he wrote them in gate/frame.asm. One gate for each letter, the first letter is the high bit.
Two readings are the agent's, not his: 9 = the pairs of T, F, U under that NAND; residue = what is left of a number in 22 bits, 4194303 - n."""
import sys, tomllib
sys.stdout.reconfigure(encoding="utf-8")
d = tomllib.load(open(sys.argv[1], "rb")); A = "אבגדהוזחטיכלמנסעפצקרשת"; n = len(A); rc = 0
def eq(name, said, got, note=""):
    global rc; ok = said == got; rc = rc if ok else 125
    s = lambda v: "".join(v) if isinstance(v, list) else str(v)
    print("CHNK|ident22|%s|%s%s%s%s" % (name, s(said), "==" if ok else "!=", s(got), note)); return ok
def NAND(a, b): return "T" if "F" in (a, b) else "U" if "U" in (a, b) else "F"   # gate/frame.asm
def NOT(a): return NAND(a, a)
def AND(a, b): return NAND(NAND(a, b), NAND(a, b))
def XOR(a, b): return NAND(NAND(a, NAND(a, b)), NAND(b, NAND(a, b)))
word = lambda v: ["T" if v >> n - 1 - i & 1 else "F" for i in range(n)]
num = lambda w: int("".join("1" if x == "T" else "0" for x in w), 2)
gate = lambda g, a, b: num([g(x, y) for x, y in zip(word(a), word(b))])
I, H, full = d["I"], d["H"], 2 ** n - 1
eq("ident", d["ident"], n)
for k, v in (("I", I), ("H", H)):
    eq(k + "_bits", d[k + "_bits"], format(v, "0%db" % n)); eq(k + "_letters", d[k + "_letters"], [l for l, x in zip(A, word(v)) if x == "T"]); eq(k + "_count", d[k + "_count"], v.bit_count())
I2, H2 = d["swap"]["I'"], d["swap"]["H'"]
a = eq("swap|I'", I2, H) & eq("swap|H'", H2, I)
g = d["gates"]; eq("AND", g["AND"], gate(AND, I, H)); x = eq("XOR", g["XOR"], gate(XOR, I, H))
N = gate(NAND, I, H); m = eq("NAND", g["NAND"], N) & eq("NAND_bits", g["NAND_bits"], format(N, "0%db" % n))
c = d["closure"]; V = "TFU"; pairs = [NAND(p, q) in V for p in V for q in V]
z = eq("closure|total", c["total"], len(pairs), "|T,F,U: 3x3 pairs") & eq("closure|verified", c["verified"], sum(pairs)) & eq("closure|result", c["result"], gate(NAND, N, N), "|NAND(NAND,NAND)")
z &= eq("closure|closed", c["closed"], all(pairs) and gate(NAND, N, N) == 0)
x2 = eq("XOR(I',H')=XOR(I,H)", gate(XOR, I, H), gate(XOR, I2, H2))
r = eq("residue|I", H, full - I) & eq("residue|I'", H2, full - I2)
T = lambda ok: "T" if ok else "F"
said = ["CHNK|XOR(I,H)=%d בכל %d האותיות|%s" % (x, n, T(x)), "CHNK|I'=%d, H'=%d|%s" % (H, I, T(a)), "CHNK|XOR(I',H')=XOR(I,H)|" + T(x2),
        "CHNK|NAND(I,H)|%d/%d|%s" % (N.bit_count(), n, "==" if m else "!="), "CHNK|closure|NAND|%d|%s" % (gate(NAND, N, N), "closed" if z else "open"), "CHNK|residue|" + ("preserved" if r else "not preserved")]
for i, (p, q) in enumerate(zip(d["audit"]["CHNK"], said), 1): eq("audit %d" % i, p, q)
eq("audit", len(d["audit"]["CHNK"]), len(said)); print("CHNK|ident22|exit=%d" % rc); sys.exit(rc)
