"""Constant numbers that recur in the structure, used as references between paths.
A number written into code (not produced by a run) is constant. When it recurs in several
files it probably names one path seen from several places:
  linked     -- one file names the other (include/import/path): the number nests a reference
  equivalent -- no file names the other: the same constant reached independently
Each number becomes a ref refs/num/<n> in the envelope: a tree of empty-blob cells named
"file:line" -- content 0 bytes, so pay pays nothing; only the names carry the route.
  python numwire.py <git-dir> <files...>
"""
import os, re, subprocess, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')
gd, files = sys.argv[1], sys.argv[2:]
G = lambda *a, i=None: subprocess.run(['git', '--git-dir', gd, '-c', 'user.name=elihu', '-c', 'user.email=elihu100@gmail.com', *a],
                                      input=i, capture_output=True).stdout.decode().strip()
LIT = re.compile(r'(?<![\w.#])(0x[0-9a-fA-F]+|\d+)(?![\w.])')
STAMP = re.compile(r'\d\d:\d\d:\d\d|\d{8}T\d+|20\d\d-\d\d-\d\d')       # time: ignored, like .gitignore
seen, text = defaultdict(list), {}
for f in files:
    t = open(f, encoding='utf-8', errors='replace').read(); name = os.path.basename(f); text[name] = t
    for i, line in enumerate(t.splitlines(), 1):
        line = STAMP.sub(' ', line)
        for m in LIT.finditer(line):
            s = m.group(1); v = int(s, 16) if s[:2].lower() == '0x' else int(s)
            seen[v].append((name, i))
names = list(text)
def linked(a, b):                     # does one file name the other?
    stem = lambda n: n.rsplit('.', 1)[0]
    return stem(b) in text[a] or stem(a) in text[b]
rec = {v: occ for v, occ in seen.items() if len({n for n, _ in occ}) >= 2}
empty = G('hash-object', '-w', '--stdin', i=b'')
paid = 0
print(f'{len(seen)} constants, {len(rec)} recur in 2+ files')
rows = []
for v, occ in sorted(rec.items(), key=lambda kv: -len({n for n, _ in kv[1]})):
    fs = sorted({n for n, _ in occ})
    pairs = [(a, b) for i, a in enumerate(fs) for b in fs[i + 1:]]
    lk = sum(linked(a, b) for a, b in pairs)
    kind = 'linked' if lk == len(pairs) else 'equivalent' if lk == 0 else f'mixed {lk}/{len(pairs)}'
    tree = G('mktree', i=''.join(f'100644 blob {empty}\t{n}:{l}\n' for n, l in sorted(set(occ))).encode())
    c = G('commit-tree', tree, '-m', f'constant {v}: {kind} across {len(fs)} files')
    G('update-ref', f'refs/num/{v}', c)
    paid += sum(int(G('cat-file', '-s', b)) for b in [empty])  # every cell is the same empty blob
    rows.append((v, len(fs), len(occ), kind))
for v, nf, no, kind in rows[:24]:
    print(f'  {v:>8}  files {nf:2}  places {no:4}  {kind}')
print(f'refs/num written: {len(rows)}   content paid: {paid} bytes (every cell is the empty blob {empty[:7]})')
