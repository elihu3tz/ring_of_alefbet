"""pair_switch.py <spec.ymlc> <pair_states.chnk> <pairs.seen> <ledger dir> [<repo url> <csv read from Hugging Face>]
.gitignore and .githistory as the two mos.fet of one pair; each is open or closed by the state (g,r) read at run time.
Owner, 2026-12-28: "אם אתה רואה אז זה תחבר דינמית בשער not בצד של הסביבה שהיא לא els, וcnot על שכבת הymlc" (23:10Z),
"זה יכול להיות אולי זוג mos.fet ומתג פתוח/סגור לפי מצבם" (23:14Z), "ואל תכריע מיד, תבדוק בלוג את המצבים השונים ואז בנה מתג" (23:15Z).
His definitions, used as written:
  "NAND works -> gitignore", "XOR or AND works -> githistory", "ident == 2 <=> matched by a rule"   (ledger/.gitignore)
  "XOR — matched by a rule and absent: gitignore and githistory in parallel."                       (ledger/.githistory)
  "NOT(A,B,GITIGNORE)": "GITHISTORY" and back                                                       (ymlc/spec.ymlc)
  "CNOT(control,target): (a,b)→(a,b XOR a)"                                                         (MA-CTX-REG-004.reg)
Our reading: closed = that side works. NOT exchanges the two mos.fet. CNOT control = a new pair was seen, target = link, from 0.
New = a pair in one directory with a blob outside pairs.seen. For the csv: g = a rule matches its path, r = it was read.
A state with seen=0 in pair_states.chnk stays undecided (U). Prints names, paths and hashes only; writes to no repository."""
import collections, os, re, subprocess, sys, tempfile
spec, states, known, ledger = sys.argv[1:5]
url, csv = (sys.argv[5:7] + ['', ''])[:2]
text = lambda p: open(p, encoding='utf-8').read()
NOT = dict(re.findall(r'"NOT\(A,B,(GIT\w+)\)": "(GIT\w+)"', text(spec)))
SEEN = {s: int(n) for s, n in re.findall(r'^CHNK\|state\|(\d\d)\|seen=(\d+)', text(states), re.M)}
CLOSED = {'00': {'GITIGNORE'}, '01': {'GITIGNORE'}, '10': {'GITIGNORE', 'GITHISTORY'}}     # 11: no line in the log, no position
CNOT = lambda a, b: (a, 'U' if 'U' in (a, b) else b ^ a)
env = os.environ.get('ACTIVE_ENV') or 'none'
CSV = 'ring/exam_results.csv'
git = lambda d, *a: subprocess.run(['git', '-C', d, '-c', 'core.quotePath=false', '-c', 'credential.helper=', *a],
                                   capture_output=True, check=True, timeout=120).stdout

def switch(state):
    """Position of the two mos.fet, or U for a state the log never showed."""
    if not SEEN.get(state) or state not in CLOSED: return 'gitignore=U|githistory=U'
    side = CLOSED[state] if env == '.els' else {NOT[f] for f in CLOSED[state]}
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

undecided = False
# 1. the pair of this push, path by path, as ymlc/ledger.py reads it
rules, hist = open(os.path.join(ledger, '.gitignore'), 'rb').read(), text(os.path.join(ledger, '.githistory'))
paths = re.findall(r'^(?:AND|XOR)\|\d\d\|\w+\|(.+)$', hist, re.M) + re.findall(r'^#\s+0[01]\s+(\S.*?)\s*$', rules.decode('utf-8'), re.M)
g = matched(rules, paths)
count = collections.Counter('%d%d' % (g[p], os.path.lexists(os.path.join(ledger, p))) for p in paths)
for s in ('00', '01', '10', '11'):
    undecided |= bool(count[s]) and not SEEN.get(s)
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
            undecided |= not SEEN.get(s)
            print('CHNK|switch|link|%s|%s:%s + %s|(g,r)=%s|env=%s|%s' % (CSV, ref, p['GITIGNORE'][0], p['GITHISTORY'][0], s, env, switch(s)))
rc = 2 if undecided else 0
print('CHNK|switch|exit=%d' % rc); sys.exit(rc)
