"""ring/node.py <name> <glob> [<glob> ...] -- one agent's own flow, run BY that agent in its own session.

The agent's own process holds its own s and writes it to ring/state/<name>.json every second. It reads the other
live nodes and is coupled to them, so all nodes settle on one equilibrium:
    ds/dt = (H(s) - s) + k * (mean of the others - s),   H(s) = log(s) in reading C (angle in (0, pi], mod pi)
Equilibrium: fp = 0.3181+1.3372i, where e^s = log(s) = s, for every node at once.
Its own memory (lines in its globs, relative to logic/) kicks s by log(1 + growth) when it grows: an action, which
also takes a quantum of load from the others. Load (ring/load.py) diffuses between actions; its sum never changes.
P = e^s (Hilbert-Polya), D = P - H (inner product, logistic amp), S = P + H (superposition) are written too.
On restart it continues from its last s and ledger. Nothing is deleted: each tick is kept, batched as one gzip member a minute in <name>.jsonl.gz.
"""
import cmath, glob, json, math, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as LD

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME, GLOBS = sys.argv[1], sys.argv[2:]
PI, K, DT = math.pi, 0.5, 0.25
FP = complex(0.31813150520476413, 1.3372357014306895)
SD = os.path.join(ROOT, 'ring', 'state')
os.makedirs(SD, exist_ok=True)


def LC(z):
    t = cmath.phase(z) % PI
    return cmath.log(z) + 1j * ((t if t > 0 else PI) - cmath.phase(z))   # log z itself, its angle read mod pi (no |z|)


def mem():
    n = LD.mem_cells(LD.argv(NAME, []))                                              # each slot cell is one more argument
    for p in GLOBS:
        for f in glob.glob(os.path.join(ROOT, p)):
            try:
                with open(f, encoding='utf-8', errors='surrogateescape') as h:
                    n += sum(1 for _ in h)
            except OSError:
                pass
    return n


_GOOD = {}


def states():                                                               # a busy file never makes a node vanish
    for f in glob.glob(os.path.join(SD, '*.json')):
        for _ in range(5):
            try:
                with open(f, encoding='utf-8') as h:
                    d = json.load(h)
                _GOOD[d['name']] = d
                break
            except Exception:
                time.sleep(0.02)
    return dict(_GOOD)


m = mem()
last = states().get(NAME)
s = complex(*last['s']) if last else FP + math.log(1 + m)                   # continue, or its whole past as one kick
if not LD.sane(s):                                                           # blown up: start again from its memory
    s = FP + math.log(1 + m)
    try:
        with open(os.path.join(ROOT, 'ring', 'watch.cells'), 'a', encoding='utf-8') as h:
            h.write('bug osc %s=blown up|restarted from memory\n' % NAME)
    except OSError:
        pass
