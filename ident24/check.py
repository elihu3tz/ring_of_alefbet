#!/usr/bin/env python3
"""check.py <ih.toml> N      the owner's ih.toml counted at ident=N, each field he wrote against the count. exit 0 all ==, 125 one is !=
check.py <ih.toml> A B       the diffs: one line for each field whose count at ident=A is not its count at ident=B
Owner, 2026-12-30: "בדוק עבור ident=24"; "ובdiffs חשב sha256 עבור ident=2 על c marshal וCPython בפורמט pyc"
Ring and law, his, 15:51Z: "א מתחבר ל-ת, שני הכיוונים"; "1 = ממשיכים"; "0 = מחכים ביט, ואז ממשיכים". Real idles: U, no field here.
Gates: only NAND, and XOR, AND built of it, as he wrote them in gate/frame.asm. The numbers stay as they are, so the letters are the 22 low bits
and the places over them have no letter. Agent's readings, as in ident22/check.py: 9 = the pairs of T, F, U; residue = 2^ident - 1 - n."""
import sys, tomllib
sys.stdout.reconfigure(encoding="utf-8")
d = tomllib.load(open(sys.argv[1], "rb")); I, H, A = d["I"], d["H"], "אבגדהוזחטיכלמנסעפצקרשת"
NAND = lambda a, b: "T" if "F" in (a, b) else "U" if "U" in (a, b) else "F"
AND = lambda a, b: NAND(NAND(a, b), NAND(a, b))
XOR = lambda a, b: NAND(NAND(a, NAND(a, b)), NAND(b, NAND(a, b)))
def lap(w, step):
    """once around the ring from place 0 and back to it: 1 goes on, 0 waits one bit and then goes on; the bits that passed"""
    at = t = 0
    while True:
        t += 1 if w[at] == "T" else 2; at = (at + step) % len(w)
        if at == 0: return t
def count(n):
    w = lambda v: ["T" if v >> n - 1 - i & 1 else "F" for i in range(n)]; bits = lambda v: format(v, "0%db" % n)
    g = lambda f, a, b: int("".join("1" if f(x, y) == "T" else "0" for x, y in zip(w(a), w(b))), 2)
    let = lambda v: "".join(l for l, x in zip(A, w(v)[n - len(A):]) if x == "T"); N, X, full = g(NAND, I, H), g(XOR, I, H), 2 ** n - 1; p = [NAND(a, b) in "TFU" for a in "TFU" for b in "TFU"]
    return {"ident": n, "I_bits": bits(I), "H_bits": bits(H), "I_letters": let(I), "H_letters": let(H), "I_count": I.bit_count(), "H_count": H.bit_count(), "AND": g(AND, I, H), "XOR": X, "NAND": N, "NAND_bits": bits(N),
            "NAND_ones": "%d/%d" % (N.bit_count(), n), "XOR_ones": "%d/%d" % (X.bit_count(), n), "XOR==NAND": X == N, "verified": sum(p), "total": len(p), "result": g(NAND, N, N), "closed": all(p) and g(NAND, N, N) == 0,
            "swap XOR==": g(XOR, H, I) == X, "lap(I) both ways": "%d,%d" % (lap(w(I), 1), lap(w(I), -1)), "lap(H) both ways": "%d,%d" % (lap(w(H), 1), lap(w(H), -1)), "places where one of I,H waits": sum(x != y for x, y in zip(w(I), w(H))),
            "places where both wait": sum(x == y == "F" for x, y in zip(w(I), w(H))), "residue(I)": full - I, "residue(H)": full - H}
if len(sys.argv) == 4:
    a, b = (count(int(x)) for x in sys.argv[2:])
    for k in a:
        if a[k] != b[k]: print("CHNK|diffs|%s|%s=%s|%s=%s" % (k, sys.argv[2], a[k], sys.argv[3], b[k]))
    sys.exit(0)
n = int(sys.argv[2]); c = count(n); g, z = d["gates"], d["closure"]
said = {**{k: "".join(d[k]) if isinstance(d[k], list) else d[k] for k in ("I_bits", "H_bits", "I_letters", "H_letters", "I_count", "H_count")}, **g, **{k: z[k] for k in ("verified", "total", "result", "closed")},
        "XOR==NAND": g["XOR"] == g["NAND"], "swap XOR==": True, "NAND_ones": "22/22", "XOR_ones": "22/22", "residue(I)": d["swap"]["I'"], "residue(H)": d["swap"]["H'"]}
bad = [k for k in said if said[k] != c[k]]
for k in said: print("CHNK|ident%d|%s|%s%s%s" % (n, k, said[k], "!=" if k in bad else "==", c[k]))
print("CHNK|ident%d|== %d|!= %d|exit=%d" % (n, len(said) - len(bad), len(bad), 125 if bad else 0)); sys.exit(125 if bad else 0)
