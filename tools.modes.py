"""Mode, half-mode, mode-and-a-half -- one runtime each, over every history the envelope keeps.
  mode  : each line is a ring of 8 decade digests, read as written (the seam is the UTC stamp)
  half  : the seam read as its derivative (seconds since the line before, the first from the last)
  both  : mode and a half together: a line counts 1 when its ring holds as written and 1/2 more
          when it holds through the derivative -- the whole is 3/2, closed and open at once
  chance: the same as `both`, but each line is compared with the line half a file away
          (k + n/2, the half-mode rotation): what still "holds" there is coincidence
  python modes.py <git-dir> <mode>     -> one line per history: name  held/of
"""
import re, subprocess, sys
from fractions import Fraction as F
from hashlib import sha256
sys.stdout.reconfigure(encoding='utf-8')
gd, mode = sys.argv[1], sys.argv[2]
git = lambda *a: subprocess.run(['git', '--git-dir', gd, *a], capture_output=True).stdout
H = lambda a, b: sha256(a.encode() + b'\0' + b.encode('utf-8')).hexdigest()

def ring(l):                                  # read from origin 0, closed back onto it
    ds, h = [l[10 * d:10 * d + 10] for d in range(8)], ''
    for d in ds + ds[:1]: h = H(h, d)
    return h

STAMP = re.compile(r'^(\d\d):(\d\d):(\d\d)')
def deriv(L):
    t = [(lambda m: int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) if m else None)(STAMP.match(l)) for l in L]
    prev, out = next((x for x in reversed(t) if x is not None), 0), []
    for l, x in zip(L, t):
        out.append(l if x is None else f'{(x - prev) % 86400:+08d}' + l[8:]); prev = x if x is not None else prev
    return out

refs = git('for-each-ref', '--format=%(refname)', 'refs/versions/').decode().split()
hist = {}
for r in refs: hist.setdefault(r.rsplit('/', 1)[0][len('refs/versions/'):], []).append(r)
for name, rs in sorted(hist.items()):
    vers = [git('cat-file', 'blob', r).decode('utf-8', 'replace').splitlines() for r in sorted(rs)]
    held, of = F(0), 0
    for A, B in zip(vers, vers[1:]):
        n = min(len(A), len(B))
        if n == 0: continue
        Bs = [B[(k + n // 2) % n] for k in range(n)] if mode == 'chance' else B
        a, b = [ring(l) for l in A[:n]], [ring(l) for l in Bs[:n]]
        da, db = [ring(l) for l in deriv(A)[:n]], [ring(l) for l in deriv(list(Bs))[:n]]
        for k in range(n):
            whole, half = a[k] == b[k], da[k] == db[k]
            held += {'mode': whole, 'half': half}.get(mode, whole + F(half, 2))
        of += n
    print(f'{name}\t{held}/{of}')