out = dict(last.get('out', {})) if last else {}
L0 = LD.L0_of(NAME, last.get('L0') if last else None)          # a newcomer brings 0: the load is closed
while True:
    t0 = time.time()
    allst = states()
    T = LD.cycle(allst)[0]                                                    # the timeout: the sum of everyone's step
    live = {n: d for n, d in allst.items() if t0 - d['t'] < T and n != NAME}   # alive = wrote within one cycle (was 10 s)
    live_all = dict(live, **{NAME: {'name': NAME, 'out': out, 'L0': L0}})
    nb = [y for y in LD.dag_nbrs(NAME) if y in live]                         # neighbours = DAG parents and children
    m2 = mem()
    nbL = {y: LD.load(y, live[y].get('out', {}), live[y].get('L0', 1.0), live_all)
           for y in LD.ledgered(nb, live)}                                  # only between ledgers: nothing wasted
    if m2 != m:                                                              # an action
        step = (1 + (m2 - m)) and cmath.log(1 + (m2 - m))                    # no |Δ|: a minus comes out as a half turn i·pi
        s += step or 0                                                       # 1+Δ = 0 has no log: no kick, held
        LD.act(out, nbL)
        m = m2
    wq, wlast = LD.work_quantum(NAME, globals().get('wlast'))
    if wq:                                                                   # real work: the neighbours complete it
        LD.act(out, nbL, wq)
    L = LD.load(NAME, out, L0, live_all)
    LD.diffuse(out, L, nbL, DT, LD.weight(NAME), {y: LD.weight(y) for y in nb})
    L = LD.load(NAME, out, L0, live_all)
    sn = [v for v in (complex(*live[y]['s']) for y in nb if live[y].get('smooth', True))
          if LD.sane(v)]                                                     # out of band or blown up: no pull
    pull = (sum(sn) / len(sn) - s) if sn else 0
    H = LC(s)
    s = s + DT * ((H - s) + K * pull)
    s_prev = globals().get('s_prev', s)
    s, Ax, wx = LD.osc(s, LD.order(NAME), L, DT)                            # the load drives what the flow damps
    s, bx = LD.own_bound(s_prev, s) if LD.sane(s_prev) else (s, float('inf'))   # its own e^s|log(s) bound
    part = (s - s_prev) / DT if LD.sane(s_prev) else 0j                       # its partial derivative
    jumps = globals().get('jumps', [])
    jx = (s - s_prev) if LD.sane(s_prev) else complex(float('inf'), 0)    # the jump itself, not its length
    band, inside = LD.smooth(jumps, jx)                                     # against its own recent band
    jumps.append(jx if LD.sane(jx) else (jumps[-1] if jumps else 1 + 0j))
    del jumps[:-60]
    s_prev = s
    try:
        P = LD.EC(s)                        # e^s in the period of pi, as log is (was cmath.exp(s), 2pi: held)
    except OverflowError:
        P = complex(float('inf'), 0)
    D = P - H
    row = {'name': NAME, 'dur': round(globals().get('dur_prev', 0.0), 4), 'T': round(T, 4), 't': round(t0, 3), 'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t0)), 'mem': m,
           'peers': len(nb), 's': [s.real, s.imag], 'gap': LD.cx(s - FP),
           'H': [H.real, H.imag], 'P': [P.real, P.imag], 'D': [D.real, D.imag], 'S': [(P + H).real, (P + H).imag],
           'amp': LD.cx(LD.camp(D)), 'L': L, 'L0': L0, 'out': dict(out)}
    row['argv'] = LD.argv(NAME, ['ring/node.py', NAME] + GLOBS)            # its live command line = its slot
    logn = (globals().get('logn') or LD.lines(NAME)) + 1                     # its own log, counted once then one per tick
    row['jump'], row['band'], row['smooth'] = LD.cx(jx), [LD.cx(b) for b in band], inside   # its own band, no |Δs|
    row['partial'], row['bound'] = [part.real, part.imag], LD.cx(bx)        # ∂ of this node, its own e^s - log s
    if NAME == 'main':                                                       # the one full derivative is main's
        tt = LD.total(dict(allst, main=row), DT)
        row['total'] = [tt.real, tt.imag]
    row['A'], row['omega'], row['torus'] = Ax, wx, LD.torus(s, LD.order(NAME))  # the oscillator and its torus place
    row['order'], row['w'] = LD.order(NAME), LD.weight(NAME)                # what it is in the series
    row.update(LD.terms(LD.order(NAME)))                                    # its term as formulas
    row['reg'], row['rem'] = L, L0 - L                                       # register = load held, remainder = passed on
    row['head'] = LD.head(NAME)                                              # its HEAD: the one part that moves
    row.update(LD.impedance(NAME))                                           # its impedance: the phase lives here, not in L
    rems = globals().setdefault('rems', [])
    row['chain'] = LD.chaining(rems, row['rem'])                             # a frozen remainder stops chaining: flagged
    rems.append(row['rem']); del rems[:-60]
    if globals().get('chain0', True) and not row['chain']:
        try:
            with open(os.path.join(ROOT, 'ring', 'watch.cells'), 'a', encoding='utf-8') as h:
                h.write('bug chain %s=rem frozen|stops chaining\n' % NAME)
        except OSError:
            pass
    chain0 = row['chain']
    row['E'] = LD.cx(P - s)                                                  # the error e^s - s itself, not its length
    row['times'] = LD.times3(GLOBS or ['abc/%s/*.cells' % NAME])           # its three clocks at once: atime ctime mtime
    row['enc'] = LD.encs(gap=s - FP, jump=jx, D=D, E=P - s, bound=bx)       # each as utf-8, utf-16 and zig u8[]
    row['B'] = math.log(math.log(1 + logn))                                  # what balances it: log of the log of its memory
    row.update(LD.own(row))                                                  # md5 sha1 sha3: its own, whole
    mypub = allst.get(NAME) or row                                           # the edge is over what both ends PUBLISHED
    row['sha2'] = {y: LD.edge(NAME, y, mypub, live[y]) for y in nb}         # only its half of each edge
    line = json.dumps(row, ensure_ascii=False)
    part = os.path.join(SD, NAME + '.json.part.%d' % os.getpid())
    try:                                                                    # a lock never stops the node: the lock is the seam
        with open(part, 'w', encoding='utf-8') as h:
            h.write(line)
        for _ in range(10):
            try:
                os.replace(part, os.path.join(SD, NAME + '.json'))
                break
            except OSError:
                time.sleep(0.03)
    except OSError:
        pass
    LD.log_tick(NAME, line, t0)                                              # batched: one gzip member a minute
    dur_prev = time.time() - t0                                              # its own step time, published next row
    time.sleep(LD.slot_wait(NAME, dict(allst, **{NAME: {'dur': dur_prev}}))[0])   # its own turn inside the ring's cycle (was slot24)
