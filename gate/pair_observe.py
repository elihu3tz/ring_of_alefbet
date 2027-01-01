"""pair_observe.py <repo url> <before, may be absent> <after, written here> [<artifact zips of the run that completed> <its name> <arrived, written here>] : what is seen at the border when a workflow completes.
Owner, 2026-12-29T00:14:44Z: "נסה להתייחס לסיום ה־workflow כאירוע בגבול בין סביבות. אין צורך להכיר את כל מה שקורה בסביבה השנייה כדי להגיב
לאירוע שמגיע ממנה. עקוב אחר מה שנצפה בגבול, חבר את המתג לפי התגובה בפועל, ואם מתגלה פער, השתמש בו כפידבק לתיקון החיבור."
Observed, our reading: every gitignore/githistory pair (both in one directory) at the newest commit of the public branches, each distinct
pair once, the pairs of @elihu3tz by name, and a pair that a run carries in an artifact and not in a branch (observed 2026-12-29: the job flip of
plumbing hourly turned its pair at every shot and no branch moved). Such a row stays until the same artifact arrives again. before == after by md5 and sha2: the pair did not move. Prints paths and hashes only."""
import glob, hashlib, os, subprocess, sys, tempfile, zipfile
url, before, after = sys.argv[1:4]
git = lambda d, *a: subprocess.run(['git', '-C', d, '-c', 'core.quotePath=false', '-c', 'credential.helper=', *a],
                                   capture_output=True, check=True, timeout=120).stdout.decode('utf-8', 'replace')
lines = set()
with tempfile.TemporaryDirectory() as d:
    git(d, 'init', '-q', '--bare'); git(d, 'fetch', '-q', '--depth=1', '--filter=blob:none', url, '+refs/heads/*:refs/t/*')
    trees = {}                                             # one reading per tree, however many branches hold it
    for l in git(d, 'for-each-ref', '--format=%(tree) %(refname)', 'refs/t').splitlines():
        tree, ref = l.split(' ', 1); trees.setdefault(tree, []).append(ref[len('refs/t/'):])
    for tree, refs in trees.items():
        dirs = {}
        for e in git(d, 'ls-tree', '-r', '-z', tree).split('\0')[:-1]:
            meta, path = e.split('\t', 1); base = os.path.basename(path)
            side = 0 if 'gitignore' in base else 1 if 'githistory' in base else None
            if side is not None: dirs.setdefault(os.path.dirname(path) or '.', {}).setdefault(side, []).append(meta.split()[2][:12])
        for p, s in dirs.items():
            if len(s) == 2:
                row = '%s|gitignore=%s|githistory=%s' % (p, '+'.join(s[0]), '+'.join(s[1])); lines.add('pair|' + row)
                if '@elihu3tz' in refs: lines.add('@elihu3tz|' + row)
was = open(before, encoding='utf-8').read() if os.path.isfile(before) else None
old = set((was or '').splitlines()); kept = {l for l in old if l.startswith('run|')}
if len(sys.argv) > 6:
    zips, by, arrived = sys.argv[4:7]; by = by.replace('|', '/'); oid = lambda b: hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()[:12]
    for z in sorted(glob.glob(os.path.join(zips, '*.zip'))):
        art, dirs = os.path.basename(z)[:-4].replace('|', '/'), {}
        try:
            with zipfile.ZipFile(z) as f:
                for i in f.infolist():
                    base = os.path.basename(i.filename)
                    if base in ('gitignore', '.gitignore', 'githistory', '.githistory') and i.file_size < 1 << 20:
                        dirs.setdefault(os.path.dirname(i.filename) or '.', {})[base.lstrip('.')] = f.read(i)
        except (OSError, zipfile.BadZipFile) as e: print('CHNK|border|artifact|%s|%s' % (art, type(e).__name__)); continue
        for p, s in sorted(dirs.items()):
            if len(s) == 2:
                name = 'run|%s|%s/%s' % (by, art, p); kept = {l for l in kept if not l.startswith(name + '|')}
                lines.add('%s|gitignore=%s|githistory=%s' % (name, oid(s['gitignore']), oid(s['githistory'])))
                o = os.path.join(arrived, str(len(os.listdir(arrived)) if os.path.isdir(arrived) else 0)); os.makedirs(o)
                for n, b in list(s.items()) + [('name', name[4:].encode())]: open(os.path.join(o, n), 'wb').write(b)
lines |= kept
now = ''.join(l + '\n' for l in sorted(lines)); open(after, 'w', encoding='utf-8').write(now)
h = lambda s: 'md5=%s,sha2=%s' % (hashlib.md5(s.encode()).hexdigest()[:8], hashlib.sha256(s.encode()).hexdigest()[:8])
moved = was is None or h(was) != h(now)
open(after + '.added', 'w', encoding='utf-8').write(''.join(l + '\n' for l in sorted(lines - old) if was is not None))
print('CHNK|border|before=%s|after=%s|%s|pairs=%d' % ('none' if was is None else h(was), h(now), '!=' if moved else '==', len(lines)))
if was is not None:
    for l in sorted(old - lines): print('CHNK|border|-|' + l)
    for l in sorted(lines - old): print('CHNK|border|+|' + l)
if os.environ.get('GITHUB_OUTPUT'):
    with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
        f.write('moved=%s\nadded=%s\n' % ('yes' if moved else 'no', 'yes' if was is not None and lines - old else 'no'))
