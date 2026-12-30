"""cnot_circuit.py <spec.ymlc> <cnot-circuit.ymlc>: evaluates the diagram over K3 by the tables of spec.ymlc.
Reads two files, prints CHNK lines, writes nothing. channel.x and Node.jl are targets only and are not started.
exit 0 = every check holds, 125 = one breaks."""
import itertools, re, sys, yaml
class L(yaml.SafeLoader): pass
L.yaml_implicit_resolvers = {k: [r for r in v if r[0] != 'tag:yaml.org,2002:bool'] for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}
S, C = (yaml.load(open(p, encoding='utf-8'), L) for p in sys.argv[1:3])
K, D = S['K3'], S['K3']['domain']
KAND = lambda a, b: K['KAND'][a][K['KAND']['columns'].index(b)]
NAND = lambda a, b: K['KNOT'][KAND(a, b)]
XOR = lambda a, b: 'U' if 'U' in (a, b) else 'T' if a != b else 'F'
CNOT = lambda a, b: (a, XOR(b, a))
ids = {'CHNK Worktree': 'A', 'NAND Leaves': 'B', 'Commit DAG': 'C', 'NAND₂': 'D', 'XOR': 'E', 'HTTP Boundary': 'F', 'channel.x': 'G', 'Node.jl': 'H'}
out = lambda op, target, payload: print(f'CHNK|claude|cnot-circuit|{op}|{target}|U|{payload}')
edges = re.findall(r'^\s*(\w)(?:\[[^\]]*\])? --> (\w)', C['DIAGRAM'], re.M)
nodes = dict(re.findall(r'(\w)\[([^\]]*)\]', C['DIAGRAM']))
bad = {n: i for i, n in nodes.items()} != ids or sorted(edges) != sorted(map(tuple, 'AB BC CD CE DF EF FG FH'.split()))
out('read', 'diagram', f'nodes={len(nodes)} edges={len(edges)} {"!=" if bad else "=="}')
rc = bad
for ident in (2, 8):
    dom = S['GATES']['XOR']['ident_domain']; on = dom == 'ALL' or ident in dom
    seen, checks = {}, {'e-is-cnot-target': True, 'boundary-F-T-absent': True, 'reverse-restores-0': True, 'control-kept': True}
    for a1, b1, a2, b2 in itertools.product(D, repeat=4):
        p, q = NAND(a1, b1), NAND(a2, b2)
        d, e = NAND(p, q), XOR(p, q) if on else 'F'
        if on: checks['e-is-cnot-target'] &= CNOT(p, q) == (p, e)
        checks['boundary-F-T-absent'] &= (d, e) != ('F', 'T')
        lines = []
        for control in (d, e):
            for _ in 'GH':
                c, t = CNOT(control, 'F'); lines.append(t)
                checks['control-kept'] &= c == control
                if control != 'U': checks['reverse-restores-0'] &= CNOT(c, t)[1] == 'F'
        seen[p, q] = (d, e, lines)
    for (p, q), (d, e, l) in sorted(seen.items(), key=lambda x: [D.index(v) for v in x[0]]):
        out('row', f'ident{ident}', f'p={p} q={q} NAND2={d} XOR={e} channel.x={l[0]}{l[2]} Node.jl={l[1]}{l[3]}')
    for n, v in checks.items():
        if n == 'e-is-cnot-target' and not on: out('check', n, f'ident={ident} XOR not enabled by the spec'); continue
        rc |= not v; out('check', n, f'ident={ident} {"==" if v else "!="}')
rc = 125 if rc else 0
out('run', 'exit', f'exit={rc}'); sys.exit(rc)
