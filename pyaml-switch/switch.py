"""switch.py <switch.ymlc> <2|4|8|all>: PyYAML reads the owner's mapping, ident picks the side, the side reads its frame.
exit 0 = every reading ==, 125 = one !=, 127 = the runtime of a side is absent, 2 = ident outside the mapping."""
import base64, hashlib, marshal, os, re, subprocess, sys, tempfile, yaml
here = os.path.dirname(os.path.abspath(sys.argv[1])); Y = yaml.safe_load(open(sys.argv[1], encoding='utf-8')); text = Y['mapping'].encode()
out = lambda op, target, p: print('CHNK|claude|pyaml-switch|%s|%s|U|%s' % (op, target, p), flush=True)
rows = [[c.strip() for c in l.split('|')][1:] for l in Y['mapping'].splitlines()]
SIDE = {int(r[1][6:]): (r[0], r[2], r[3] if len(r) > 3 else '') for r in rows if re.fullmatch(r'ident=\d+', r[1])}
OWN = {r[0]: r[1:] for r in rows if r[1].startswith('$')}
c = base64.b85encode(text); n = len(c); nxt = lambda i: c[(i + 1) % n]
frame = {'MSB': bytes(b << 1 & 255 | nxt(i) >> 6 for i, b in enumerate(c)), 'LSB': bytes(b << 1 & 255 | nxt(i) & 1 for i, b in enumerate(c))}
eq = lambda a, b: '==' if all(hashlib.new(h, a).digest() == hashlib.new(h, b).digest() for h in ('md5', 'sha256')) else '!='
def run(cmd, f):
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, 'f'); open(p, 'wb').write(f)
        try: r = subprocess.run(cmd + [p], capture_output=True, timeout=120)
        except FileNotFoundError: return 127, b''
        return r.returncode, r.stdout
def back(b):
    try: return base64.b85decode(b)
    except ValueError: return b''
READER = {'Node.js': ['node', os.path.join(here, 'lsb.js')], 'Node.jl': ['julia', '--startup-file=no', os.path.join(here, 'msb.jl')]}
ask = sys.argv[2]; codes = []
out('mapping', 'pyaml', 'version=%s idents=%s' % (yaml.__version__, ','.join(map(str, sorted(SIDE)))))
if ask != 'all' and (not ask.isdigit() or int(ask) not in SIDE): out('switch', 'closed', 'ident outside the mapping exit=2'); sys.exit(2)
for ident in sorted(SIDE) if ask == 'all' else [int(ask)]:
    name, bits, form = SIDE[ident]; tag = 'ident%d' % ident
    out('switch', tag, 'side=%s bits=%s form=%s own=%s' % (name, bits, form or 'none', ' '.join(OWN.get(name, [])) or 'none'))
    if bits == 'MSB+LSB':
        b = marshal.loads(marshal.dumps((frame['MSB'], frame['LSB']))); s = eq(b[0] + b[1], frame['MSB'] + frame['LSB'])
        s = s if eq(bytes(x >> 1 for x in b[0]), bytes(x >> 1 for x in b[1])) == '==' else '!='
        out('read', tag, 'marshal both frames %s exit=%d' % (s, 0 if s == '==' else 125)); codes.append(0 if s == '==' else 125); continue
    mine, other = (frame['MSB'], frame['LSB']) if bits == 'MSB only' else (frame['LSB'], frame['MSB'])
    rc, got = run(READER[name], mine)
    if rc == 127: out('read', tag, 'runtime %s absent exit=127' % READER[name][0]); codes.append(127); continue
    s = eq(back(got), text) if rc == 0 else '!='
    out('read', tag, 'sha2 %s %s %s exit=%d' % (hashlib.sha256(back(got)).hexdigest()[:8], s, hashlib.sha256(text).hexdigest()[:8], rc))
    x, _ = run(READER[name], other); out('not', tag, 'the other frame is refused exit=%d' % x)
    if form == 'snippets verbatim' and rc == 0:
        for l in back(got).decode().splitlines(): out('snippet', tag, l)
    codes.append(0 if s == '==' and x == 125 else 125)
rc = 125 if 125 in codes else 127 if 127 in codes else 0
out('run', 'exit', 'exit=%d' % rc); sys.exit(rc)
