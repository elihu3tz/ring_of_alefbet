"""nat_switch.py <nat-switch.readout> <pair-switch.mos.fet> <mount-clock dir>
The open/closed switch of gate/pair_switch.py, read from the owner's own output, in base e instead of 2 and in nat instead of byte.
Owner, 2026-12-30T14:13:49Z: "מתג לפי זה רק בבסיס e במקום 2 וnat במקום byte". The output he sent with it is nat-switch.readout, line for line.
His definition, launcher/FRAME.jl: "EXP(byte::Integer) = big(0b10)^byte", BYTE = (BIT = EXP(0), RADIX = EXP(1), WIDTH = EXP(3),
STATES = EXP(EXP(3)), MASK = EXP(EXP(3)) - 1, WORD = EXP(5)), and PACK: "(r, s) -> r * EXP(1) + Int(predicate(s))".
Here EXP(nat) = e^nat; BIT is NAT, and the other names and the PACK are his, unchanged.
"חשוב שתחבר כmos ותפעיל כcmos בכל מקרה" (2026-12-28T23:37Z): every pair is connected FINAL mos fet mos LETTER, and its fet runs as cmos.
Our reading: g = the pair holds ln 2 nat, by its purity and by its coherence; r = the inverse returns, 0 nat lost.
In the cmos 1 nat is 1 V, so T is ln 2 = 0.693147 V in place of 1.8 V, and F is 0. closed = that side works. Equal = within 1e-12 nat."""
import contextlib, hashlib, io, math, os, re, subprocess, sys, tempfile
readout, fet, clock = sys.argv[1:4]
sys.path.insert(0, clock); import mos
mos.PFX = '.els/ymlc.pack@github.com/elihu3tz.ymlc/'
EXP = lambda nat: math.e ** nat
NAT = {'NAT': EXP(0), 'RADIX': EXP(1), 'WIDTH': EXP(3), 'STATES': EXP(EXP(3)), 'MASK': EXP(EXP(3)) - 1, 'WORD': EXP(5)}
LN2 = math.log(2); same = lambda a, b: abs(a - b) < 1e-12; eq = lambda a, b: '==' if a == b else '!='
text = open(readout, encoding='utf-8').read(); env = os.environ.get('ACTIVE_ENV') or 'none'
num = r'([0-9.eE+-]+)'
pairs = [(p, float(a), float(b)) for p, a, b in re.findall(r'^(\S\S) purity=%s coherence=%s$' % (num, num), text, re.M)]
total = re.search(r'routes=(\d+) plus (\d+), (\d+) qubits, support (\d+), inverse amplitude=%s$' % num, text, re.M)
if not pairs or not total or any(not 0 < x <= 1 + 1e-9 for _, a, b in pairs for x in (a, b)): print('CHNK|nat-switch|readout|U|exit=2'); sys.exit(2)
routes, finals, qubits, support = map(int, total.groups()[:4]); back = float(total[5])
print('CHNK|nat|EXP|e^nat|' + '|'.join('%s=%.6f' % kv for kv in NAT.items()))

def connect(name, left, right):
    """left mos fet mos right; returns the fet as it comes back out, and whether every byte did."""
    m = {'left': left, 'fet': open(fet, 'rb').read(), 'right': right}
    with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()):
        p = lambda *x: os.path.join(t, *x)
        for n, c in m.items(): open(p(n), 'wb').write(c)
        mos.pack(p('joined'), [p(n) for n in m]); mos.unpack(p('joined'), p('out'))
        out = {n: open(p('out', n), 'rb').read() for n in m}
    f, b = (all(hashlib.new(h, b''.join(m[n] for n in o)).digest() == hashlib.new(h, b''.join(out[n] for n in o)).digest()
                for h in ('md5', 'sha256')) for o in (list(m), list(m)[::-1]))
    print('CHNK|nat|mos|%s mos fet mos %s|forward%s|reverse%s' % (name[0], name[1], eq(f, True), eq(b, True)))
    return out['fet'], f and b

