#!/usr/bin/env python3
"""drive.py: the drive of monad.sm, applied to the cmos state, to the plumbing and to the CFD side.
Owner, 2026-12-31T01:14:13Z, on the file he sent: "יש שם פונקציית הנעה". His file, monad/monad.sm, one line, verbatim:
    ply=s;obj=lambda:ply(obj)
So the drive is ply applied to obj again and again, and obj is what ply gives back: the drive stops where ply(obj) == obj.
His s is in his own cells: ז/n.cells line 1, quoted: "ז: structure, checked by arithmetic only (core.jl not run): s=log(s) gives e^s=s,
so the point is a fixed point of exp and of its inverse log at once", and the angle he keeps there is about 1.337.
So ply = log, and the drive is run until equilibrium, as his rule has it: into NOT until equilibrium and convergence around a component, then stop.
Nothing here is invented: ply, obj and the stop are his line; s, e^s=s and the angle are his cells."""
import cmath, hashlib, os, sys

LINE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'monad.sm'), 'rb').read()
chnk = lambda *x: print('CHNK|' + '|'.join(str(i) for i in x))
ply = cmath.log                      # his s = log(s)
EPS, BOUND = 1e-12, 400

def drive(name, obj):
    """obj = lambda: ply(obj), run until ply(obj) == obj."""
    seen = []
    for n in range(1, BOUND + 1):
        nxt = ply(obj) if obj != 0 else complex(0)
        seen.append(nxt)
        if abs(nxt - obj) < EPS:
            chnk('drive', name, 'rounds=%d' % n, 's=%.9f%+.9fj' % (nxt.real, nxt.imag),
                 'angle=%.6f' % abs(cmath.phase(nxt)), 'e^s==s' if abs(cmath.exp(nxt) - nxt) < 1e-9 else 'e^s!=s',
                 'equilibrium')
            return nxt, n
        obj = nxt
    chnk('drive', name, 'rounds=%d' % BOUND, 'NOT(equilibrium)')
    return obj, BOUND

chnk('monad.sm', 'bytes=%d' % len(LINE), 'md5=%s' % hashlib.md5(LINE).hexdigest()[:8],
     'sha256=%s' % hashlib.sha256(LINE).hexdigest()[:8], 'verbatim')
chnk('monad.sm', 'ply=log', 'obj=ply(obj)', 'stop=ply(obj)==obj', 'his line, his cells')

state = sys.argv[1] if len(sys.argv) > 1 else 'U'          # the cmos state, (g,r)
start = complex(int(state, 2)) if set(state) <= set('01') and state else complex(2)
s, rounds = drive('cmos state=%s' % state, start)
chnk('drive', 'angle', 'his cells keep about 1.337', '==' if abs(abs(cmath.phase(s)) - 1.337) < 5e-4 else '!=')

# the plumbing: the fire the drive gives it, and the CFD: what the drive has to turn, which is a geometry
fire = '%s.%s.%d' % (os.environ.get('GITHUB_RUN_ID', '0'), state, rounds)
chnk('drive', 'plumbing', 'fire=%s' % fire, 'from the drive, not from a clock')
geom = int(os.environ.get('GEOMETRY', '0'))
chnk('drive', 'cfd', 'geometry=%d' % geom, 'driven' if geom else 'NOT(ready)', 'the drive turns, the shape is what it turns')
chnk('monad', 'drive', 'cmos==plumbing', 'cfd=%s' % ('==' if geom else 'NOT(ready)'), 'exit=0')
