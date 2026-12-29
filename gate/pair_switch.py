"""pair_switch.py <pair-switch.mos.fet> <spec.ymlc> <pair_states.chnk> <pairs.seen> <ledger dir> [<repo url> <csv read from Hugging Face> [<arrived pairs>]]
The rows that the border saw added are read beside <arrived pairs>, in pairs.now.added.
.gitignore and .githistory as the two mos.fet of one pair; each is open or closed by the state (g,r) read at run time.
Owner, 2026-12-28: "אם אתה רואה אז זה תחבר דינמית בשער not בצד של הסביבה שהיא לא els, וcnot על שכבת הymlc" (23:10Z),
"זה יכול להיות אולי זוג mos.fet ומתג פתוח/סגור לפי מצבם" (23:14Z), "ואל תכריע מיד, תבדוק בלוג את המצבים השונים ואז בנה מתג" (23:15Z), "חבר בmos.fet את המרווח הפתוח" (23:34Z),
"הפוך ידנית לcmos לפני הרצה גם אם יש התנגשות" (23:35Z), "חשוב שתחבר כmos ותפעיל כcmos בכל מקרה" (23:37Z).
  Connected as mos, for every pair: LEFT mos fet mos RIGHT, as in graph-403/mos-fet/connect.py and els-union.yml ("BETWEEN: fet"):
  one MOS1 file per side, mos.fet.mos = blob, fet, blob, and gitignore-githistory.mos.fet = MOS1 of gitignore | fet | githistory.
  Operated as cmos: the fet is taken out of that connection and its CMOS circuit is run by ngspice; its outputs are the positions.
  The connection is built in the run's temporary directory and goes with it.
His definitions, used as written:
  "NAND works -> gitignore", "XOR or AND works -> githistory", "ident == 2 <=> matched by a rule"   (ledger/.gitignore)
  "XOR — matched by a rule and absent: gitignore and githistory in parallel."                       (ledger/.githistory)
  "NOT(A,B,GITIGNORE)": "GITHISTORY" and back                                                       (ymlc/spec.ymlc)
  "CNOT(control,target): (a,b)→(a,b XOR a)"                                                         (MA-CTX-REG-004.reg)
Our reading: closed = that side works. NOT exchanges the two mos.fet. CNOT control = a new pair was seen, target = link, from 0.
New = a pair in one directory with a blob outside pairs.seen, or one that arrived in the artifact of a run. For the csv: g = a rule matches its path,
r = it was read. For an arrived pair, entry by entry: g = a rule of its gitignore matches the entry, r = its githistory holds it, as flip/flip.py reads I and H.
New is also a pair whose bytes were known and that the border saw added (observed 2026-12-29T18:00Z: idles-fuses/hub came to @elihu3tz, gap=yes).
The states that the log showed are checked against the circuit; 11 was the open gap, and only the circuit gives it. A conflict
(both networks of a gate conduct, or an output between the rails) is printed and does not stop the run. Prints names, paths and hashes only; writes to no repository."""
import collections, contextlib, hashlib, io, os, re, subprocess, sys, tempfile
fet, spec, states, known, ledger = sys.argv[1:6]
url, csv, arrived = (sys.argv[6:9] + ['', '', ''])[:3]
added = os.path.join(os.path.dirname(arrived), 'pairs.now.added') if arrived else ''
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mount-clock')); import mos      # MOS1
mos.PFX = '.els/ymlc.pack@github.com/elihu3tz.ymlc/'     # as in mount-links/els.mos.fet
text = lambda p: open(p, encoding='utf-8').read()
NOT = dict(re.findall(r'"NOT\(A,B,(GIT\w+)\)": "(GIT\w+)"', text(spec)))
SEEN = {s: int(n) for s, n in re.findall(r'^CHNK\|state\|(\d\d)\|seen=(\d+)', text(states), re.M)}
LOG = {'00': {'GITIGNORE'}, '01': {'GITIGNORE'}, '10': {'GITIGNORE', 'GITHISTORY'}}     # as read from the runs; 11 has no line there
CNOT = lambda a, b: (a, 'U' if 'U' in (a, b) else b ^ a)
env = os.environ.get('ACTIVE_ENV') or 'none'
CSV = 'ring/exam_results.csv'
git = lambda d, *a: subprocess.run(['git', '-C', d, '-c', 'core.quotePath=false', '-c', 'credential.helper=', *a],
                                   capture_output=True, check=True, timeout=120).stdout

