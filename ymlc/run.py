#!/usr/bin/env python3
"""YMLC runner: reads spec.ymlc, evaluates it by its own K3 tables, writes run.ymlc.
Reads only. No git writes, no gate is activated (EXECUTION: EXPLICIT_ONLY)."""
import sys, yaml
# YAML 1.1 reads bare T/F as strings, but keep them as text explicitly
class L(yaml.SafeLoader): pass
L.yaml_implicit_resolvers = {k: [r for r in v if r[0] != 'tag:yaml.org,2002:bool']
                             for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}
src, out = sys.argv[1], sys.argv[2]
raw = open(src, 'rb').read()
S = yaml.load(raw.decode('utf-8'), Loader=L)
K = S['K3']
def tab(name):
    t = K[name]; c = t['columns']
    return lambda a, b: t[a][c.index(b)]
KAND, KOR = tab('KAND'), tab('KOR')
KNOT = lambda a: K['KNOT'][a]
NAND = lambda a, b: KNOT(KAND(a, b))
def kall(xs):
    r = 'T'
    for x in xs: r = KAND(r, x)
    return r
res = {}
# 1. K3 laws over the domain
D = K['domain']
res['KNOT_involution'] = kall('T' if KNOT(KNOT(a)) == a else 'F' for a in D)
res['KAND_commutative'] = kall('T' if KAND(a, b) == KAND(b, a) else 'F' for a in D for b in D)
res['KOR_commutative'] = kall('T' if KOR(a, b) == KOR(b, a) else 'F' for a in D for b in D)
res['DE_MORGAN'] = kall('T' if KNOT(KAND(a, b)) == KOR(KNOT(a), KNOT(b)) else 'F' for a in D for b in D)
# 2. truth table: derived columns from EVALUATION
cols = S['TRUTH_TABLE']['columns']
rows = []
for r in S['TRUTH_TABLE']['rows']:
    v = dict(zip(cols, [str(x) for x in r]))
    two = v['IDENT'] == '2'
    xor = v['XOR'] if two else 'F'
    and_ = v['AND'] if two else 'F'
    gi = v['NAND']
    gh = NAND(xor, and_)
    par = KAND(gi, gh)
    got = [v['IDENT'], v['NAND'], xor, and_, gi, gh, par]
    ok = 'T' if got == [v[c] for c in cols] else 'F'
    rows.append({'row': [v[c] for c in cols], 'computed': got, 'match': ok})
res['TRUTH_TABLE'] = kall(x['match'] for x in rows)
# 3. NOT_MATRIX from left_family x right_family
G = S['GATES']['NOT']; dom = S['ADJACENCY']['domain']
lf, rf = set(G['left_family']), set(G['right_family'])
M = [[1 if (a in lf and b in rf) or (a in rf and b in lf) else 0 for b in dom] for a in dom]
res['NOT_MATRIX'] = 'T' if M == S['ADJACENCY']['NOT_MATRIX'] else 'F'
# 4. IDENT_MASK from ident_domain
def mask(two):
    return {g: 1 if S['GATES'][g]['ident_domain'] == 'ALL' or (two and 2 in S['GATES'][g]['ident_domain']) else 0 for g in dom}
res['IDENT_MASK'] = 'T' if mask(True) == S['ADJACENCY']['IDENT_MASK']['IDENT_2'] and mask(False) == S['ADJACENCY']['IDENT_MASK']['OTHER_IDENT'] else 'F'
# 5. complement restores
C = G['complement']
res['NOT_restore'] = kall('T' if C[C[f]] == f else 'F' for f in C)
# 6. the live gates: WORKS = KAND(ENABLED, VERIFIED); nothing is verified by this runner
W = S['EVALUATION']['works']
works = {g: W[g] for g in ('NAND', 'XOR', 'AND', 'NOT')}
gi = works['NAND']; gh = NAND(works['XOR'], works['AND'])
spec_ok = kall(res.values())
run = {
    '.WRITING': 'YMLC',
    'SOURCE': {'file': src, 'bytes': len(raw)},
    'RUN': {k: v for k, v in res.items() if k != 'TRUTH_TABLE'} | {'TRUTH_TABLE': res['TRUTH_TABLE']},
    'TRUTH_TABLE_ROWS': rows,
    'SPEC_CONSISTENT': spec_ok,
    'LIVE': {'WORKS': works, 'GITIGNORE': gi, 'GITHISTORY': gh, 'PARALLEL': KAND(gi, gh)},
    'WRAPUP': {'FORMAT': 'YMLC', 'VALIDATION': spec_ok, 'EXECUTION': 'NOT_RUN', 'ACTIVATION': 'F',
               'GIT_WRITE': 'F', 'HEAD_MUTATION': 'F'},
    '.END': 'YMLC',
}
open(out, 'w').write(yaml.safe_dump(run, allow_unicode=True, sort_keys=False, width=120))
print(f"SPEC_CONSISTENT {spec_ok}", *(f"{k}={v}" for k, v in res.items()), f"LIVE PARALLEL={run['LIVE']['PARALLEL']}")
sys.exit(0 if spec_ok == 'T' else 1)
