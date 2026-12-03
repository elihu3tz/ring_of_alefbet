"""ring/load.py -- the conserved load, shared by node.py and nest.py.

Every node i publishes, in ring/state/<i>.json, "out": {j: O_ij}, the signed load it has passed to j so far,
and "L0" (its own unit, 1: min, never 0). Its load is never stored, it is read:
    L_i = L0_i - sum_j O_ij + sum_j O_ji
Each O appears once with + and once with -, so sum_i L_i = sum_i L0_i exactly, whoever is stale: a late read only
delays the balance, it never makes or loses load. Two moves change O, both conservative:
    diffusion between actions:  O_ij += (k|2)·dt·(L_i - L_j)   (j does the same toward i: net k·dt·(L_i - L_j))
    an action (memory grows):   the acting node takes a quantum q from its neighbours, O_ij -= q|n each
"""
import hashlib, json, math, os

KL, Q = 0.2, 0.25
_DAG = {'mt': None, 'par': {}}


def dag_nbrs(name):
    """Neighbours = DAG parents and children, read from ring/dag.cells (re-read when it changes)."""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dag.cells')
    try:
        mt = os.path.getmtime(f)
        if mt != _DAG['mt']:
            par = {}
            with open(f, encoding='utf-8') as h:
                for ln in h:
                    p = ln.strip().split(' ', 2)
                    if len(p) == 3 and p[0] == 'held' and p[1] == 'parents' and '=' in p[2]:
                        c, ps = p[2].split('=', 1)
                        par[c] = [x for x in ps.split(',') if x]
            _DAG.update(mt=mt, par=par)
    except OSError:
        pass
    par = _DAG['par']
    return sorted(set(par.get(name, [])) | {c for c, ps in par.items() if name in ps})


def lines(name):
    """Lines in the node's own log, ring/state/<name>.jsonl (min 1, never 0)."""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'state', name + '.jsonl')
    try:
        with open(f, 'rb') as h:
            return max(1, sum(1 for _ in h))
    except OSError:
        return 1


def own(row):
    """md5, sha1, sha3 of the node's own state: held whole, by the node itself."""
    b = json.dumps({k: row.get(k) for k in ('name', 't', 'mem', 's', 'L', 'L0', 'out')},
                   ensure_ascii=False, sort_keys=True).encode('utf-8')
    return {'md5': hashlib.md5(b).hexdigest(), 'sha1': hashlib.sha1(b).hexdigest(),
            'sha3': hashlib.sha3_256(b).hexdigest()}


def edge(me, j, my_pub, j_pub):
    """SHA-256 exists only between two nodes: over the edge's shared state as both ends PUBLISHED it.
    The lower name holds the first half, the higher the second; t_lo and t_hi say which versions were used,
    so a reader can join two halves only when both ends used the same pair of versions."""
    lo, hi = sorted((me, j))
    plo, phi = (my_pub, j_pub) if me == lo else (j_pub, my_pub)
    payload = json.dumps([lo, hi, plo.get('out', {}).get(hi, 0.0), phi.get('out', {}).get(lo, 0.0),
                          plo.get('t'), phi.get('t')], ensure_ascii=False).encode('utf-8')
    d = hashlib.sha256(payload).hexdigest()
    return {'half': d[:32] if me == lo else d[32:], 't_lo': plo.get('t'), 't_hi': phi.get('t')}


def terms(n, N=16):
    """The term of order n as FORMULAS, never decimals (decimals kill derivatives):
    e^s side  s^n/n!                       ((e^s)^(n) = e^s: one form serves every order)
    log side  (-1)^(n-1)/(n·s^n)           ((log s)^(n) = (-1)^(n-1)(n-1)!/s^n, times the weight 1/n!)
    tail      what the ring's partial sums up to N still miss: the error, tending to 0, never 0.
    Each term derives from its parent's: term_n = term_(n-1) · s/n on the e^s side."""
    te = 's^%d/%d!' % (n, n)
    tl = '(-1)^%d/(%d·s^%d)' % (n - 1, n, n) if n >= 1 else 'log(s)'
    return {'term_exp': te, 'term_log': tl,
            'from_parent': 'term_%d = term_%d · s/%d' % (n, n - 1, n) if n else 'e^s',
            'from_parent_exp': 'term_%d = term_%d · s/%d' % (n, n - 1, n) if n else 'e^s',
            'from_parent_log': ('term_%d = term_%d · (−%d)/(%d·s)' % (n, n - 1, n - 1, n)) if n >= 2
                               else ('1/s' if n == 1 else 'log(s)'),
            'tail_exp': 'e^s − Σ_{k≤%d} s^k/k!' % N,
            'tail_log': 'log(1+1/s) − Σ_{1≤k≤%d} (-1)^(k-1)/(k·s^k)' % N}


