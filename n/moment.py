# n: one moment of the ring (2026-11-16T03:45:00Z): Gram, Hadamard and a held Hamiltonian for n and its 3 channels.
# Reads the first row at or after T in each ring/state/<x>.jsonl (from the tail, nothing is written to ring).
# Output goes to logic/n/moment.out (not .cells: n's node reads n/*.cells and every line there kicks its s).
import json, os, sys
T = 1794800700.0
SD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ring', 'state')
NAMES = ['n', 'tn', 'א', 'tmp']

def row_at(name):
    p = os.path.join(SD, name + '.jsonl')
    with open(p, 'rb') as h:
        h.seek(0, 2); size = h.tell(); back = min(size, 4_000_000); h.seek(size - back)
        lines = h.read().decode('utf-8', 'replace').splitlines()[1:]
    best = None
    for l in lines:
        try: d = json.loads(l)
        except Exception: continue
        if d.get('t', 0) >= T and (best is None or d['t'] < best['t']): best = d
    return best

R = {x: row_at(x) for x in NAMES}
out = []
for x in NAMES:
    d = R[x]
    out.append('%s t=%s utc=%s s=%s H=%s P=%s D=%s gap=%s' % (x, d['t'], d['utc'], d['s'], d['H'], d['P'], d['D'], d['gap']) if d else '%s none at T' % x)
V = {x: R[x]['H'] + R[x]['P'] for x in NAMES if R[x]}            # v = (H.re, H.im, P.re, P.im)
Dv = {x: R[x]['D'] for x in NAMES if R[x]}
dot = lambda a, b: sum(p * q for p, q in zip(a, b))
ks = list(V)
out.append('Gram of v=(H,P) over ' + ' '.join(ks))
for i in ks: out.append('  ' + i + ' ' + ' '.join('%.6f' % dot(V[i], V[j]) for j in ks))
out.append('Gram of D over ' + ' '.join(ks))
for i in ks: out.append('  ' + i + ' ' + ' '.join('%.3e' % dot(Dv[i], Dv[j]) for j in ks))
for x in ks:
    H, P = R[x]['H'], R[x]['P']
    out.append('Hadamard %s H∘P=(%.6f, %.6f)  energy |D|^2=%.3e  |H|^2=%.6f' % (x, H[0]*P[0], H[1]*P[1], dot(Dv[x], Dv[x]), dot(H, H)))
if 'n' in V:
    for x in ks:
        if x != 'n': out.append('Hadamard v_n∘v_%s=%s' % (x, ['%.6f' % (p*q) for p, q in zip(V['n'], V[x])]))
txt = '\n'.join(out)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'moment.out'), 'w', encoding='utf-8').write(txt + '\n')
print(txt)
