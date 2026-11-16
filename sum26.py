"""abc/ע/sum26.py -- read only. Checks the ledger rule (abc/ע/ledger.rule.cells) on ring/state/*.json.

edge F(i|j) = out_i[j] - out_j[i]  (one number per edge; each end wrote only its own half)
L_i = L0_i - sum_j F(i|j) + gifts(i)     (gifts are not read here: reported as 0, so the check is the bare rule)
sum over members of L_i must equal sum of L0 = closed total 26.
"""
import json, os, glob, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = os.path.join(ROOT, 'ring')
closed = json.load(open(os.path.join(R, 'closed.json'), encoding='utf-8'))
members = closed['members']
total = closed['total']

S = {}
for f in glob.glob(os.path.join(R, 'state', '*.json')):
    n = os.path.basename(f)[:-5]
    if n in members:
        try:
            S[n] = json.load(open(f, encoding='utf-8'))
        except Exception:
            pass

missing = [m for m in members if m not in S]
L = {}
bad_edges = []
for i in members:
    if i not in S:
        continue
    flux = 0.0
    for j in members:
        if j == i:
            continue
        oi = S[i].get('out', {}).get(j, 0.0)
        oj = S.get(j, {}).get('out', {}).get(i, 0.0) if j in S else None
        if oj is None:
            bad_edges.append((i, j, 'other end missing'))
            oj = 0.0
        if j in S and S[i].get('t') is not None and S[j].get('t') is not None:
            pass
        flux += oi - oj
    L[i] = S[i].get('L0', 1.0) - flux

s = sum(L.values())
print('members', len(members), 'live state', len(S), 'missing', missing)
print('sum L (rule) = %.6f   closed total = %s   diff = %.6f' % (s, total, s - (total or 0)))
print('edges with a missing end:', len(bad_edges))
sys.exit(0 if abs(s - (total or 0)) < 1e-6 and not missing else 1)