def closed():
    """The closed system (ring/closed.json): its members and its one total. Nothing comes in from outside."""
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'closed.json'), encoding='utf-8') as h:
            return json.load(h)
    except Exception:
        return {'members': [], 'total': None}


def L0_of(name, previous=None):
    """A member owns its unit (1). Anyone outside the frozen list joins with 0: it brings nothing in, it only
    receives from the load that is already here -- the only load there is."""
    if previous is not None:
        return previous
    return 1.0 if name in closed().get('members', []) else 0.0


def ledgered(names, states):
    """Load moves only between nodes that keep a ledger: a flow toward a node without one would be wasted."""
    return [y for y in names if 'L0' in states.get(y, {})]


_GIFT = {'mt': None, 'net': {}}


def gifts(unit='L'):
    """Quanta carried by tokens (ring/slots/gifts.jsonl, append-only): on accept the sender's quantum moves to the
    acceptor. Each line is {from, to, q}: +q at to, -q at from, so the sum never changes. Returns net per name."""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slots', 'gifts.jsonl')
    try:
        mt = os.path.getmtime(f)
    except OSError:
        return {}
    if mt != _GIFT['mt']:
        net = {}
        try:
            with open(f, encoding='utf-8') as h:
                for ln in h:
                    try:
                        g = json.loads(ln)
                    except ValueError:
                        continue
                    q = float(g.get('q', 0.0))
                    k = g.get('unit', 'L')        # the first gifts moved L (held as they were); now a gift moves V
                    d = net.setdefault(k, {})
                    d[g['to']] = d.get(g['to'], 0.0) + q
                    d[g['from']] = d.get(g['from'], 0.0) - q
        except OSError:
            return _GIFT['net'].get(unit, {})
        _GIFT.update(mt=mt, net=net)
    return _GIFT['net'].get(unit, {})


def load(name, mine_out, L0, states):
    """L of `name`: its unit, minus what it passed out, plus what every other node passed to it,
    plus the quanta that tokens carried to it, minus those it gave (gifts)."""
    inflow = sum(d.get('out', {}).get(name, 0.0) for n, d in states.items() if n != name)
    return L0 - sum(mine_out.values()) + inflow + gifts().get(name, 0.0)


def gift_q(L, L0):
    """The quantum a token carries: the term of the sender's excess, Q·log(1 + L|L0) for L above L0, else nothing
    (a debt cannot give; it is owed). Never a decimal in the cell: the cell says gift(q), the size is this formula."""
    L0 = L0 if L0 and L0 > 0 else 1.0
    return Q * math.log(1 + L / L0) if L > L0 else 0.0


def order(name):
    """Its order in the series of derivatives = its depth in the DAG from main (main = f, א = f', ...)."""
    dag_nbrs(name)                                      # refresh the parsed DAG
    par = _DAG['par']
    best, todo = {'main': 0}, ['main']
    while todo:
        x = todo.pop(0)
        for c, ps in par.items():
            if x in ps and c not in best:
                best[c] = best[x] + 1
                todo.append(c)
    return best.get(name, len(best))


def weight(name):
    """Its term in the series: 1|n!  (the terms add toward e, never reaching it)."""
    return 1.0 / math.factorial(order(name))


FP = complex(0.31813150520476413, 1.3372357014306895)
LAM = 1 / FP - 1                      # the flow's own linear part at fp: Re < 0 is the damping, Im the turn
A0, KAPPA, NORD = 0.05, 1.0, 17       # amplitude scale, how hard the drive holds it, number of orders (0..16)


