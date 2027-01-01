#!/usr/bin/env python3
"""nand_close.py: (x OR y) AND (x OR NOT y) AND (NOT x OR y) closed to one state by NAND only, as the gates of gate/frame.asm, K3 values T F U.
Owner, 2026-12-30T23:26:03Z: "איך הNAND במערכת $els ושורש $elihu3tz סוגר את שלוש הפסוקיות האלה למצב יחיד (x=1, y=1) בלי להיתקע על היעדר פסוקית יחידה ובלי לעבור לחיפוש?"
A clause (a OR b) is NAND(NOT a, NOT b). One rewrite, NAND(p,q) AND NAND(p,NOT q) -> NOT p, works on q as a symbol; then the gates run on values.
argv: the clauses to keep, of 1 2 3 (default all). exit 0 one state reached, 125 not."""
import sys
def NAND(*x): return "T" if "F" in x else "U" if "U" in x else "F"          # gate/frame.asm
def NOT(a): return NAND(a, a)
def AND(*x): return NAND(NAND(*x), NAND(*x))
L = {"x": ("x", 0), "¬x": ("x", 1), "y": ("y", 0), "¬y": ("y", 1)}
C = {1: ("x", "y"), 2: ("x", "¬y"), 3: ("¬x", "y")}
keep = [int(a) for a in sys.argv[1:]] or [1, 2, 3]; rc = 0
def val(l, s): v, neg = L[l]; return NOT(s[v]) if neg else s[v]
def clause(c, s): a, b = C[c]; return NAND(NOT(val(a, s)), NOT(val(b, s)))
def say(*f): print("CHNK|nand|" + "|".join(map(str, f)))
s = {"x": "U", "y": "U"}
say("start", "x=U,y=U", "clauses=" + ",".join(map(str, keep)), *("C%d=%s" % (c, clause(c, s)) for c in keep), "unit clauses=0")
# 1. the rewrite: two clauses with the same literal p and q, NOT q: NAND(p,q) AND NAND(p,NOT q) -> NOT p. q is a symbol here, never a value
law = [(p, q, AND(NAND(p, q), NAND(p, NOT(q))) == NOT(p)) for p in "TF" for q in "TF"]
say("law", "NAND(p,q) AND NAND(p,NOT q) == NOT p", "on T,F: %d/4" % sum(ok for *_, ok in law), "on q=U: %s" % (AND(NAND("T", "U"), NAND("T", NOT("U"))) == NOT("T")))
derived = []
for i in keep:
    for j in keep:
        if i < j:
            (a1, b1), (a2, b2) = C[i], C[j]
            for (p1, q1), (p2, q2) in (((a1, b1), (a2, b2)), ((b1, a1), (a2, b2)), ((a1, b1), (b2, a2)), ((b1, a1), (b2, a2))):
                if p1 == p2 and L[q1][0] == L[q2][0] and L[q1][1] != L[q2][1]:
                    derived.append((p1, i, j)); say("rewrite", "C%d,C%d" % (i, j), "NAND(NOT %s, %s) AND NAND(NOT %s, %s) -> %s" % (p1, q1, p2, q2, p1), "symbol cancelled=" + L[q1][0])
for p, i, j in derived:
    v, neg = L[p]; s[v] = "F" if neg else "T"; say("unit", p, "%s=%s" % (v, s[v]), "from C%d,C%d" % (i, j))
# 2. the gates on values: a clause that must be T, with one side decided, decides the other (NAND(T, a) = NOT a)
moved = True
while moved:
    moved = False
    for c in keep:
        a, b = C[c]
        for u, w in ((a, b), (b, a)):
            v, neg = L[w]
            if val(u, s) == "F" and s[v] == "U":
                s[v] = "F" if neg else "T"; moved = True; say("gate", "C%d" % c, "NAND(NOT %s=T, NOT %s) must be T", "NOT %s=F" % w, "%s=%s" % (v, s[v]))
# 3. closed: every clause T, AND of them T, NAND of the AND with itself F
cl = [clause(c, s) for c in keep]; whole = AND(*cl)
say("state", "x=%s,y=%s" % (s["x"], s["y"]), *("C%d=%s" % (c, v) for c, v in zip(keep, cl)), "AND=%s" % whole, "NAND(AND,AND)=%s" % NAND(whole, whole))
one = "U" not in s.values() and whole == "T"; rc = 0 if one else 125
# check, apart from the solving: the four states counted once
models = [(x, y) for x in "TF" for y in "TF" if AND(*(clause(c, {"x": x, "y": y}) for c in keep)) == "T"]
say("check", "models of the 4 states=%d" % len(models), *("%s,%s" % m for m in models))
say("one state", "x=1,y=1" if one else "not reached", "search=0", "root=$elihu3tz", "env=$els", "exit=%d" % rc); sys.exit(rc)
