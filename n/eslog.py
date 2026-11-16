# n: roots of F(s) = e^s - log(s), principal log (P) and reading C (angle in (0,pi]); Newton from a grid, every root kept.
# A root with e^s = s is a fixed point; a root with e^s != s is a period-2 point of exp: w = e^s, s = e^w, and log(s) = w only if Im w is in the branch.
import cmath, math
PI = math.pi
def LP(z): return cmath.log(z)
def LC(z):
    t = cmath.phase(z) % PI
    return complex(math.log(abs(z)), t if t > 0 else PI)
def roots(L):
    out = []
    for a in [x * 0.5 for x in range(-8, 13)]:
        for b in [y * 0.5 for y in range(-30, 31)]:
            s = complex(a, b)
            if s == 0: continue
            try:
                for _ in range(80):
                    f = cmath.exp(s) - L(s); d = cmath.exp(s) - 1 / s
                    s2 = s - f / d
                    if abs(s2 - s) < 1e-14: s = s2; break
                    s = s2
                if abs(cmath.exp(s) - L(s)) < 1e-10 and not any(abs(s - r) < 1e-7 for r in out):
                    out.append(s)
            except (OverflowError, ZeroDivisionError, ValueError):
                pass
    return sorted(out, key=lambda z: (round(abs(z.imag), 6), z.imag))
for nm, L in (("P", LP), ("C", LC)):
    print("== reading", nm)
    for s in roots(L):
        w = cmath.exp(s)
        kind = "fixed e^s=s" if abs(w - s) < 1e-8 else "2-cycle s->e^s=%.6f%+.6fi->s" % (w.real, w.imag)
        print(" s=%.10f%+.10fi  |e^s|=%.4f  slope e^s*s (2-cycle mult)=%.4f  %s" % (s.real, s.imag, abs(w), abs(w * s), kind))