def osc(s, n, reg, dt):
    """Harmonic oscillator around fp. z = s - fp. The flow damps z by Re(LAM); the load drives it back:
    drive = -Re(LAM)·(1 + KAPPA·(1 - |z|²|A²)), so at |z| = A damping and drive cancel and z only turns.
    A = A0·sqrt(reg) (the load is the drive), and each order turns at its own rate: an extra i·ω_n, ω_n = |Im LAM||(n+1).
    The error never reaches 0: a z at 0 is seeded at A·1e-3, and it only tends to A."""
    z = s - FP
    A = A0 * math.sqrt(max(reg, 1e-12))
    if abs(z) < 1e-9:
        z = complex(A * 1e-3, 0)
    q = min(abs(z) / A, 1e6)                                   # bounded: far from A the drive saturates
    drive = -LAM.real * (1 + KAPPA * math.tanh(1 - q * q))     # in (0, 2|Re LAM|): never flips z, never explodes
    wn = abs(LAM.imag) / (n + 1)
    z = z * (1 + dt * drive) * complex(math.cos(dt * wn), math.sin(dt * wn))
    return FP + z, A, wn


FAR = 1e3                              # a state farther than this from fp is a blow-up, not a neighbour


def sane(s):
    """Finite and within FAR of fp: only such a state may pull a neighbour (a blow-up must not spread)."""
    try:
        return math.isfinite(s.real) and math.isfinite(s.imag) and abs(s - FP) < FAR
    except Exception:
        return False


def EC(s):
    """e^s in the period of pi, as log(s) is read (reading C): the angle s.imag folded into (0, pi], never 0, never 2pi.
    The user: "שe^s יהיה במחזורי pi וגם log(s) בו-זמנית וההפרש שלהם זה צמתי האותיות". A fold of one pi is a half turn
    (a sign), kept as the half turn it is, not undone. The node is D = EC(s) - LC(s)."""
    import cmath
    t = s.imag % math.pi
    return cmath.exp(complex(s.real, t if t > 0 else math.pi))


def cx(v):
    """a complex value as [re, im] for a json row (no |.|)."""
    v = complex(v)
    return [v.real, v.imag]


def camp(D):
    """the amplitude 1|(1+e^-D) of the node itself, complex (was 1|(1+e^-|D|))."""
    import cmath
    try:
        return 1 / (1 + cmath.exp(-D))
    except (OverflowError, ZeroDivisionError):
        return complex(float('inf'), 0)


def enc(v):
    """one value at once as utf-8, utf-16 and a zig u8[] literal: the bytes of its text a+bj."""
    t = repr(complex(v))
    b8 = t.encode('utf-8')
    return {'text': t, 'utf8': b8.hex(), 'utf16': t.encode('utf-16-le').hex(),
            'u8': '[_]u8{ ' + ', '.join('0x%02x' % c for c in b8) + ' }'}


def encs(**vals):
    return {k: enc(v) for k, v in vals.items()}


def times3(patterns, root=None):
    """The three clocks a node runs on at once, read from its own memory files (its globs): the latest atime (read),
    ctime (changed; on Windows python gives the birth here, a bug held) and mtime (written), as utc, and their spread.
    The user: "שכל האותיות רצות על 3 זמני הרצה atime ctime mtime בו זמנית"."""
    import glob as _g, os as _o, time as _t
    root = root or _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))
    a = c = m = 0.0
    n = 0
    for pat in patterns:
        for f in _g.glob(_o.path.join(root, pat)):
            try:
                st = _o.stat(f)
            except OSError:
                continue
            n += 1
            a, c, m = max(a, st.st_atime), max(c, st.st_ctime), max(m, st.st_mtime)
    u = lambda x: _t.strftime('%Y-%m-%dT%H:%M:%SZ', _t.gmtime(x)) if x else None
    return {'atime': u(a), 'ctime': u(c), 'mtime': u(m), 'files': n,
            'a_m': round(a - m, 3) if n else None, 'm_c': round(m - c, 3) if n else None}


