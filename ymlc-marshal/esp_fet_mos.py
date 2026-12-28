"""Joins each ESP terminal frame (frame.asm HANDLER output) with its mos-fet fuses (fuse-schema/fuses.chnk), by glyph.
Read-only: reads three files, prints lines, writes nothing."""
import re, sys
src = open(sys.argv[1], encoding='utf-8').read()
out = open(sys.argv[2], encoding='utf-8').read()
fuses = open(sys.argv[3], encoding='utf-8').read().splitlines()
arms = re.findall(r'^OCTOPUS ARM (\d+) ESP_TERMINALS \[([^\]]*)\]', src, re.M)
msgs = {}
for blk in re.findall(r'\[MSG\]\n(.*?)\n\[END\]', out, re.S):
    d = dict(l.split('=', 1) for l in blk.splitlines() if '=' in l)
    msgs[d['GLYPH']] = d
fet, mos = {}, {}
for l in fuses:
    f = l.split('|')
    if len(f) < 7 or f[1] != 'mos-fet': continue
    g, name = f[4].split('/', 1)
    (mos if name.endswith('.mos') else fet).setdefault(g, []).append('%s@%s' % (name, f[6][:7]))
n = 0
for a, gl in arms:
    for g in [x.strip() for x in gl.split(',')]:
        d = msgs.get(g, {})
        F, M = fet.get(g, []), mos.get(g, [])
        n += bool(F and M)
        print('ESP|ARM %s|GLYPH=%s|INODE=%s|COMMIT=%s|FET=%d|MOS=%d|%s|%s' % (
            a, g, d.get('INODE', ''), d.get('COMMIT', '')[:7], len(F), len(M), ','.join(F) or '-', ','.join(M) or '-'))
other = sorted(set(fet) | set(mos) - set(msgs))
print('CHNK|fet-mos|terminals=%d|both=%d|fuse_dirs_not_terminal=%s' % (len(msgs), n, ','.join(sorted((set(fet) | set(mos)) - set(msgs))) or '-'))
