#!/usr/bin/env python3
"""stream.py: the five drive lines of monad/drive.chnk checked, and then streamed in the plumbing current.
Owner, 2026-12-31T11:53:32Z: "לקחת את הפרטים ולהפוך למשהו אחר. אולי לmonad.sm ולהזרים בזרם"; 11:54:36Z: "לדחוף ולהזרים";
11:55:11Z: "אם זה עובד זו יכולה להיות מתודה של מידע מנוון".
Each line is one shot of his monad.sm, as monad/drive.py has it: ply=log, obj=ply(obj), stop where ply(obj)==obj.
Here every line is checked at its own point, ply(s)==s and e^s==s, and then the lines join the ring as mos,
with the arc and the current of his own circuit, read from cad-els/ring_flow.py. Nothing is deleted and no source is read here."""
import cmath, importlib.util, os, re, sys

chnk = lambda *x: print('CHNK|' + '|'.join(str(i) for i in x))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('ring_flow', os.path.join(HERE, '..', 'cad-els', 'ring_flow.py'))
rf = importlib.util.module_from_spec(spec); sys.stdout = open(os.devnull, 'w'); spec.loader.exec_module(rf); sys.stdout = sys.__stdout__

raw = open(os.path.join(HERE, 'drive.chnk')).read().strip().splitlines()
pts, ok = [], 0
for ln in raw:
    m = re.match(r'CHNK\|drive\|form=(\d+)\|rounds=(\d+)\|s=([-\d.]+)([+-][\d.]+)j\|e\^s==s=(\w+)', ln.strip())
    if not m:
        chnk('stream', 'line', 'NOT(read)'); continue
    form, rounds, s = m[1], int(m[2]), complex(float(m[3]), float(m[4]))
    fix = abs(cmath.log(s) - s) < 1e-9 and abs(cmath.exp(s) - s) < 1e-9
    ok += fix; pts.append(s)
    chnk('stream', 'form=%s' % form, 'rounds=%d' % rounds, 's=%.9f%+.9fj' % (s.real, s.imag),
         'angle=%.6f' % abs(cmath.phase(s)), 'ply(s)==s' if fix else 'ply(s)!=s', 'e^s==s' if fix else 'e^s!=s')
chnk('stream', 'lines=%d' % len(raw), 'at their point=%d' % ok, '==' if ok == len(raw) else '!=')
one = all(abs(p - pts[0]) < 1e-12 for p in pts) if pts else False
chnk('stream', 'distinct points=%d' % (1 if one else len({(round(p.real, 12), round(p.imag, 12)) for p in pts})),
     'the five end on the same point' if one else 'they end apart',
     'degenerate' if one else 'NOT(degenerate)')

base = int(os.environ.get('MOS', '78'))
cur0, v0 = rf.ring(base)
cur1, v1 = rf.ring(base + len(pts))
chnk('stream', 'ring', 'mos=%d' % base, 'I=%.6fmA' % (cur0[0] * 1e3), 'V=%.4f' % v0)
chnk('stream', 'ring', 'mos=%d with the five' % (base + len(pts)), 'I=%.6fmA' % (cur1[0] * 1e3), 'V=%.4f' % v1,
     '==' if abs(cur1[0] - cur0[0]) < 1e-12 else '!=', 'per line=+%.6f V' % ((v1 - v0) / max(len(pts), 1)))
chnk('stream', 'streamed=%d' % len(pts), 'deleted=0', 'exit=0')