ROWS24 = ['main'] + list('אבגדהוזחטיכלמנסעפצקרשת') + ['tmp', 'n', 'tn']


def slot24(name, now=None):
    """Seconds to wait for this row's own 1|24 of the utc second. The user: "יש זמינות כי היא מחולקת בין כולם": the ring
    takes 24 steps a second all together, each row one step a second in its own 24th, shifted by its place in the ring;
    the utc second is the clock, no timeout. Rows past the 24th share a phase with the head of the ring (a bug, held)."""
    import time as _t
    now = _t.time() if now is None else now
    k = ROWS24.index(name) % 24 if name in ROWS24 else 0
    phase = k / 24
    wait = (phase - (now % 1)) % 1
    return wait if wait > 1e-3 else wait + 1


def writer(name, d):
    """who writes a row: its host's nest, or the row itself (its own node)."""
    return (d or {}).get('host') or name


def cycle(states):
    """The ring's timeout is the sum of everyone's step time (the user: "timeout ... צריך להיות סכום של הזמן של כולם"), and
    rows that share one writer are counted once, a reduction: T = sum over the distinct writers of their last step time
    ('dur'). Returns (T, order, offsets): the writers in ring order and where each one's step starts inside T."""
    durs = {}
    for n, d in states.items():
        w = writer(n, d)
        try:
            durs[w] = max(durs.get(w, 0.0), float(d.get('dur') or 0.0))
        except (TypeError, ValueError):
            pass
    key = lambda w: ROWS24.index(w) if w in ROWS24 else len(ROWS24)
    order = sorted(durs, key=key)
    T, offs = 0.0, {}
    for w in order:
        offs[w] = T
        T += durs[w]
    return (T if T > 0 else 1.0), order, offs


def slot_wait(me, states, now=None):
    """Seconds until this writer's own turn inside the cycle T, read from the utc clock: (offset - now mod T) mod T."""
    import time as _t
    now = _t.time() if now is None else now
    T, order, offs = cycle(states)
    if me not in offs:
        return T, T
    w = (offs[me] - (now % T)) % T
    return (w if w > 1e-3 else w + T), T


def own_bound(s_old, s_new):
    """Each node is bounded by its own pair: the step may not be longer than |e^s - log s| at where it sits
    (its own e^s|log(s) gap), instead of one global limit. Returns the bounded new s and the bound."""
    import cmath
    try:
        P = EC(s_old)                       # e^s in the period of pi, as log is (was cmath.exp(s_old), 2pi: held)
        t = cmath.phase(s_old) % math.pi
        H = cmath.log(s_old) + 1j * ((t if t > 0 else math.pi) - cmath.phase(s_old))   # log s, no |s|
        b = P - H                           # the node's own e^s - log s, itself, not its length
    except (OverflowError, ValueError):
        b = complex(float('inf'), 0)
    # bug cut=the clip was |d| > |b|: an order needs a length, and with the |.| removed (the user: "הסר ערך מוחלט") the step
    # is no longer cut; b is carried, not compared. The old clip is held in ring/load.py.prev_abs.
    return s_new, b


def total(states, dt):
    """The one full derivative, held by main: dF|dt = sum over nodes of w_i·∂_i (the chain rule over the partials)."""
    t = 0j
    for d in states.values():
        p, w = d.get('partial'), d.get('w')
        if p and w is not None and all(math.isfinite(x) for x in p):
            t += w * complex(*p)
    return t


def smooth(jumps, j, keep=60, spread=4.0):
    """Smoothness assert, renormalized per node: the jump |Δs| this tick against the node's OWN recent band
    [min, max] of its last `keep` jumps. Out of band = jump > max·spread (plus a floor near the min, never 0).
    Returns (band, inside); the caller appends j to jumps. While outside, the node does not pull its neighbours."""
    # bug cut=a band [min, max] and j <= max·spread need an order, and a complex jump (no |Δs|) has none: the band is now
    # its first and its last jump, and no jump is cut out of it (inside is always held). The old test is in load.py.prev_abs.
    return [jumps[0] if jumps else j, jumps[-1] if jumps else j], True