def connect(name, left, right):
    """gitignore mos fet mos githistory; returns the fet as it comes back out of the connection, and whether every check is ==."""
    m = {'gitignore': left, 'fet': open(fet, 'rb').read(), 'githistory': right}; order = list(m); ok = True
    blob = lambda f: hashlib.sha1(mos.obj(open(f, 'rb').read())).hexdigest()
    def eq(a, b):
        nonlocal ok; same = all(hashlib.new(h, a).digest() == hashlib.new(h, b).digest() for h in ('md5', 'sha256')); ok &= same
        return '==' if same else '!='
    with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()):
        p = lambda *x: os.path.join(t, *x)
        for n, c in m.items(): open(p(n), 'wb').write(c)
        for n in ('gitignore', 'githistory'): mos.pack(p(n + '.mos'), [p(n)])
        mos.pack(p('gitignore-githistory.mos.fet'), [p(n) for n in order])
        joint = '%s\nfet\n%s\n' % (blob(p('gitignore.mos')), blob(p('githistory.mos')))
        mos.unpack(p('gitignore-githistory.mos.fet'), p('out')); back = {n: open(p('out', n), 'rb').read() for n in order}
        sides = {}
        for n in ('gitignore', 'githistory'): mos.unpack(p(n + '.mos'), p(n + '.out')); sides[n] = open(p(n + '.out', n), 'rb').read()
    ways = [(w, eq(b''.join(m[n] for n in o), b''.join(back[n] for n in o))) for w, o in (('forward', order), ('reverse', order[::-1]))]
    ends = eq(left + right, sides['gitignore'] + sides['githistory'])
    print('CHNK|switch|mos|%s|gitignore mos fet mos githistory|mos.fet.mos=%s|%s|sides%s' % (
        name, hashlib.sha1(mos.obj(joint.encode())).hexdigest()[:7], '|'.join(w + e for w, e in ways), ends))
    return back['fet'], ok

def circuit(raw):
    """{state: (closed sides, conflict)}: the fet operated as cmos."""
    try:
        with tempfile.TemporaryDirectory() as t:
            f = os.path.join(t, 'fet'); open(f, 'wb').write(raw)
            out = subprocess.run(['ngspice', '-b', f], capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError) as e: print('CHNK|switch|cmos|%s' % type(e).__name__); return {}
    res = {}
    for row in re.findall(r'^STATE (\S+) (\S+) (\S+) (\S+) (\S+)$', out, re.M):
        g, r, ign, his, amps = map(float, row)
        res['%d%d' % (g > .9, r > .9)] = ({n for n, v in (('GITIGNORE', ign), ('GITHISTORY', his)) if v > .9},
                                          abs(amps) > 1e-6 or any(.2 < v < 1.6 for v in (ign, his)))
    return res

def switch(state):
    """Position of the two sides, or U where the circuit gave none."""
    if state not in CMOS: return 'gitignore=U|githistory=U'
    side = CMOS[state][0] if env == '.els' else {NOT[f] for f in CMOS[state][0]}
    return '|'.join('%s=%s' % (f.lower(), 'closed' if f in side else 'open') for f in ('GITIGNORE', 'GITHISTORY'))

def matched(rules, paths):
    with tempfile.TemporaryDirectory() as t:
        git(t, 'init', '-q'); open(os.path.join(t, '.gitignore'), 'wb').write(rules)
        return {p: int(subprocess.run(['git', '-C', t, 'check-ignore', '-q', '--no-index', p]).returncode == 0) for p in paths}

def new_pairs(d):
    seen = {l.split('|')[0] for l in text(known).splitlines()}
    came = {tuple(re.findall(r'\|git(?:ignore|history)=([0-9a-f]{12})', l)) for l in text(added).splitlines()} if os.path.isfile(added) else set()
    git(d, 'init', '-q', '--bare'); git(d, 'remote', 'add', 'o', url)      # a blob is fetched only when it is read
    git(d, 'fetch', '-q', '--depth=1', '--filter=blob:none', 'o', '+refs/heads/*:refs/t/*')
    found = {}
    for ref in git(d, 'for-each-ref', '--sort=-committerdate', '--format=%(refname)', 'refs/t').decode().splitlines():
        dirs = {}
        for e in git(d, 'ls-tree', '-r', '-z', ref).decode('utf-8', 'replace').split('\0')[:-1]:
            meta, path = e.split('\t', 1); base = os.path.basename(path)
            side = 'GITIGNORE' if 'gitignore' in base else 'GITHISTORY' if 'githistory' in base else None
            if side: dirs.setdefault(os.path.dirname(path), {})[side] = (path, meta.split()[2])
        for p in dirs.values():
            if len(p) == 2 and any(b not in seen for _, b in p.values()):
                found.setdefault(tuple(sorted(p.items())), ref[len('refs/t/'):])
            elif len(p) == 2 and (p['GITIGNORE'][1][:12], p['GITHISTORY'][1][:12]) in came:
                found.setdefault(tuple(sorted(p.items())), ref[len('refs/t/'):])
    return [(ref, dict(p)) for p, ref in found.items()]

