#!/usr/bin/env python3
"""One idle station -> its own rows of the owner's fuse machine (unchanged file beside this one).
Usage: station.py <station> --repo DIR | --blobs DIR  [--backend tpu|cpu]
Exit: 0 all T, 2 otherwise. The TPU backend is strict: no TPU -> STOP, never cpu."""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fuse_machine_tpu as m
from rows import ROWS, STATIONS

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("station")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--repo", type=Path); g.add_argument("--blobs", type=Path)
    ap.add_argument("--backend", choices=("tpu", "cpu"), default="tpu")
    a = ap.parse_args()
    m.check_manifest()
    rows = [r for r in ROWS if r["station"] == a.station]
    if not rows and a.station in STATIONS:
        m.chnk("idle", a.station, "fuses=none", "carried", "U"); return 2
    if not rows:
        m.fail("no fuse rows for station " + a.station)
    states = []
    for r in rows:
        try:
            p = m.input_path(a.blobs or a.repo, r["blob"] if a.blobs else r["path"])
            o = m.observe(p.read_bytes(), r)["fuse"]
        except OSError:
            o = "U"
        states.append("FTU".index(o))
        m.chnk("idle", a.station, "fuse=%d" % r["index"], r["path"], r["blob"][:12], o)
    failed = [t for t, good in m.map_cases() if not good]
    src = [list(m.GATES) for _ in failed]
    dst = [[t[g] for g in m.GATES] for t in failed]
    f, b, n, back, tri, tb = m.execute_tensor(a.backend, src, dst, states)
    if f.tolist() != dst or b.tolist() != src or back.tolist() != states:
        m.fail("round trip")
    m.chnk("idle", a.station, "NOT", "".join("FTU"[x] for x in n), "back", "".join("FTU"[x] for x in back), "T")
    return 0 if all(s == m.T for s in states) else 2

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ImportError, OSError, ValueError) as e:
        m.chnk("STOP", type(e).__name__, str(e).replace("\n", " ")[:200]); sys.exit(2)
