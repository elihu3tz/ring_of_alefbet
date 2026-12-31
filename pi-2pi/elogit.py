#!/usr/bin/env python3
"""elogit.py write <file.elogit> | read <file.elogit>: exit 0 when every value returns, 125 when not, 2 on a bad line.
Owner, 2026-12-31T01:54:26Z: "דחוף PYC וELOGIT"; 01:56:48Z: "פורמט מותאם אישית"; 01:57:56Z: "לדחוף ביחד עם הpyc".
The structure is Claude's reading, open for him to change: by his rule of the moment, "type או פורמט, שמוסיפים לו אות בהתחלה או בסוף", elogit = e + logit.
  L = ln(p) - ln(1-p), base e, principal branch; back: p = 1/(1+e^-L)
  line: CHNK|elogit|<name>|p=<p>|re=<Re L>|im=<Im L in units of pi>
  p: pi (the arc fet), 2pi (the mos), and k/84, the place of mos k on the ring of 84. The boundary, k=0 and k=84, has no finite value and is written so."""
import cmath, math, re, sys
N = 84
def logit(p):
    L = cmath.log(p) - cmath.log(1 - p); return L.real, L.imag / math.pi
def back(r, i):
    s = round(i)                                             # im is a whole number of pi, so e^(-i*pi*s) is the sign (-1)^s, with no rounding
    return 1 / (1 + (-1) ** s * math.exp(-r))
def write(f):
    rows = [("pi", math.pi), ("2pi", 2 * math.pi)] + [("mos%02d" % k, k / N) for k in range(1, N)]
    out = ["CHNK|elogit|1|base=e|branch=principal|ring=%d|reading=claude, open" % N, "CHNK|elogit|mos00|p=0.0|boundary=-inf"]
    out += ["CHNK|elogit|%s|p=%r|re=%r|im=%d" % (n, p, logit(p)[0] + 0.0, round(logit(p)[1])) for n, p in rows]
    open(f, "w", encoding="utf-8", newline="\n").write("\n".join(out + ["CHNK|elogit|mos84|p=1.0|boundary=+inf"]) + "\n")
def read(f):
    lines = open(f, encoding="utf-8").read().splitlines(); v, ends, bad = {}, 0, 0
    if not lines or not lines[0].startswith("CHNK|elogit|1|base=e|"): return 2
    for l in lines[1:]:
        if re.fullmatch(r"CHNK\|elogit\|mos(00\|p=0\.0\|boundary=-inf|84\|p=1\.0\|boundary=\+inf)", l): ends += 1; continue
        m = re.fullmatch(r"CHNK\|elogit\|(\w+)\|p=([\d.e+-]+)\|re=([\d.e+-]+)\|im=(-?\d+)", l)
        if not m: print("CHNK|elogit|bad line|" + l[:60]); return 2
        p, r, i = float(m[2]), float(m[3]), int(m[4]); v[m[1]] = (r, i); bad += not math.isclose(back(r, i), p, rel_tol=1e-13)
    want = {"pi", "2pi"} | {"mos%02d" % k for k in range(1, N)}
    pair = max(abs(v["mos%02d" % k][0] + v["mos%02d" % (N - k)][0]) for k in range(1, N)) if want <= set(v) else 1
    ok = not bad and set(v) == want and ends == 2 and len(lines) == N + 4 and pair < 1e-13
    for n in ("pi", "2pi"): print("CHNK|elogit|%s|%.6f %+di*pi" % ((n,) + v[n]) if n in v else "CHNK|elogit|%s|missing" % n)
    print("CHNK|elogit|returned=%d/%d|NOT: logit(p)+logit(1-p)=%.1e|boundary=%d/2|%s" % (len(v) - bad, N + 1, pair, ends, "==" if ok else "!="))
    return 0 if ok else 125
if len(sys.argv) != 3 or sys.argv[1] not in ("write", "read"): sys.exit(2)
sys.exit(write(sys.argv[2]) if sys.argv[1] == "write" else read(sys.argv[2]))
