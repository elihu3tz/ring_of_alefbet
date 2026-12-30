#!/usr/bin/env python3
"""check.py: the 3-sphere and the 3-torus, built of tetrahedra, against the two conditions of the Poincare conjecture: closed, and simply connected.
Owner, 2026-12-30T22:51:16Z: "כעת תבדוק בהרצה ב$els $elihu3tz אפ אני גם מוסיף לפואנקרה טורוס"
Counted here, over the integers: homology (Smith form), closedness (every triangle in two tetrahedra, every vertex link a sphere), the edge-path group.
Known theorems, named and not proved here: Perelman (closed and simply connected: the 3-sphere); a closed 3-manifold whose group is Z^3 is the 3-torus.
exit 0 every count is as the theorems say, 125 one is not."""
import sys
from itertools import combinations, permutations, product
sys.stdout.reconfigure(encoding="utf-8"); rc = 0
def eq(name, got, want):
    global rc; ok = got == want; rc = rc if ok else 125; print("CHNK|poincare|%s|%s%s%s" % (name, got, "==" if ok else "!=", want))
def faces(top, k): return sorted({f for t in top for f in combinations(sorted(t), k + 1)})
def smith(rows):
    """the diagonal of the Smith form of a sparse integer matrix, rows = {column: value}"""
    rows = [dict(r) for r in rows if r]; diag = []
    while rows:
        i, j = min(((i, j) for i, r in enumerate(rows) for j in r), key=lambda p: (abs(rows[p[0]][p[1]]), len(rows[p[0]])))
        while True:
            p = rows[i]; a = p[j]; again = False
            for k, r in enumerate(rows):
                if k != i and j in r:
                    q = r[j] // a
                    for c, v in p.items():
                        n = r.get(c, 0) - q * v
                        if n: r[c] = n
                        else: r.pop(c, None)
                    if j in r: again = True
            if again: i = min((k for k, r in enumerate(rows) if j in r), key=lambda k: abs(rows[k][j])); continue
            rest = [c for c in p if c != j]; bad = [c for c in rest if p[c] % a]          # the column is clear: column steps touch this row only
            if not bad: break
            c = bad[0]; q = p[c] // a
            for r in rows:
                if j in r:
                    n = r.get(c, 0) - q * r[j]
                    if n: r[c] = n
                    else: r.pop(c, None)
            j = c
        diag.append(abs(rows[i][j])); rows.pop(i); rows = [r for r in rows if r]
    return diag
def homology(top, dim=3):
    F = [faces(top, k) for k in range(dim + 1)]; at = [{f: i for i, f in enumerate(x)} for x in F]
    D = [[]] + [smith([{at[k - 1][f[:i] + f[i + 1:]]: (-1) ** i for i in range(k + 1)} for f in F[k]]) for k in range(1, dim + 1)] + [[]]
    out = []
    for k in range(dim + 1):
        b = len(F[k]) - len(D[k]) - len(D[k + 1]); t = [d for d in D[k + 1] if d > 1]
        out.append(" + ".join((["Z^%d" % b] if b > 1 else ["Z"] if b else []) + ["Z/%d" % d for d in t]) or "0")
    return ",".join(out), sum((-1) ** k * len(x) for k, x in enumerate(F))
def closed(top):
    def two(t, k): return all(sum(set(f) <= set(x) for x in t) == 2 for f in faces(t, k))
    n = {}
    for t in top:
        for f in combinations(sorted(t), 3): n[f] = n.get(f, 0) + 1
    links = ([tuple(sorted(set(t) - {v})) for t in top if v in t] for v in {v for t in top for v in t})
    return set(n.values()) == {2} and all(two(l, 1) and homology(l, 2) == ("Z,0,Z", 2) for l in links)
