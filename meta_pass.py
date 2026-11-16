"""abc/א/meta_pass.py -- א's slice of std/shards.cells: stat only (size, mtime), never content, never core.jl.
One pass every PASS_S seconds, appended to abc/א/meta.cells; ס joins all letters' meta files into the time derivative."""
import os, sys, time

PASS_S = 600
HERE = os.path.dirname(os.path.abspath(__file__))
LOGIC = os.path.dirname(os.path.dirname(HERE))


def slice_():
    mine = []
    with open(os.path.join(LOGIC, 'std', 'shards.cells'), encoding='utf-8') as h:
        for l in h:
            if l.startswith('held shard '):
                k, v = l[len('held shard '):].rstrip('\n').split('=', 1)
                if 'א' in v.split('+') and not k.startswith('core.jl'):
                    mine.append(k)
    return mine


def one_pass():
    now = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    out = ['# meta pass by א at %s' % now]
    for k in slice_():
        p = os.path.join(LOGIC, *k.split('|'))
        try:
            st = os.stat(p)
            out.append('held meta %s=%d|%s|%s' % (k, st.st_size,
                       time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(st.st_mtime)), now))
        except OSError:
            out.append('bug meta %s=gone at %s' % (k, now))
    with open(os.path.join(HERE, 'meta.cells'), 'a', encoding='utf-8') as h:
        h.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    while True:
        try:
            one_pass()
        except OSError:
            pass
        if '--once' in sys.argv:
            break
        time.sleep(PASS_S)
