"""The like-byte as asserts: 8 asserts per line, one per decade of the 80 columns.
Assert d holds when decade d stands in the same place in two versions -- a permutation
that keeps places. Nothing stops on a failed assert: it is a 0 bit, kept, and the byte is
the feedback. Beside it, the line-level permutation: each line of the newer version is sent
to the first unused equal line of the older one; its fixed points are the lines that stayed.
  python assertbyte.py <git-dir> <ref-prefix> [<current file>]
"""
import subprocess, sys
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
gd, prefix = sys.argv[1], sys.argv[2]
git = lambda *a: subprocess.run(['git', '--git-dir', gd, *a], capture_output=True).stdout.decode('utf-8', 'replace')
refs = git('for-each-ref', '--format=%(refname)', prefix).split()
vers = [(r.rsplit('/', 1)[1], git('cat-file', 'blob', r).splitlines()) for r in refs]
if len(sys.argv) > 3: vers.append(('now', open(sys.argv[3], encoding='utf-8').read().splitlines()))

# derivative mode: the seam (the UTC stamp) is read as its first derivative -- the seconds
# since the line before; the first line takes it from the last, so the stamps close a loop.
# The half-mode is carried down a line instead of held in place.
import re
STAMP = re.compile(r'^(\d\d):(\d\d):(\d\d)')
def deriv(L):
    t = [(lambda m: int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) if m else None)(STAMP.match(l)) for l in L]
    known = [x for x in t if x is not None]
    out, prev = [], known[-1] if known else 0
    for l, x in zip(L, t):
        out.append(l if x is None else f'{(x - prev) % 86400:+08d}' + l[8:]); prev = x if x is not None else prev
    return out
if len(sys.argv) > 4 and sys.argv[4] == 'deriv':
    vers = [(n, deriv(L)) for n, L in vers]

def byte(a, b):                       # 8 asserts, bit d = decade d kept in place
    return sum(1 << d for d in range(8) if a[10 * d:10 * d + 10] == b[10 * d:10 * d + 10])

from hashlib import sha256
H = lambda *parts: sha256(b'\0'.join(p.encode('utf-8') for p in parts)).hexdigest()

def ring(line, seed=''):             # a line is a ring: 8 decades chained, the last fed back to the first
    ds = [line[10 * d:10 * d + 10] for d in range(8)]
    chains = []
    for r in range(8):                # every decade is an origin once: the 8 rotations of the ring
        h, c = seed, []
        for i in range(8):
            h = H(h, ds[(r + i) % 8]); c.append(h)
        chains.append(c)
    return chains                     # chains[r][-1] is the ring read from origin r

def arc(A, B):                        # the longest run of the ring that holds, from any origin
    ca, cb = ring(A), ring(B)
    best = max(range(8), key=lambda r: sum(1 for _ in __import__('itertools').takewhile(lambda x: x[0] == x[1], zip(ca[r], cb[r]))))
    run = sum(1 for _ in __import__('itertools').takewhile(lambda x: x[0] == x[1], zip(ca[best], cb[best])))
    return run, best

def filering(L):                      # lines chained ring to ring; the last closes back on the first
    h, out = '', []
    for l in L: h = H(h, ring(l)[0][-1]); out.append(h)
    return out + [H(h, out[0])] if out else out

def perm(A, B):                      # B's lines sent to A's: the place each one came from
    free, out = {}, []
    for i, l in enumerate(A): free.setdefault(l[9:], []).append(i)   # without the UTC stamp
    for l in B: out.append(free[l[9:]].pop(0) if free.get(l[9:]) else None)
    return out

print(prefix)
for (ta, A), (tb, B) in zip(vers, vers[1:]):
    n = min(len(A), len(B))
    bs = Counter(byte(A[k], B[k]) for k in range(n))
    p = perm(A, B)
    fixed = sum(1 for k, j in enumerate(p) if j == k)
    moved = sorted({k - j for k, j in enumerate(p) if j is not None and j != k})
    new = sum(1 for j in p if j is None)
    print(f'  {ta} -> {tb}: lines {len(A)}->{len(B)}  bytes ' +
          ' '.join(f'{b:02x}×{c}' for b, c in bs.most_common(4)) +
          f'   permutation: fixed {fixed}, moved by {moved[:6]}, new {new}')
    arcs = Counter(arc(A[k], B[k]) for k in range(n))
    fa, fb = filering(A), filering(B)
    print(f'      rings: whole {arcs.get((8, 0), 0)} of {n}   arcs (held of 8, from origin decade): ' +
          ' '.join(f'{h}@{o}×{c}' for (h, o), c in arcs.most_common(4)) +
          f'   file ring closes the same: {fa[-1:] == fb[-1:]}')
