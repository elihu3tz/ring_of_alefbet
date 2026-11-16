"""pairs.py (by י, read-only; lives in abc/י, writes nothing but stdout)

One line per name-neighbour pair, the names sorted as Explorer's Name column does, closed into a ring:
    held pair a|b=KB a, KiB a|KB b, KiB b|log ratio|L a, L b|cos jump|cos size|time
KB = bytes / 1000, KiB = bytes / 1024; footprint = state/<n>.json + .jsonl + .jsonl.gz + state/archive/<n>.*.gz
log ratio = log(KiB a / KiB b); L is the "L" each node published (the ledger snapshot, load.py's L_i)
cos jump: cosine of the two jump series |Δs| per tick (the rows carry s, not a "jump" field)
cos size: cosine of the two size-delta series, bytes of rows per minute
A pair with no motion (zero norm or fewer than 2 points) prints "held", never a made-up 0.
Also prints the DAG lists (parents, children) of every name from ring/dag.cells.
    python -I -X utf8 abc/י/pairs.py [window=60]
"""
import glob
import gzip
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RING = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'ring')
SD = os.path.join(RING, 'state')
WIN = int(sys.argv[1]) if len(sys.argv) > 1 else 60
TAIL = 4_000_000                                              # read at most the last 4 MB of a raw jsonl


def names():
    out = set()
    for f in glob.glob(os.path.join(SD, '*.json')):
        out.add(os.path.basename(f)[:-5])
    return sorted(out, key=lambda x: (x.casefold(), x))


def footprint(n):
    tot = 0
    for f in (os.path.join(SD, n + '.json'), os.path.join(SD, n + '.jsonl'), os.path.join(SD, n + '.jsonl.gz')):
        try:
            tot += os.path.getsize(f)
        except OSError:
            pass
    for f in glob.glob(os.path.join(SD, 'archive', n + '.*.gz')):
        try:
            tot += os.path.getsize(f)
        except OSError:
            pass
    return tot


def rows(n):
    """(t, s, nbytes) of the newest rows: raw jsonl tail, else the batched .gz. Never raises."""
    out = []
    raw = os.path.join(SD, n + '.jsonl')
    try:
        with open(raw, 'rb') as h:
            h.seek(0, 2)
            sz = h.tell()
            h.seek(max(0, sz - TAIL))
            data = h.read()
        lines = data.split(b'\n')
        if sz > TAIL:
            lines = lines[1:]
    except OSError:
        lines = []
    if len(lines) < 3:
        try:
            with gzip.open(os.path.join(SD, n + '.jsonl.gz'), 'rb') as h:
                lines = h.read().split(b'\n')[-20000:]
        except (OSError, EOFError):
            pass
    for ln in lines:
        if not ln.strip():
            continue
        try:
            d = json.loads(ln.decode('utf-8', 'replace'))
            out.append((float(d['t']), complex(*d['s']), len(ln) + 1))
        except Exception:
            pass
    return out


def jump_series(rs):
    """{second: |Δs|} from consecutive rows."""
    j = {}
    for a, b in zip(rs, rs[1:]):
        v = abs(b[1] - a[1])
        if math.isfinite(v):
            j[int(b[0])] = v
    return j


def size_series(rs):
    """{minute: bytes of rows written in that minute} (bytes per minute, from the rows themselves)."""
    m = {}
    for t, _, nb in rs:
        m[int(t // 60)] = m.get(int(t // 60), 0) + nb
    if len(m) > 2:                                            # the newest minute is still filling: leave it out
        m.pop(max(m))
    return m


def cos(a, b):
    ks = sorted(set(a) & set(b))[-WIN:]
    if len(ks) < 2:
        return 'held'
    x, y = [a[k] for k in ks], [b[k] for k in ks]
    nx, ny = math.sqrt(sum(v * v for v in x)), math.sqrt(sum(v * v for v in y))
    if nx == 0 or ny == 0:
        return 'held'
    return '%.4f' % (sum(p * q for p, q in zip(x, y)) / (nx * ny))


def dag():
    par = {}
    try:
        with open(os.path.join(RING, 'dag.cells'), encoding='utf-8') as h:
            for ln in h:
                p = ln.strip().split(' ', 2)
                if len(p) == 3 and p[0] == 'held' and p[1] == 'parents' and '=' in p[2]:
                    c, ps = p[2].split('=', 1)
                    par[c] = [x for x in ps.split(',') if x]
    except OSError:
        pass
    return par


def Lof(n):
    try:
        with open(os.path.join(SD, n + '.json'), encoding='utf-8') as h:
            return float(json.load(h)['L'])
    except Exception:
        return None


def main():
    ns = names()
    if len(ns) < 2:
        return
    par = dag()
    print('# י pairs: %d names sorted by Name, ring closed (%s meets %s); window %d' % (len(ns), ns[-1], ns[0], WIN))
    for n in ns:
        kids = sorted(c for c, ps in par.items() if n in ps)
        print('held dag %s=parents:%s|children:%s' % (n, ','.join(par.get(n, [])), ','.join(kids)))
    fp = {n: footprint(n) for n in ns}
    rs = {n: rows(n) for n in ns}
    js = {n: jump_series(rs[n]) for n in ns}
    sz = {n: size_series(rs[n]) for n in ns}
    now = time.strftime('%H:%M:%S', time.gmtime())
    for i, a in enumerate(ns):
        b = ns[(i + 1) % len(ns)]
        ka, kb = fp[a], fp[b]
        ratio = '%.4f' % math.log((ka / 1024) / (kb / 1024)) if ka > 0 and kb > 0 else 'held'
        La, Lb = Lof(a), Lof(b)
        Ls = '%s, %s' % (('%.3f' % La) if La is not None else 'held', ('%.3f' % Lb) if Lb is not None else 'held')
        print('held pair %s|%s=%.3f KB, %.3f KiB|%.3f KB, %.3f KiB|%s|L %s|%s|%s|%s' % (
            a, b, ka / 1000, ka / 1024, kb / 1000, kb / 1024, ratio, Ls, cos(js[a], js[b]), cos(sz[a], sz[b]), now))


if __name__ == '__main__':
    main()
