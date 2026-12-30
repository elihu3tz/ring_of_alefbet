# f.py: Python on #F, that is F by its name. The source or the pyc comes in on stdin and is run from there; no copy of either is written.
# Owner, 2026-12-30T18:36:07Z: "פייתון על  #F וYML על C++"; "הרץ py אז שנה לpyc לפני הרצה והרץ". F and @els are those of els-model/els.py.
#   f.py fwd|rev C.marshal E.marshal < F.py|F.pyc    every C=k/1440, 1 to 1440 or 1440 to 1, bit for bit with E.marshal; exit 0 or 125
#   f.py bytes < F.py|F.pyc                          the bytes of F
#   f.py code < F.py                                 the code object of F.py in marshal, without the 16 bytes of the header
import importlib.util, marshal, struct, sys
def back(L, h, o): t = L + h; u = t - L; return t + (((L - (t - u)) + (h - u)) + o)
def els(l, f): return complex(back(l.real, f[0].real, f[1].real), back(l.imag, f[0].imag, f[1].imag))
def run(b):
    code = marshal.loads(b[16:]) if b[:4] == importlib.util.MAGIC_NUMBER else compile(b, "F.py", "exec", dont_inherit=True)
    m = {}; exec(code, m); return m["F"]                     # #F
def main(m, *p):
    b = sys.stdin.buffer.read()
    if m == "code": c = compile(b, "F.py", "exec", dont_inherit=True); sys.stdout.buffer.write(marshal.dumps(c)); return 0   # c by its name, so marshal marks it as referred to, as in els-model/F.pyc
    try: f = run(b); F = marshal.loads(f)
    except Exception: print("CHNK|Python|#F is not read|exit=125"); return 125
    if m == "bytes": sys.stdout.buffer.write(f); return 0
    C, E = (marshal.loads(open(x, "rb").read()) for x in p); N = len(E); K = range(N)[::-1] if m == "rev" else range(N)
    if (len(C), len(F)) != (N, N): return 125
    bits = lambda z: struct.pack("<dd", z.real, z.imag); n = sum(bits(els(C[k][2], F[k])) == bits(E[k]) for k in K)
    print("C=%d to %d|e^s %d/%d" % (K[0] + 1, K[-1] + 1, n, N), end=""); return 0 if n == N else 125
sys.exit(main(*sys.argv[1:]))