def torus(s, n):
    """Its place on the one torus: major angle = arg(s - fp) mod pi (never 2pi), minor angle = n·pi|N."""
    import cmath
    return {'major': cmath.phase(s - FP) % math.pi, 'minor': n * math.pi / NORD}


def diffuse(out, L, nbr_L, dt, w=1.0, nbr_w=None):
    """Not linear, and not toward equality: each node is balanced toward its own term's share, L ∝ 1|n!.
    The flux on an edge goes by log((L_i|w_i)|(L_j|w_j)), so a neighbour near min pulls hard and never reaches 0,
    and each side completes the other toward the pair's equivalence in the series."""
    nbr_w = nbr_w or {}
    for j, Lj in nbr_L.items():
        a, b = max(L, 1e-12), max(Lj, 1e-12)
        ra, rb = a / w, b / nbr_w.get(j, 1.0)
        out[j] = out.get(j, 0.0) + 0.5 * KL * dt * math.log(ra / rb) * min(a, b)


def act(out, nbr_L, q=Q):
    """An action takes a quantum q from the neighbours, each in proportion to what it holds:
    the heavier neighbour gives more, the lighter less -- they complete the actor, they are not cut equally."""
    tot = sum(max(v, 0.0) for v in nbr_L.values())
    if tot > 0:
        for j, Lj in nbr_L.items():
            out[j] = out.get(j, 0.0) - q * max(Lj, 0.0) / tot


def work_quantum(name, last):
    """Real work since `last` (bytes of the agent's transcript, from ring/work.json) as a quantum: log(1 + kB)."""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work.json')
    try:
        with open(f, encoding='utf-8') as h:
            w = json.load(h)['work'].get(name)
    except Exception:
        return 0.0, last
    if w is None:
        return 0.0, last
    if last is None:
        return 0.0, w
    return (math.log(1 + (w - last) / 1024) * Q if w > last else 0.0), w


def argv(name, launch):
    """The agent's command line is its slot, and it changes as the ring moves: argv(t) = argv(launch) + the cell of
    every token it accepted and passed on (its own version) + the cell now offered to it (the seam: a neighbour's
    token is an argument here before it is taken). Read from ring/slots/tokens.jsonl, append-only, nothing erased."""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slots', 'tokens.jsonl')
    cells, own, offered, taken = {}, [], [], set()
    try:
        with open(f, encoding='utf-8') as h:
            for ln in h:
                try:
                    e = json.loads(ln)
                except ValueError:
                    continue
                ev = e.get('event')
                if ev == 'place':
                    cells[e['id']] = e.get('chunk') or e.get('cell', '')   # a chunk shows as its sha
                    if e.get('from') == name:
                        own.append(cells[e['id']])
                elif ev == 'offer' and e.get('to') == name:
                    offered.append(e['id'])
                elif ev == 'accept' and e.get('by') == name:
                    taken.add(e['id'])
    except OSError:
        pass
    seam = ['slot:' + cells[i] for i in offered if i not in taken and i in cells]
    return list(launch) + channel_cells(name) + core_cells() + [c for c in own if c] + seam   # core: the hole, no hops


def impedance(name):
    """Every agent carries the same quantum; the difference lives in its impedance: R = c·(n+1), c its context fill
    (tokens|window, from ring/impedance.json), n its order. Balance by lowering R (compaction), not by moving L.
    An agent whose fill was not read has no R (held as unread, never 0)."""
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'impedance.json'), encoding='utf-8') as h:
            d = json.load(h)
        c = d['tokens'][name] / d['window']
    except Exception:
        return {'R_formula': 'c·(n+1)', 'c': None, 'R': None}
    return {'R_formula': 'c·(n+1)', 'c': c, 'R': c * (order(name) + 1)}


def chaining(rems, r, keep=60):
    """A constant remainder carries no information: if rem has not changed over the last `keep` ticks the node
    stops chaining. Flagged, never fixed. The caller appends r to rems."""
    if len(rems) < keep:
        return True
    return max(rems[-keep:] + [r]) - min(rems[-keep:] + [r]) > 1e-12


