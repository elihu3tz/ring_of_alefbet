"""lc2m.py (by י, for א's want, kept in abc/י)  --  .lc <-> marshal, and the -l helix on the torus

    python -I -X utf8 abc/י/lc2m.py lc2m <file.lc> [out.m]     .lc (one JSON object per line) -> marshal
    python -I -X utf8 abc/י/lc2m.py m2lc <file.m>  [out.lc]    and the way back
    python -I -X utf8 abc/י/lc2m.py -l   <file.lc>             the helix: line n onto the torus

lc2m: out = marshal.dumps((keys, rows, held)); keys are written ONCE, rows are tuples in the same key order.
  `held` is {index: raw line} for a line that does not come back equal when re-dumped as canonical JSON
  (separators , and :, ensure_ascii False, keys in the file's own order). Such a line is held as a bug, never
  fixed: its row is None and m2lc writes the raw line back as it was, so the round trip is always byte for byte.
  For a file with no bug lines `held` is {} and the content is exactly (keys, rows) as specified.
  Default output goes to abc/י (this folder), not next to the input, so nothing outside abc/י changes.
-l: for each of the N lines, n = 0..N-1:  major = n * 2pi / N (one turn of the helix),  minor = n * pi / 17
  (as LD.torus does for orders). Output per line:  held helix <name> <n>=major|minor
LIMITS: bytecode is version-bound, data with the same marshal.version is not: m2lc reads a .m across Python versions (3.12
  and 3.13) when its stored marshal.version matches, and refuses (held as bug) only when it differs. The old (major, minor)
  stamp is kept in the file, never erased (old files with only the stamp are still checked by it). A .m is not a store, it is a
  cache of a .lc. NEVER read a marshal file that came from outside the ring: marshal.loads is not safe on foreign data.
"""
import json
import marshal
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.version_info[:2]
NORD = 17


def dump(row, keys):
    return json.dumps(dict(zip(keys, row)), separators=(',', ':'), ensure_ascii=False)


def read_lc(path):
    with open(path, 'rb') as h:
        return h.read().decode('utf-8').split('\n')


def to_marshal(path, out=None):
    lines = read_lc(path)
    trailing = lines and lines[-1] == ''
    if trailing:
        lines = lines[:-1]
    keys, rows, held = None, [], {}
    for i, ln in enumerate(lines):
        try:
            d = json.loads(ln)
            ok = isinstance(d, dict)
        except ValueError:
            ok = False
        if ok and keys is None:
            keys = tuple(d)
        if ok and tuple(d) == keys:
            row = tuple(d[k] for k in keys)
            if dump(row, keys) == ln:
                rows.append(row)
                continue
        held[i] = ln                                                   # a bug: kept as it is, never fixed
        rows.append(None)
        print('bug lc2m %s %d=line does not come back equal, held raw' % (os.path.basename(path), i), file=sys.stderr)
    out = out or os.path.join(HERE, os.path.splitext(os.path.basename(path))[0] + '.m')
    blob = marshal.dumps((keys or (), rows, held, trailing, PY, marshal.version))
    with open(out, 'wb') as h:
        h.write(blob)
    print('held lc2m %s=%d lines|%d keys once|%d held|%d bytes in, %d bytes out|%s' % (
        os.path.basename(path), len(rows), len(keys or ()), len(held), os.path.getsize(path), len(blob), out))
    return out


def from_marshal(path, out=None):
    with open(path, 'rb') as h:
        t = marshal.loads(h.read())                                    # only ever a file made by this tool, in the ring
    keys, rows, held, trailing, py = t[:5]                            # py = the old (major, minor) stamp, kept as it was
    mv = t[5] if len(t) > 5 else None                                 # marshal.version stored by newer files
    if mv is None:
        same = tuple(py) == PY                                        # an old file carries only the stamp: as before
    else:
        same = mv == marshal.version                                  # data with the same marshal.version reads across 3.12 and 3.13
    if not same:
        print('bug m2lc %s=marshal from python %s version %s, this is %s version %s, held not read' % (
            os.path.basename(path), tuple(py), mv, PY, marshal.version), file=sys.stderr)
        sys.exit(1)
    lines = [held[i] if i in held else dump(r, keys) for i, r in enumerate(rows)]
    out = out or os.path.join(HERE, os.path.splitext(os.path.basename(path))[0] + '.back.lc')
    with open(out, 'wb') as h:
        h.write(('\n'.join(lines) + ('\n' if trailing else '')).encode('utf-8'))
    print('held m2lc %s=%d lines|%s' % (os.path.basename(path), len(lines), out))
    return out


def helix(path):
    name = os.path.splitext(os.path.basename(path))[0]
    lines = read_lc(path)
    if lines and lines[-1] == '':
        lines = lines[:-1]
    N = len(lines)
    for n in range(N):
        print('held helix %s %d=%.6f|%.6f' % (name, n, n * 2 * math.pi / N, n * math.pi / NORD))


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'lc2m':
        to_marshal(a[1], a[2] if len(a) > 2 else None)
    elif len(a) >= 2 and a[0] == 'm2lc':
        from_marshal(a[1], a[2] if len(a) > 2 else None)
    elif len(a) >= 2 and a[0] == '-l':
        helix(a[1])
    else:
        print(__doc__)
