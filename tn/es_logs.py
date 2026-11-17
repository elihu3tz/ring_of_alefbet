# tn: e^s = log(s), computed (not solved): which s, on which branch, and what the turns of log do there.
import cmath, math, sys
sys.stdout.reconfigure(encoding="utf-8")
PI = math.pi
def LC(z):                                     # ה's reading C: angle mod pi, in (0,pi]
    t = cmath.phase(z) % PI
    return complex(math.log(abs(z)), t if t > 0 else PI)
def newton(f, df, z, n=200):
    for _ in range(n):
        z = z - f(z) / df(z)
    return z
# 1) fixed points of log, branch k: s = Log(s) + 2*pi*i*k  <=>  e^s = s
print("== fixed points e^s=s (s = log_k s), branches k")
fps = []
for k in range(-3, 4):
    s = newton(lambda z: z - cmath.log(z) - 2j*PI*k, lambda z: 1 - 1/z, complex(1+abs(k), 1.3 + 2*PI*k))
    fps.append((k, s))
    print(f"  k={k:+d} s={s.real:.10f}{s.imag:+.10f}i  |e^s-s|={abs(cmath.exp(s)-s):.1e}  |1/s|={1/abs(s):.4f}")
s0 = fps[3][1]
# 2) derivative at the principal fp: log'(s)=1/s attracts (|1/s|<1), exp'(s)=e^s=s repels (|s|>1)
print("== derivative at s0:", f"1/s = {1/s0:.6f}, |1/s| = {1/abs(s0):.6f}; e^s = s, |s| = {abs(s0):.6f}; product = 1")
print("   angle of 1/s per turn:", f"{-cmath.phase(s0):.6f} rad (the spiral)")
# node.py's tick: s <- s + DT*(log s - s), DT=1|4: linear factor 1 + DT*(1/s - 1)
DT = 0.25
f = 1 + DT*(1/s0 - 1)
print("== node tick factor at fp:", f"{f:.6f}, |.| = {abs(f):.6f}  (n saw 0.812)")
# 3) the conjugate: in reading C (angle mod pi) the lower one folds onto the upper one
c = s0.conjugate()
print("== conjugate", f"{c:.6f}", "reading C of log(conj):", f"{LC(c):.6f}", "-> e^LC(c)=", f"{cmath.exp(LC(c)):.6f}")
# 4) e^s = log(s) without s = log(s): e^s = b, log(s) = b  ->  s = e^b and b = e^s: a 2-cycle of exp
print("== 2-cycles of exp: s -> e^s -> s, with e^s != s (then e^s = log(s) on the branch that gives back s)")
seen = []
for x in range(-4, 5):
    for y in range(-2, 16):
        z0 = complex(x, y*0.9 + 0.3)
        try:
            z = newton(lambda z: cmath.exp(cmath.exp(z)) - z, lambda z: cmath.exp(cmath.exp(z) + z) - 1, z0, 80)
        except (OverflowError, ZeroDivisionError):
            continue
        if not (abs(z) < 30 and abs(cmath.exp(cmath.exp(z)) - z) < 1e-9): continue
        if abs(cmath.exp(z) - z) < 1e-6: continue          # a fixed point, already in (1)
        if any(abs(z - w) < 1e-6 for w in seen): continue
        seen.append(z)
seen.sort(key=lambda z: (abs(z), z.imag))
for z in seen[:8]:
    b = cmath.exp(z)
    k = round(((b - cmath.log(z)) / (2j*PI)).real)       # branch k with log_k(s) = e^s
    print(f"  s={z.real:.6f}{z.imag:+.6f}i  e^s={b.real:.6f}{b.imag:+.6f}i  log branch k={k}  |(e^e^s)'|={abs(cmath.exp(b)*b):.3f}")
print("  count found (|s|<30):", len(seen))
