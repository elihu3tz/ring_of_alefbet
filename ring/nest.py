"""ring/nest.py <root> -- nested nodes: one process per parent hosts its whole subtree of derivatives.

The tree is who derived whom (TREE below, also held in ring/tree.cells). Each nested node keeps its own s and
writes ring/state/<name>.json(l) with "host": <root>, like node.py, so the page and the others read it the same way.
Coupling follows the tree: a node is pulled to the mean of its parent and children, hosted here or elsewhere:
    ds/dt = (log(s) - s) + k * (mean(tree neighbours) - s)       log in reading C, angle in (0, pi], mod pi
Load (ring/load.py): each node also carries a conserved load L. Between actions it diffuses to its tree
neighbours; an action (its memory grows) takes a quantum from them. Sum of L over all nodes never changes.
A node fresh from another process is read, not simulated; when it stops, this host carries it on from its last
s and its last out-ledger, so neither the sheet nor the load has a gap. Nothing is deleted.
"""
import cmath, glob, json, math, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as LD

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SD = os.path.join(ROOT, 'ring', 'state')
PI, K, DT, FRESH = math.pi, 0.5, 0.25, 3.0
FP = complex(0.31813150520476413, 1.3372357014306895)
HOST = sys.argv[1]

TREE = {                                     # child: parent   (who derived whom)
    'א': 'main', 'ה': 'main', 'מרכזיה': 'main',      # מרכזיה: the operator, a process in main's nest, 0 load
    'ב': 'א', 'ג': 'ב', 'ד': 'ג', 'tmp': 'א', 'n': 'א', 'tn': 'tmp',
    'ו': 'ה', 'ז': 'ו', 'ח': 'ז', 'ט': 'ח', 'י': 'ט', 'כ': 'י', 'ל': 'כ', 'מ': 'ל', 'נ': 'מ',
    'ס': 'נ', 'ע': 'ס', 'פ': 'ע', 'צ': 'פ', 'ק': 'צ', 'ר': 'ק', 'ש': 'ר', 'ת': 'ש',
}
GLOBS = {
    'main': ['std/requests.cells', 'std/roles.cells', 'std/members.cells'],
    'מרכזיה': ['ring/operator.cells'],
    'א': ['std/return_01.cells', 'std/return_04.cells', 'ring/*.cells'],
    'ב': ['std/seed_02.txt', 'std/return_02.cells'], 'ג': ['std/return_03.cells'], 'ד': ['std/return_04.cells'],
    'tmp': ['tmp/*.cells'], 'n': ['n/*.cells'], 'tn': ['tn/*.cells'],
    'ה': ['std/return_05.cells', 'std/seed_06.txt'], 'ו': ['std/verify_*.cells'],
    'ז': ['std/return_07.cells', 'std/seed_08.txt'],
}
for L_ in 'חטיכלמנסעפצקרשת':
    GLOBS[L_] = ['abc/%s/*.cells' % L_]


def subtree(r):
    out, todo = [], [r]
    while todo:
        x = todo.pop()
        out.append(x)
        todo += [c for c, p in TREE.items() if p == x]
    return out


def nbrs(x):                                  # coupling and sha2 edges follow the DAG (ring/dag.cells); TREE only hosts
    return LD.dag_nbrs(x)


def LC(z):
    t = cmath.phase(z) % PI
    return cmath.log(z) + 1j * ((t if t > 0 else PI) - cmath.phase(z))   # log z itself, its angle read mod pi (no |z|)


def mem(x):
    n = LD.mem_cells(LD.argv(x, []))         # each slot cell is one more argument; the core cells carry no current
    for p in GLOBS.get(x, []):
        for f in glob.glob(os.path.join(ROOT, p)):
            try:
                with open(f, encoding='utf-8', errors='surrogateescape') as h:
                    n += sum(1 for _ in h)
            except OSError:
                pass
    return n


_GOOD = {}


def states():                                # a busy file never makes a node vanish: keep its last good state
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


def write(x, row):
    line = json.dumps(row, ensure_ascii=False)
    part = os.path.join(SD, x + '.json.part.' + HOST)
    try:                                     # Windows: a reader may hold the file open; the lock is the seam, never a stop
        with open(part, 'w', encoding='utf-8') as h:
            h.write(line)
        for _ in range(10):
            try:
                os.replace(part, os.path.join(SD, x + '.json'))
                break
            except OSError:
                time.sleep(0.03)
    except OSError:
        pass
    LD.log_tick(x, line)                     # batched: one gzip member a minute in <name>.jsonl.gz, nothing dropped


