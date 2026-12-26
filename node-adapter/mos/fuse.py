#!/usr/bin/env python3
"""The fuse of namespace_status.mos, from the pieces already in the namespace:
  envelope   mount-haskell/mos.py (MOS1), names under .els/ymlc.pack@github.com/elihu3tz.ymlc/ as in mount-links/els.mos
  fuse       observe() of idles-fuses/fuse_machine_tpu.py: identity, size_match, zlib_roundtrip
  record     fuse|identity rows and their NOT pair as in fuse-schema/, forward and reverse as in els/mos-fet
usage: fuse.py make            pack the .mos, write rows.json, fuses.chnk, fuses.not.chnk
       fuse.py check FILE.mos  fuse the received envelope against rows.json; exit 0 closed, 125 open
"""
import contextlib, hashlib, importlib.util, io, json, os, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("REPO_ROOT") or HERE.parents[1])
MOS, MEMBERS = "namespace_status.mos", ["namespace_status.json", "request.json"]

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

mos = load("mos", REPO / "mount-haskell/mos.py")
machine = load("machine", REPO / "idles-fuses/fuse_machine_tpu.py")
mos.PFX = ".els/ymlc.pack@github.com/elihu3tz.ymlc/"

def parts(src, tmp):
    """the envelope and its members, as bytes, in fuse order"""
    with contextlib.redirect_stdout(io.StringIO()) as out:
        mos.unpack(str(src), tmp)
    if "sha1_exit=0|len_exit=0" not in out.getvalue(): raise ValueError("entry 1 differs from its header")
    return [(MOS, Path(src).read_bytes())] + [(n, Path(tmp, n).read_bytes()) for n in MEMBERS]

def pair(rows):
    a = "".join("CHNK|node-adapter|fuse|identity|%s|T|%s\n" % (r["path"], r["blob"]) for r in rows)
    return a, a.replace("|fuse|identity|", "|NOT(fuse)|identity|").replace("|T|", "|F|")

def make():
    mos.pack(str(HERE / MOS), [str(HERE / n) for n in MEMBERS])
    with tempfile.TemporaryDirectory() as t:
        rows = [{"index": i, "path": n, "blob": hashlib.sha1(mos.obj(b)).hexdigest(), "bytes": len(b)}
                for i, (n, b) in enumerate(parts(HERE / MOS, t))]
    (HERE / "rows.json").write_text(json.dumps(rows, indent=1) + "\n")
    a, b = pair(rows)
    (HERE / "fuses.chnk").write_text(a); (HERE / "fuses.not.chnk").write_text(b)

def check(src):
    rows, canon, open_ = json.loads((HERE / "rows.json").read_text()), {}, 0
    with tempfile.TemporaryDirectory() as t:
        got = dict(parts(src, t))
    for way, order in (("forward", rows), ("reverse", rows[::-1])):
        obs = []
        for r in order:
            o = machine.observe(got[r["path"]], r); obs.append({"index": r["index"], "path": r["path"], **o})
            closed = o["fuse"] == "T"; open_ += not closed
            print("CHNK|fuse|%s|%d|%s|%d B|blob %s %s %s" % (way, r["index"], r["path"], o["bytes"], o["actual_blob"][:8], "==" if closed else "!=", r["blob"][:8]))
        canon[way] = hashlib.sha256(json.dumps(sorted(obs, key=lambda o: o["index"]), sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    same = canon["forward"] == canon["reverse"]
    print("CHNK|fuse|canonical|forward %s %s reverse %s" % (canon["forward"][:16], "==" if same else "!=", canon["reverse"][:16]))
    a, b = pair(rows)
    held = (HERE / "fuses.chnk").read_text() == a and (HERE / "fuses.not.chnk").read_text() == b
    print("CHNK|fuse|NOT|rows=%d|NOT(fuses.chnk) %s fuses.not.chnk" % (len(rows), "==" if held else "!="))
    rc = 0 if same and held and not open_ else 125
    print("CHNK|fuse|%s|exit=%d" % (MOS, rc)); return rc

if __name__ == "__main__":
    if sys.argv[1] == "make": make()
    else:
        try: sys.exit(check(sys.argv[2]))
        except (ValueError, OSError, KeyError, AssertionError, mos.zlib.error) as e:
            print("CHNK|fuse|%s|%s|exit=125" % (MOS, type(e).__name__)); sys.exit(125)