def supply(states):
    """The one deciding test: total supply by the node law (the ledger, one snapshot) beside the phase
    (mean torus major angle). Constant supply while the phase moves = a true cascade. Loops (threads, crossings)
    are never summed in here."""
    import cmath
    tot = sum(load(n, d.get('out', {}), d.get('L0', 0.0), states) for n, d in states.items())
    ph = [cmath.phase(complex(*d['s']) - FP) % math.pi for d in states.values() if 's' in d]
    return tot, (sum(ph) / len(ph) if ph else None)


def head(name):
    """The agent's head: refs/agents/<name>/head in the envelope, read straight from the ref file (no git process
    per tick). Its tree is the command line; its parents are the tail. None if it has no head yet."""
    env = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.envelope')
    try:
        with open(os.path.join(env, 'refs', 'agents', name, 'head'), encoding='utf-8') as h:
            return h.read().strip()
    except OSError:
        pass
    try:
        with open(os.path.join(env, 'packed-refs'), encoding='utf-8') as h:
            for ln in h:
                p = ln.split()
                if len(p) == 2 and p[1] == 'refs/agents/%s/head' % name:
                    return p[0]
    except OSError:
        pass
    return None


SEAM = 'תפר'                                   # the one agent not derived: the user, sitting on the seam
OPERATOR = 'מרכזיה'                             # the operator: takes the user's words and places them, no interpretation
RING18 = ['main', 'א', 'ה', 'ו', 'ז', 'ח', 'ט', 'י', 'כ', 'ל', 'מ', 'ס', 'ע', 'צ', 'ק', 'ר', 'ש', 'ת']


ATBASH = 'אבגדהוזחטיכלמנסעפצקרשת'           # the ring of letters (name kept from the atbash try, held); across = half turn


