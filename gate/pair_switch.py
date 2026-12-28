"""pair_switch.py <pair-switch.cmos.fet> <spec.ymlc> <pair_states.chnk> <pairs.seen> <ledger dir> [<repo url> <csv read from Hugging Face>]
.gitignore and .githistory as the two mos.fet of one pair; each is open or closed by the state (g,r) read at run time.
Owner, 2026-12-28: "אם אתה רואה אז זה תחבר דינמית בשער not בצד של הסביבה שהיא לא els, וcnot על שכבת הymlc" (23:10Z),
"זה יכול להיות אולי זוג mos.fet ומתג פתוח/סגור לפי מצבם" (23:14Z), "ואל תכריע מיד, תבדוק בלוג את המצבים השונים ואז בנה מתג" (23:15Z), "חבר בmos.fet את המרווח הפתוח" (23:34Z),
"הפוך ידנית לcmos לפני הרצה גם אם יש התנגשות" (23:35Z). The positions are the outputs of the CMOS circuit, run by ngspice.
His definitions, used as written:
  "NAND works -> gitignore", "XOR or AND works -> githistory", "ident == 2 <=> matched by a rule"   (ledger/.gitignore)
  "XOR — matched by a rule and absent: gitignore and githistory in parallel."                       (ledger/.githistory)
  "NOT(A,B,GITIGNORE)": "GITHISTORY" and back                                                       (ymlc/spec.ymlc)
  "CNOT(control,target): (a,b)→(a,b XOR a)"                                                         (MA-CTX-REG-004.reg)
Our reading: closed = that side works. NOT exchanges the two mos.fet. CNOT control = a new pair was seen, target = link, from 0.
New = a pair in one directory with a blob outside pairs.seen. For the csv: g = a rule matches its path, r = it was read.
The states that the log showed are checked against the circuit; 11 was the open gap, and only the circuit gives it. A conflict
(both networks of a gate conduct, or an output between the rails) is printed and does not stop the run. Prints names, paths and hashes only; writes to no repository."""
import collections, hashlib, os, re, subprocess, sys, tempfile
cmos, spec, states, known, ledger = sys.argv[1:6]
url, csv = (sys.argv[6:8] + ['', ''])[:2]
text = lambda p: open(p, encoding='utf-8').read()
NOT = dict(re.findall(r'"NOT\(A,B,(GIT\w+)\)": "(GIT\w+)"', text(spec)))
SEEN = {s: int(n) for s, n in re.findall(r'^CHNK\|state\|(\d\d)\|seen=(\d+)', text(states), re.M)}
LOG = {'00': {'GITIGNORE'}, '01': {'GITIGNORE'}, '10': {'GITIGNORE', 'GITHISTORY'}}     # as read from the runs; 11 has no line there
CNOT = lambda a, b: (a, 'U' if 'U' in (a, b) else b ^ a)
env = os.environ.get('ACTIVE_ENV') or 'none'
CSV = 'ring/exam_results.csv'
git = lambda d, *a: subprocess.run(['git', '-C', d, '-c', 'core.quotePath=false', '-c', 'credential.helper=', *a],
                                   capture_output=True, check=True, timeout=120).stdout

def circuit():
    """{state: (closed sides, conflict)} from the CMOS netlist."""
    try: out = subprocess.run(['ngspice', '-b', cmos], capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError) as e: print('CHNK|switch|cmos.fet|%s' % type(e).__name__); return {}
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
    return [(ref, dict(p)) for p, ref in found.items()]

CMOS = circuit(); differ = False; undecided = len(CMOS) < 4
raw = open(cmos, 'rb').read()
print('CHNK|switch|cmos.fet|md5=%s|sha2=%s|states=%d' % (hashlib.md5(raw).hexdigest()[:8], hashlib.sha256(raw).hexdigest()[:8], len(CMOS)))
for s in sorted(CMOS):
    same = s in LOG and CMOS[s][0] == LOG[s]; differ |= s in LOG and not same
    print('CHNK|switch|cmos.fet|(g,r)=%s|closed=%s|conflict=%s|%s' % (s, '+'.join(sorted(CMOS[s][0], reverse=True)).lower() or 'none',
          'yes' if CMOS[s][1] else 'none', 'cmos.fet%slog' % ('==' if same else '!=') if s in LOG else 'not in the log, position from cmos.fet'))
# 1. the pair of this push, path by path, as ymlc/ledger.py reads it
rules, hist = open(os.path.join(ledger, '.gitignore'), 'rb').read(), text(os.path.join(ledger, '.githistory'))
paths = re.findall(r'^(?:AND|XOR)\|\d\d\|\w+\|(.+)$', hist, re.M) + re.findall(r'^#\s+0[01]\s+(\S.*?)\s*$', rules.decode('utf-8'), re.M)
g = matched(rules, paths)
count = collections.Counter('%d%d' % (g[p], os.path.lexists(os.path.join(ledger, p))) for p in paths)
for s in ('00', '01', '10', '11'):
    print('CHNK|switch|ledger|(g,r)=%s|now=%d|log=%d|env=%s|%s' % (s, count[s], SEEN.get(s, 0), env, switch(s)))
# 2. a new pair on a public branch: CNOT links it, and the Hugging Face read goes through its switch
if url:
    with tempfile.TemporaryDirectory() as d:
        try: pairs = new_pairs(d); control = int(bool(pairs))
        except (OSError, subprocess.SubprocessError) as e:
            print('CHNK|switch|scan|%s' % type(e).__name__); pairs, control = [], 'U'
        _, link = CNOT(control, 0); undecided |= link == 'U'
        print('CHNK|switch|CNOT|layer=ymlc|control(new pair)=%s|target(link)=0|link=%s|reverse=%s' % (control, link, CNOT(control, link)[1]))
        r = int(os.path.isfile(csv) and os.path.getsize(csv) > 0)
        for ref, p in pairs:
            try: s = '%d%d' % (matched(git(d, 'cat-file', 'blob', p['GITIGNORE'][1]), [CSV])[CSV], r)
            except (OSError, subprocess.SubprocessError) as e:
                undecided = True; print('CHNK|switch|read|%s|%s' % (ref, type(e).__name__)); continue
            print('CHNK|switch|link|%s|%s:%s + %s|(g,r)=%s|env=%s|%s' % (CSV, ref, p['GITIGNORE'][0], p['GITHISTORY'][0], s, env, switch(s)))
rc = 2 if undecided else 125 if differ else 0
print('CHNK|switch|exit=%d' % rc); sys.exit(rc)
