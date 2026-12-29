"""pair_observe.py <repo url> <before, may be absent> <after, written here> : what is seen at the border when a workflow completes.
Owner, 2026-12-29T00:14:44Z: "נסה להתייחס לסיום ה־workflow כאירוע בגבול בין סביבות. אין צורך להכיר את כל מה שקורה בסביבה השנייה כדי להגיב
לאירוע שמגיע ממנה. עקוב אחר מה שנצפה בגבול, חבר את המתג לפי התגובה בפועל, ואם מתגלה פער, השתמש בו כפידבק לתיקון החיבור."
Observed, our reading: every gitignore/githistory pair (both in one directory) at the newest commit of the public branches, each distinct
pair once, and the pairs of @elihu3tz by name. before == after by md5 and sha2: the pair did not move. Prints paths and hashes only."""
import hashlib, os, subprocess, sys, tempfile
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
now = ''.join(l + '\n' for l in sorted(lines)); open(after, 'w', encoding='utf-8').write(now)
h = lambda s: 'md5=%s,sha2=%s' % (hashlib.md5(s.encode()).hexdigest()[:8], hashlib.sha256(s.encode()).hexdigest()[:8])
was = open(before, encoding='utf-8').read() if os.path.isfile(before) else None
moved = was is None or h(was) != h(now); old = set((was or '').splitlines())
print('CHNK|border|before=%s|after=%s|%s|pairs=%d' % ('none' if was is None else h(was), h(now), '!=' if moved else '==', len(lines)))
if was is not None:
    for l in sorted(old - lines): print('CHNK|border|-|' + l)
    for l in sorted(lines - old): print('CHNK|border|+|' + l)
if os.environ.get('GITHUB_OUTPUT'):
    with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
        f.write('moved=%s\nadded=%s\n' % ('yes' if moved else 'no', 'yes' if was is not None and lines - old else 'no'))
