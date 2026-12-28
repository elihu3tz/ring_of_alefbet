"""TERMINAL ESP display (frame.asm): groups the HANDLER's [MSG] frames by OCTOPUS ARM.
Reads frame.asm and the handler output; GET-only handler output, no writes."""
import re, sys
src = open(sys.argv[1], encoding='utf-8').read()
out = open(sys.argv[2], encoding='utf-8').read()
hub = re.search(r'^OCTOPUS HUB (\S+)', src, re.M).group(1)
arms = re.findall(r'^OCTOPUS ARM (\d+) ESP_TERMINALS \[([^\]]*)\]', src, re.M)
disp = re.search(r'^\s*DISPLAY \[([^\]]*)\]', src, re.M).group(1).replace(' ', '').split(',')
msgs = {}
for blk in re.findall(r'\[MSG\]\n(.*?)\n\[END\]', out, re.S):
    d = dict(l.split('=', 1) for l in blk.splitlines() if '=' in l)
    msgs[d['GLYPH']] = d
print('CHNK|hub|%s|arms=%d|terminals=%d' % (hub, len(arms), sum(len(a[1].split(',')) for a in arms)))
for n, gl in arms:
    for g in [x.strip() for x in gl.split(',')]:
        d = msgs.get(g)
        if d is None:
            print('ESP|ARM %s|GLYPH=%s|FRAME=MISSING' % (n, g)); continue
        print('ESP|ARM %s|' % n + '|'.join('%s=%s' % (k, d.get(k, '')) for k in disp))