def group(top):
    """edge-path group: a tree is taken to the point, a triangle is a relation; generators that a relation gives away are taken out. returns what is left"""
    V, E, T = faces(top, 0), faces(top, 1), faces(top, 2); seen = {V[0][0]}; tree = set(); grow = True
    while grow:
        grow = False
        for a, b in E:
            if (a in seen) != (b in seen): seen |= {a, b}; tree.add((a, b)); grow = True
    gen = {e: i + 1 for i, e in enumerate(e for e in E if e not in tree)}
    def red(w):
        o = []
        for x in w:
            if o and o[-1] == -x: o.pop()
            else: o.append(x)
        while len(o) > 1 and o[0] == -o[-1]: o = o[1:-1]
        return o
    rel = [red([g for g in (gen.get((a, b), 0), gen.get((b, c), 0), -gen.get((a, c), 0)) if g]) for a, b, c in T]; left = set(gen.values())
    while True:
        rel = [r for r in rel if r]
        pick = min(((len(r), i, x) for i, r in enumerate(rel) for x in set(map(abs, r)) if sum(abs(y) == x for y in r) == 1), default=None)
        if not pick: return len(left), len(rel)
        _, i, x = pick; r = rel.pop(i); k = next(k for k, y in enumerate(r) if abs(y) == x); w = [-y for y in reversed(r[k + 1:] + r[:k])]
        w = w if r[k] > 0 else [-y for y in reversed(w)]; inv = [-y for y in reversed(w)]; left.discard(x)
        rel = [red([z for y in s for z in (w if y == x else inv if y == -x else [y])]) for s in rel]
sphere = list(combinations(range(5), 4))
def cube(d, n=3):
    top = []
    for p in product(range(n), repeat=d):
        for s in permutations(range(d)):
            q = list(p); t = [tuple(q)]
            for a in s: q[a] = (q[a] + 1) % n; t.append(tuple(q))
            top.append(tuple(t))
    return top
torus = cube(3)
def add(A, B):
    """the connected sum: one tetrahedron out of each, the two holes glued"""
    a, b = A[0], B[0]; m = dict(zip(b, (("A", v) for v in a)))
    return [tuple(sorted((("A", v) for v in t), key=str)) for t in A[1:]] + [tuple(sorted((m.get(v, ("B", v)) for v in t), key=str)) for t in B[1:]]
def names(top): i = {v: k for k, v in enumerate(sorted({v for t in top for v in t}, key=str))}; return [tuple(sorted(i[v] for v in t)) for t in top]
torus = names(torus); both = names(add(sphere, torus))
for name, top, H in (("S3", sphere, "Z,0,0,Z"), ("T3", torus, "Z,Z^3,Z^3,Z"), ("S3 with T3 added", both, "Z,Z^3,Z^3,Z")):
    print("CHNK|poincare|%s|tetrahedra=%d|vertices=%d" % (name, len(top), len(faces(top, 0))))
    eq(name + "|closed", closed(top), True); h, x = homology(top); eq(name + "|H0,H1,H2,H3", h, H); eq(name + "|euler", x, 0)
g = {n: group(t) for n, t in (("S3", sphere), ("T3", torus))}
eq("S3|edge-path group, generators,relations left", g["S3"], (0, 0)); eq("T3|edge-path group, generators left", g["T3"][0], 3)
# the torus inside the sphere: S3 is the join of two circles, and the surface half way between them is circle x circle, with a solid torus on each side
ring = [(0, 1), (1, 2), (0, 2)]; join = [a + tuple(v + 3 for v in b) for a in ring for b in ring]
eq("S3 as two circles joined|closed", closed(join), True); eq("S3 as two circles joined|H0,H1,H2,H3", homology(join)[0], "Z,0,0,Z"); eq("S3 as two circles joined|generators,relations left", group(join), (0, 0))
mid = names([t for a in range(3) for b in range(3) for t in (((a, b), ((a + 1) % 3, b), ((a + 1) % 3, (b + 1) % 3)), ((a, b), (a, (b + 1) % 3), ((a + 1) % 3, (b + 1) % 3)))])
h, x = homology(mid, 2); eq("the surface between the two circles|H0,H1,H2", h, "Z,Z^2,Z"); eq("the surface between the two circles|euler", x, 0)
simply = {n: v == (0, 0) for n, v in g.items()}
for n in ("S3", "T3"): print("CHNK|poincare|conditions|%s|closed==|simply connected%s|%s" % (n, "==" if simply[n] else "!=", "0" if simply[n] else "125"))
print("CHNK|poincare|exit=%d" % rc); sys.exit(rc)