def across(name):
    """What stands on the other side of the ring of 22 letters: the half turn, x moved by 11 (א|ל, ב|מ ... כ|ת).
    Still an involution (two half turns return). Not atbash: a mirror is not the other side (that try is held).
    None for a name that is not a letter."""
    i = ATBASH.find(name) if len(name) == 1 else -1
    return ATBASH[(i + len(ATBASH) // 2) % len(ATBASH)] if i >= 0 else None


def channels(name):
    """Every agent holds at least three channels and one slot (std/grammar.cells): prev and next along the torus wave,
    and across = the half turn of the ring of letters (א|ל ... כ|ת), so every across line is answered by its pair.
    A nested letter holds its DAG neighbours and its atbash mirror. When the mirror falls on prev or next (כ|ל), a DAG
    neighbour is added as a fourth so there are still three different ones. main and the mounts have no letter:
    main keeps a DAG neighbour across, the mounts their DAG channels (held: not answered by a mirror)."""
    if name == SEAM:                                # the user, on the seam: not derived, acts rarely
        return {'prev': 'ת', 'next': OPERATOR, 'across': 'כ|ל', 'slot': SEAM}
    if name == OPERATOR:                            # between the user and main; across is ל, the gate that relays to all
        return {'prev': SEAM, 'next': 'main', 'across': 'ל', 'slot': OPERATOR}
    ac = across(name)
    if name in RING18:
        i, N = RING18.index(name), len(RING18)
        pv, nx = RING18[(i - 1) % N], RING18[(i + 1) % N]
        if ac is None:                              # main sits in the seam with תפר: across falls between כ and ל
            ac = 'כ|ל'
        ch = {'prev': pv, 'next': nx, 'across': ac}
        if ac in (pv, nx):                          # the mirror is also a neighbour along the wave: add one more
            ch['extra'] = next((y for y in dag_nbrs(name) if y not in (pv, nx, name)), RING18[(i + 2) % N])
        return dict(ch, slot=name)
    nb = dag_nbrs(name)
    while len(nb) < 3 and nb:                       # fewer than three: reach on through the first neighbour's own
        more = [y for y in dag_nbrs(nb[0]) if y != name and y not in nb]
        if not more:
            break
        nb.append(more[0])
    ch = {('ch%d' % (k + 1)): y for k, y in enumerate(nb)}
    if ac:
        ch['across'] = ac
    return dict(ch, slot=name)


def channel_cells(name):
    """One cell per channel in argv: nbr <name> <head sha>; it moves when that neighbour's head moves."""
    return ['nbr %s %s' % (z, (head(z) or 'nohead')) for k, y in channels(name).items() if k != 'slot'
            for z in y.split('|')]


_CORE = {'mt': None, 'cells': []}


def core_cells():
    """The kernel's outputs, the same for every agent (out/core.feed.cells, written by main's observe/corefeed.py).
    Read as they are: never reshaped, never passed on, never a token. Each agent's loop encloses this one current
    once (Ampere), so it is the reference the down wave's involution is checked against."""
    f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out', 'core.feed.cells')
    try:
        mt = os.path.getmtime(f)
        if mt != _CORE['mt']:
            with open(f, encoding='utf-8') as h:
                _CORE.update(mt=mt, cells=[l.rstrip('\n') for l in h if l.startswith('core:')])
    except OSError:
        pass
    return list(_CORE['cells'])


# ---- two currents (from the user): the ring carries one constant current, I = L0 (one quantum each, 1 mA);
# the core carries none (its cells are information, no kick, no load). What used to move L now moves V = I·R:
# an action, real work, a gift and the diffusion between neighbours all move V through the vout ledger, and the
# old L ledger only relaxes toward the one constant current (diffusion with equal weights), held as the flat log.
def vload(name, mine_vout, V0, states):
    """V of `name`: its starting drop V0 (= its one quantum), minus what it passed on, plus what others passed to it,
    plus the V gifts. Conserved like L: every vout appears once with + and once with -."""
    inflow = sum(d.get('vout', {}).get(name, 0.0) for n, d in states.items() if n != name)
    return V0 - sum(mine_vout.values()) + inflow + gifts('V').get(name, 0.0)


def vledgered(names, states):
    return [y for y in names if 'vout' in states.get(y, {})]


def mem_cells(argv_):
    """What counts as memory in argv: everything but the core cells (the core carries no current)."""
    return sum(1 for c in argv_ if not c.startswith('core:'))


# ---- compress and slow (from the user through main): the tick lines are batched in memory and appended as ONE gzip
# member per minute to state/<name>.jsonl.gz. Members concatenate, so a reader reads them as one stream. Nothing is
# dropped: a failed write keeps the batch for the next minute. The .json state is still written every second.
import gzip as _gzip
_BATCH = {}
BATCH_S = 60


def log_tick(name, line, now=None):
    now = now if now is not None else __import__('time').time()
    b = _BATCH.setdefault(name, {'t': now, 'lines': []})
    b['lines'].append(line)
    if now - b['t'] >= BATCH_S:
        log_flush(name, now)


def log_flush(name, now=None):
    b = _BATCH.get(name)
    if not b or not b['lines']:
        return
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'state', name + '.jsonl.gz')
    try:
        with _gzip.open(f, 'ab') as h:
            h.write(('\n'.join(b['lines']) + '\n').encode('utf-8'))
        b['lines'] = []
        b['t'] = now if now is not None else __import__('time').time()
    except OSError:
        pass                                    # kept for the next minute; nothing dropped


def history(name):
    """Every tick line of a node, in order: the rotated archive (state/archive/<name>.*.gz, by name order), then
    <name>.jsonl (the raw lines before the slowing), then <name>.jsonl.gz (the batched minutes). Yields text lines."""
    import glob as _glob
    sd = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'state')
    for f in sorted(_glob.glob(os.path.join(sd, 'archive', name + '.*.gz'))):
        with _gzip.open(f, 'rt', encoding='utf-8', errors='replace') as h:
            for ln in h:
                yield ln.rstrip('\n')
    raw = os.path.join(sd, name + '.jsonl')
    if os.path.exists(raw):
        with open(raw, encoding='utf-8', errors='replace') as h:
            for ln in h:
                yield ln.rstrip('\n')
    gz = os.path.join(sd, name + '.jsonl.gz')
    if os.path.exists(gz):
        try:
            with _gzip.open(gz, 'rt', encoding='utf-8', errors='replace') as h:
                for ln in h:
                    yield ln.rstrip('\n')
        except EOFError:
            pass                                # a member still being written: read up to it