def circuit(raw, level):
    """{state: (closed sides, conflict)}: the fet as cmos, with `level` nat as its supply and its T."""
    s, n = re.subn(rb'(?m)^(VDD a 0 | *foreach v[gr] 0 )1\.8$', lambda x: x[1] + b'%.15f' % level, raw)
    if n != 3: return {}
    try:
        with tempfile.TemporaryDirectory() as t:
            f = os.path.join(t, 'fet'); open(f, 'wb').write(s)
            out = subprocess.run(['ngspice', '-b', f], capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError) as e: print('CHNK|nat|cmos|%s' % type(e).__name__); return {}
    res = {}
    for row in re.findall(r'^STATE (\S+) (\S+) (\S+) (\S+) (\S+)$', out, re.M):
        g, r, ign, his, amps = map(float, row); half = level / 2
        res['%d%d' % (g > half, r > half)] = ([n for n, v in (('gitignore', ign), ('githistory', his)) if v > half],
                                              abs(amps) > 1e-6 or any(.1 * level < v < .9 * level for v in (ign, his)))
    return res

nats, states, sides, differ, undecided = 0.0, [], set(), False, False
r = int(same(-math.log(back), 0)) if 0 < back <= 1 + 1e-9 else 0
for p, purity, coherence in pairs:
    a, b = -math.log(purity), -math.log(coherence); g = int(same(a, LN2) and same(b, LN2)); nats += a; states.append(g & r)
    raw, whole = connect(p, p[0].encode(), p[1].encode()); differ |= not whole
    cmos = circuit(raw, LN2); s = '%d%d' % (g, r)
    if s not in cmos: undecided = True; print('CHNK|nat|switch|%s|(g,r)=%s|U' % (p, s)); continue
    side, conflict = cmos[s]
    if env != '.els': side = [{'gitignore': 'githistory', 'githistory': 'gitignore'}[x] for x in side]      # his NOT, outside .els
    sides.add('+'.join(side) or 'none')
    print('CHNK|nat|switch|%s|purity=%.12f nat|coherence=%.12f nat|(g,r)=%s|env=%s|%s|conflict=%s' % (p, a, b, s, env,
          '|'.join('%s=%s' % (x, 'closed' if x in side else 'open') for x in ('gitignore', 'githistory')), 'yes' if conflict else 'none'))
said = [('EXP(sum)', same(nats, math.log(support)), 'support=%d' % support), ('pairs', len(pairs) == finals, finals), ('2*pairs', 2 * len(pairs) == qubits, 'qubits=%d' % qubits),
        ('22*21/2', routes == 231, 'routes=%d' % routes), ('inverse', bool(r), '0 nat')]
differ |= not all(ok for _, ok, _ in said)
print('CHNK|nat|sum=%.12f nat|' % nats + '|'.join('%s%s%s' % (a, eq(ok, True), b) for a, ok, b in said))
value = 0.0
for x in states: value = value * EXP(1) + x
rest, read = value, []
for k in reversed(range(len(states))): read.append(int(rest > EXP(k) - 1e-9)); rest -= read[-1] * EXP(k)
differ |= read != states
print('CHNK|nat|PACK|radix=e|states=%s|value=%.9f|read back%s|AND=%d|NAND=%d' % (''.join(map(str, states)), value, eq(read, states), all(states), not all(states)))
for name, code in re.findall(r'^(\S+) exit=(\d+)$', text, re.M): print('CHNK|nat|readout|%s|$status=%s|255-$status=%d' % (name, code, 255 - int(code)))
rc = 2 if undecided else 125 if differ else 0
print('CHNK|nat-switch|closed=%s|exit=%d' % (sides.pop() if rc == 0 and len(sides) == 1 else 'U', rc)); sys.exit(rc)