rules, hist = (open(os.path.join(ledger, n), 'rb').read() for n in ('.gitignore', '.githistory'))
raw, linked = connect('ledger', rules, hist)
CMOS = circuit(raw); differ = not linked; undecided = len(CMOS) < 4
print('CHNK|switch|cmos|fet|md5=%s|sha2=%s|states=%d' % (hashlib.md5(raw).hexdigest()[:8], hashlib.sha256(raw).hexdigest()[:8], len(CMOS)))
for s in sorted(CMOS):
    same = s in LOG and CMOS[s][0] == LOG[s]; differ |= s in LOG and not same
    print('CHNK|switch|cmos|(g,r)=%s|closed=%s|conflict=%s|%s' % (s, '+'.join(sorted(CMOS[s][0], reverse=True)).lower() or 'none',
          'yes' if CMOS[s][1] else 'none', 'cmos%slog' % ('==' if same else '!=') if s in LOG else 'not in the log, position from the cmos'))
# 1. the pair of this push, path by path, as ymlc/ledger.py reads it
paths = re.findall(r'^(?:AND|XOR)\|\d\d\|\w+\|(.+)$', hist.decode('utf-8'), re.M) + re.findall(r'^#\s+0[01]\s+(\S.*?)\s*$', rules.decode('utf-8'), re.M)
g = matched(rules, paths)
count = collections.Counter('%d%d' % (g[p], os.path.lexists(os.path.join(ledger, p))) for p in paths)
for s in ('00', '01', '10', '11'):
    print('CHNK|switch|ledger|(g,r)=%s|now=%d|log=%d|env=%s|%s' % (s, count[s], SEEN.get(s, 0), env, switch(s)))
# 2. a new pair on a public branch: CNOT links it, and the Hugging Face read goes through its switch
if url:
    with tempfile.TemporaryDirectory() as d:
        came = sorted(os.listdir(arrived)) if os.path.isdir(arrived) else []
        try: pairs = new_pairs(d); control = int(bool(pairs or came))
        except (OSError, subprocess.SubprocessError) as e:
            print('CHNK|switch|scan|%s' % type(e).__name__); pairs, control = [], 'U'
        _, link = CNOT(control, 0); undecided |= link == 'U'
        print('CHNK|switch|CNOT|layer=ymlc|control(new pair)=%s|target(link)=0|link=%s|reverse=%s' % (control, link, CNOT(control, link)[1]))
        r = int(os.path.isfile(csv) and os.path.getsize(csv) > 0)
        for ref, p in pairs:
            try:
                left, right = (git(d, 'cat-file', 'blob', p[n][1]) for n in ('GITIGNORE', 'GITHISTORY'))
                raw, linked = connect(ref, left, right); differ |= not linked; CMOS = circuit(raw); s = '%d%d' % (matched(left, [CSV])[CSV], r)
            except (OSError, subprocess.SubprocessError) as e:
                undecided = True; print('CHNK|switch|read|%s|%s' % (ref, type(e).__name__)); continue
            print('CHNK|switch|link|%s|%s:%s + %s|(g,r)=%s|env=%s|%s' % (CSV, ref, p['GITIGNORE'][0], p['GITHISTORY'][0], s, env, switch(s)))
            print('CHNK|switch|linked|gitignore=%s|githistory=%s' % (p['GITIGNORE'][1][:12], p['GITHISTORY'][1][:12]))
        for n in came:
            left, right, ref = (open(os.path.join(arrived, n, x), 'rb').read() for x in ('gitignore', 'githistory', 'name')); ref = ref.decode()
            raw, linked = connect(ref, left, right); differ |= not linked; CMOS = circuit(raw); undecided |= len(CMOS) < 4
            held = {l[1:].strip() for l in right.decode('utf-8', 'replace').splitlines() if l.startswith('/')}
            entries = sorted(held | {l[1:].strip() for l in left.decode('utf-8', 'replace').splitlines() if l.startswith('/')}); g = matched(left, entries)
            for x in entries:
                s = '%d%d' % (g[x], x in held); print('CHNK|switch|link|%s|run %s|(g,r)=%s|env=%s|%s' % (x, ref, s, env, switch(s)))
            print('CHNK|switch|linked|gitignore=%s|githistory=%s' % tuple(hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()[:12] for b in (left, right)))
rc = 2 if undecided else 125 if differ else 0
print('CHNK|switch|exit=%d' % rc); sys.exit(rc)
