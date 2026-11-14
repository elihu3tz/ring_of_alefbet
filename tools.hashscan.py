"""Every '#' and '++' in the observations, with what stands next to it: where it is seen from, what it looks at."""
import re, sys, os
sys.stdout.reconfigure(encoding="utf-8")
from collections import Counter, defaultdict
D = 'C:/Users/elihu/Downloads'; L = D + '/x86-mini-emulator'; S = sys.argv[1]
groups = {
  'core (my code+logs)': [L],
  'envelope (git messages+notes)': [S + '/env_messages.txt', S + '/env_notes.txt'],
  'user files (Downloads top)': [D],
  'user gate (formats zip, nand7 manifest)': [S + '/ftuf/ftu_formats', S + '/nand7/manifest.json'],
}
def files(p):
    if os.path.isfile(p): yield p; return
    top = p == D
    for root, dirs, fs in os.walk(p):
        dirs[:] = [] if top else [d for d in dirs if d not in ('.envelope', '.git', 'fan', 'snapshots')]
        for f in fs:
            q = os.path.join(root, f)
            if os.path.getsize(q) < 2_000_000: yield q
def text(q):
    b = open(q, 'rb').read()
    if b[:2] in (b'\xff\xfe', b'\xfe\xff') or (b.count(b'\0') and b[1:2] == b'\0'): return b.decode('utf-16', 'replace')
    if b.count(b'\0') > len(b) // 50: return None          # binary: not read as text
    return b.decode('utf-8', 'replace')
HASH = [
  ('color #RRGGBB', re.compile(r'#[0-9A-Fa-f]{6}\b')),
  ('shebang #!', re.compile(r'^#!', re.M)),
  ('preprocessor #include/#define', re.compile(r'#\s*(include|define|pragma|if|endif|ifdef|ifndef)\b')),
  ('julia block #= =#', re.compile(r'#=|=#')),
  ('# at line start (heading in md/mmd, comment in code)', re.compile(r'^[ 	]*#{1,6}\s', re.M)),
  ('rust attribute #[', re.compile(r'#!?\[')),
  ('iri fragment ...#name (ttl, urls)', re.compile(r'[\w/.]#[A-Za-z_]')),
  ('# inline, after code on the same line', re.compile(r'#')),          # everything left: a comment, the code observing itself
]
PLUS = [
  ('name C++ / g++ / c++ / .gpp', re.compile(r'\b[CcGg]\+\+|\bgpp\b')),
  ('diff header +++', re.compile(r'\+\+\+')),
  ('postfix x++', re.compile(r'[\w\]\)]\+\+(?![\w+])')),
  ('prefix ++x', re.compile(r'(?<![\w+])\+\+[\w(]')),
  ('concat a ++ b (zig, haskell)', re.compile(r'\s\+\+\s')),
  ('other ++', re.compile(r'\+\+')),
]
def scan(rules, txt):
    seen, out = set(), []
    for name, rx in rules:
        for m in rx.finditer(txt):
            if m.start() in seen or any(s in seen for s in range(m.start(), m.end())): continue
            seen.update(range(m.start(), m.end())); out.append((name, m.start()))
    return out
for title, rules, ch in (('#', HASH, '#'), ('++', PLUS, '++')):
    print(f'\n===== {title} =====')
    for g, ps in groups.items():
        cnt, ext, ex = Counter(), defaultdict(Counter), {}
        for p in ps:
            for q in files(p):
                t = text(q)
                if not t or ch not in t: continue
                e = os.path.splitext(q)[1] or os.path.basename(q)
                for name, at in scan(rules, t):
                    cnt[name] += 1; ext[name][e] += 1
                    ex.setdefault(name, (os.path.basename(q), t[max(0, at - 18):at + 22].replace('\n', '⏎')))
        print(f'-- {g}: {sum(cnt.values())}')
        for name, n in cnt.most_common():
            f, s = ex[name]
            print(f'   {n:6}  {name:40} in {dict(ext[name].most_common(5))}')
            print(f'           e.g. {f}: «{s}»')
