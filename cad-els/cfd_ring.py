#!/usr/bin/env python3
"""cfd_ring.py: the CFD side of the torus as a closed ring, up to the point his definition is needed.
Owner, 2026-12-31T01:23:45Z, asked how the flow enters it: "טבעת סגורה" — so no cut, no inlet and no outlet, and the flow goes around the ring.
What flows in it, and what drives it, are NOT(defined) by him yet, so nothing here picks a fluid, a pressure or a velocity:
the run reads cad-els/flow.params when it exists and otherwise prints NOT(set) and leaves the solve NOT(executed).
The geometry below needs no fluid: it is read from his own files, cad-els/exports/torus.step, torus.stl and torus.params.
The drive is his monad.sm, as monad/drive.py has it: ply=log, obj=ply(obj), stop where ply(obj)==obj."""
import hashlib, math, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
chnk = lambda *x: print('CHNK|' + '|'.join(str(i) for i in x))
read = lambda p: open(os.path.join(HERE, p), 'rb').read()

step, stl, par = read('exports/torus.step'), read('exports/torus.stl'), read('torus.params').decode()
for n, b in (('torus.step', step), ('torus.stl', stl)):
    chnk('ring', n, 'bytes=%d' % len(b), 'sha256=%s' % hashlib.sha256(b).hexdigest()[:8])
p = {k: float(v) for k, v in re.findall(r'"(\w+)"=\s*([\d.]+)mm', par)}
chnk('ring', 'params', '|'.join('%s=%gmm' % kv for kv in sorted(p.items())), 'his file')
chnk('ring', 'step', 'schema=%s' % ('AP214' if b'AUTOMOTIVE_DESIGN' in step else 'U'),
     'units=%s' % ('mm' if b'MILLI' in step else 'U'), 'solid=%d' % step.count(b'MANIFOLD_SOLID_BREP'),
     'closed_shell=%d' % step.count(b'CLOSED_SHELL'), 'toroidal=%d' % step.count(b'TOROIDAL_SURFACE'))

n = struct.unpack('<I', stl[80:84])[0]; off, vol, edges = 84, 0.0, {}
xs = ys = zs = None
for _ in range(n):
    v = struct.unpack('<12fH', stl[off:off + 50]); off += 50
    t = [v[3:6], v[6:9], v[9:12]]
    a, b2, c = t
    vol += (a[0] * (b2[1] * c[2] - b2[2] * c[1]) - a[1] * (b2[0] * c[2] - b2[2] * c[0]) + a[2] * (b2[0] * c[1] - b2[1] * c[0])) / 6
    for i, j in ((0, 1), (1, 2), (2, 0)):
        k = frozenset((t[i], t[j])); edges[k] = edges.get(k, 0) + 1
    for q in t:
        xs = (min(xs[0], q[0]), max(xs[1], q[0])) if xs else (q[0], q[0])
        ys = (min(ys[0], q[1]), max(ys[1], q[1])) if ys else (q[1], q[1])
        zs = (min(zs[0], q[2]), max(zs[1], q[2])) if zs else (q[2], q[2])
open_edges = sum(1 for c in edges.values() if c != 2)
chnk('ring', 'stl', 'facets=%d' % n, 'closed=%s' % ('T' if open_edges == 0 else 'F'), 'unmatched=%d' % open_edges)
chnk('ring', 'stl', 'volume=%.1fmm3' % abs(vol), 'bbox=%.0fx%.0fx%.0f' % (xs[1] - xs[0], ys[1] - ys[0], zs[1] - zs[0]))

R, r = p.get('major', 0), p.get('minor', 0)
if R and r:
    chnk('ring', 'closed', 'length=2*pi*R=%.3fmm' % (2 * math.pi * R), 'area=pi*r^2=%.3fmm2' % (math.pi * r * r),
         'hydraulic diameter=2r=%gmm' % (2 * r), 'volume=2*pi^2*R*r^2=%.1fmm3' % (2 * math.pi ** 2 * R * r * r),
         'read==%s' % ('==' if abs(abs(vol) - 2 * math.pi ** 2 * R * r * r) / (2 * math.pi ** 2 * R * r * r) < 0.01 else '!='))
    chnk('ring', 'closed', 'inlet=0', 'outlet=0', 'wall=the whole surface', 'periodic around the ring')

flow = os.path.join(HERE, 'flow.params')
if os.path.exists(flow):
    chnk('ring', 'flow', open(flow).read().strip().replace('\n', '|'), 'his file')
    chnk('ring', 'solve', 'NOT(executed)', 'no solver in this run')
    sys.exit(0)
chnk('ring', 'flow', 'fluid=NOT(set)', 'drive=NOT(set)', 'cad-els/flow.params=NOT(found)')
chnk('ring', 'solve', 'NOT(executed)', 'the shape is ready, what flows is his')