os.makedirs(SD, exist_ok=True)
MINE = subtree(HOST)
st = {}
S0 = states()
for x in MINE:                               # start from the last s and ledger if there are, else from its whole past
    d = S0.get(x)
    m = mem(x)
    s0 = complex(*d['s']) if d else FP + math.log(1 + m)
    if not LD.sane(s0):                      # its last state blew up (the unbounded drive): start again from its memory;
        s0 = FP + math.log(1 + m)            # the blown-up ticks stay in its .jsonl, and the event is held as a bug
        try:
            with open(os.path.join(ROOT, 'ring', 'watch.cells'), 'a', encoding='utf-8') as h:
                h.write('bug osc %s=blown up|restarted from memory\n' % x)
        except OSError:
            pass
    st[x] = {'s': s0, 'mem': m,
             'out': dict(d.get('out', {})) if d else {}, 'L0': LD.L0_of(x, d.get('L0') if d else None)}

while True:
    t0 = time.time()
    seen = states()
    T = LD.cycle(seen)[0]                    # the timeout: the sum of everyone's step, shared writers once
    for x in MINE:
        d = seen.get(x)
        # bug two writers (2026-11-17): a node's own row carries no 'host', so a nest named like the node never yielded to it,
        # and any nest wrote over it whenever it was older than FRESH (3 s). The user: "Each its own node". A row written by
        # its own node (no 'host') is read, never written, while it is under a minute old.
        own = d and 'host' not in d and t0 - d['t'] < T   # within one cycle (was 60 s)
        if own or (d and d.get('host', x) != HOST and t0 - d['t'] < T):   # one cycle (was FRESH, 3 s)
            st[x]['s'] = complex(*d['s'])    # alive in its own process: read it, do not simulate it
            st[x]['out'] = dict(d.get('out', {}))
            st[x]['L0'] = d.get('L0', 1.0)
            continue
        live = {y: seen[y] for y in seen if t0 - seen[y]['t'] < T}   # one cycle (was 10 s)
        for y in MINE:                       # this host's own nodes are always current
            live[y] = dict(live.get(y, {}), name=y, s=[st[y]['s'].real, st[y]['s'].imag], out=st[y]['out'],
                           L0=st[y]['L0'], t=t0)
        nb = [y for y in nbrs(x) if y in live]
        m = mem(x)
        s = st[x]['s']
        nbL = {y: LD.load(y, live[y].get('out', {}), live[y].get('L0', 1.0), live)
               for y in LD.ledgered(nb, live)}   # load moves only between ledgers: nothing wasted
        if m != st[x]['mem']:                # an action: memory grew -- kick s, take a quantum of load
            step = (1 + (m - st[x]['mem'])) and cmath.log(1 + (m - st[x]['mem']))   # no |Δ|: a minus is a half turn
            s += step or 0                   # 1+Δ = 0 has no log: no kick, held
            LD.act(st[x]['out'], nbL)
            st[x]['mem'] = m
        wq, st[x]['wlast'] = LD.work_quantum(x, st[x].get('wlast'))
        if wq:                               # real work (its transcript grew): the neighbours complete it
            LD.act(st[x]['out'], nbL, wq)
        Lx = LD.load(x, st[x]['out'], st[x]['L0'], live)
        LD.diffuse(st[x]['out'], Lx, nbL, DT, LD.weight(x), {y: LD.weight(y) for y in nb})
        Lx = LD.load(x, st[x]['out'], st[x]['L0'], live)
        sn = [complex(*live[y]['s']) for y in nb if live[y].get('smooth', True)]   # out of its band: no pull
        sn = [v for v in sn if LD.sane(v)]   # a blown-up neighbour does not pull: the blow-up stays where it is
        pull = (sum(sn) / len(sn) - s) if sn else 0
        H = LC(s)
        s = s + DT * ((H - s) + K * pull)
        s, Ax, wx = LD.osc(s, LD.order(x), Lx, DT)  # the load drives what the flow damps: z turns at A
        s, bx = LD.own_bound(st[x]['s'], s) if LD.sane(st[x]['s']) else (s, float('inf'))  # its own e^s|log(s) bound
        part = (s - st[x]['s']) / DT if LD.sane(st[x]['s']) else 0j     # its partial derivative at its order
        jx = (s - st[x]['s']) if LD.sane(st[x]['s']) else complex(float('inf'), 0)   # the jump itself
        js = st[x].setdefault('jumps', [])
        band, inside = LD.smooth(js, jx)     # renormalized by its own recent min-max
        js.append(jx if LD.sane(jx) else (js[-1] if js else 1 + 0j))
        del js[:-60]
        was_in, st[x]['was_in'] = st[x].get('was_in', True), inside
        if was_in and not inside:            # held once, when it leaves its band, not on every tick outside
            try:
                with open(os.path.join(ROOT, 'ring', 'watch.cells'), 'a', encoding='utf-8') as h:
                    h.write('bug jump %s=%s|band %s..%s\n' % (x, jx, band[0], band[1]))
            except OSError:
                pass
        st[x]['s'] = s
        try:
            P = LD.EC(s)                    # e^s in the period of pi, as log is (was cmath.exp(s), 2pi: held)
        except OverflowError:
            P = complex(float('inf'), 0)
        D = P - H
        row = {'name': x, 'host': HOST, 'dur': round(globals().get('dur_prev', 0.0), 4), 'T': round(T, 4), 'parent': TREE.get(x), 't': round(t0, 3),
               'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t0)), 'mem': st[x]['mem'], 'peers': len(nb),
               's': [s.real, s.imag], 'gap': LD.cx(s - FP), 'H': [H.real, H.imag], 'P': [P.real, P.imag],
               'D': [D.real, D.imag], 'S': [(P + H).real, (P + H).imag],
               'amp': LD.cx(LD.camp(D)),
               'L': Lx, 'L0': st[x]['L0'], 'out': dict(st[x]['out'])}
        row['argv'] = LD.argv(x, ['ring/nest.py', HOST, x] + GLOBS.get(x, []))   # its live command line = its slot
        st[x]['logn'] = st[x].get('logn') or LD.lines(x) # its own log, counted once then one per tick
        st[x]['logn'] += 1
        row['jump'], row['band'], row['smooth'] = LD.cx(jx), [LD.cx(b) for b in band], inside   # its own band, no |Δs|
        row['partial'], row['bound'] = [part.real, part.imag], LD.cx(bx)   # ∂_x, and its own e^s - log s
        row['A'], row['omega'] = Ax, wx      # the oscillator: target amplitude and its order's turn rate
        row['torus'] = LD.torus(s, LD.order(x))
        row['order'] = LD.order(x)           # what it is: its order in the series, its register and remainder
        row.update(LD.terms(LD.order(x)))   # its term as formulas, derived from its parent's
        row['w'] = LD.weight(x)
        row['reg'] = Lx
        row['rem'] = st[x]['L0'] - Lx
        row['head'] = LD.head(x)             # its HEAD: the one part that moves; the tail is behind it
        row.update(LD.impedance(x))          # its impedance: the phase lives here, not in L
        rs = st[x].setdefault('rems', [])
        row['chain'] = LD.chaining(rs, row['rem'])   # a frozen remainder stops chaining: flagged once, never fixed
        rs.append(row['rem']); del rs[:-60]
        if st[x].get('chain', True) and not row['chain']:
            try:
                with open(os.path.join(ROOT, 'ring', 'watch.cells'), 'a', encoding='utf-8') as h:
                    h.write('bug chain %s=rem frozen|stops chaining\n' % x)
            except OSError:
                pass
        st[x]['chain'] = row['chain']
        row['E'] = LD.cx(P - s)              # the error e^s - s itself, not its length
        row['times'] = LD.times3(GLOBS.get(x) or ['abc/%s/*.cells' % x])   # its three clocks at once
        row['enc'] = LD.encs(gap=s - FP, jump=jx, D=D, E=P - s, bound=bx)   # each as utf-8, utf-16 and zig u8[]
        row['B'] = math.log(math.log(1 + st[x]['logn']))  # what balances it: log of the log of its own memory
        row.update(LD.own(row))              # md5 sha1 sha3: its own, whole
        mypub = st[x].get('pub') or row      # the edge is over what both ends PUBLISHED
        row['sha2'] = {y: LD.edge(x, y, mypub, seen[y]) for y in nb if y in seen}
        write(x, row)
        st[x]['pub'] = row
    dur_prev = time.time() - t0              # this nest's whole step, one writer for all the rows it hosts
    time.sleep(LD.slot_wait(HOST, dict(seen, **{HOST: {'dur': dur_prev}}))[0])   # its own turn inside the ring's cycle
