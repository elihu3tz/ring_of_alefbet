#!/usr/bin/env python3
"""403 -> 200 as a mos.fet, namespace @elihu3tz.
  shape     ring-of-ma@9d96b1e .github/workflows/els-union.yml: BETWEEN: fet
            printf '%s\\n' LEFT "fet" RIGHT > mos.fet.mos ; paddling forward / reverse
  envelope  mount-clock/mos.py (MOS1), names under .els/ymlc.pack@github.com/elihu3tz.ymlc/ as in mount-links/els.mos.fet
usage: connect.py make 403.dag.cells | connect.py check 403.dag.cells
"""
import contextlib, hashlib, io, re, sys, tempfile
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import mos
mos.PFX = ".els/ymlc.pack@github.com/elihu3tz.ymlc/"
L, R, F = "403", "200", "403-200.mos.fet"
M = ["403.cells", "fet.cells", "200.cells"]
blob = lambda b: hashlib.sha1(mos.obj(b)).hexdigest()
def source(cells):
    t = Path(cells).read_text()
    g = lambda p: (re.search(p, t, re.M).group(0) + "\n").encode()
    return dict(zip(M, (g(r"^node 263=.*$"), g(r"^edge200 263→200\.1=.*$"), g(r"^node200 200\.1=.*$"))))
def unpack(f, d):
    with contextlib.redirect_stdout(io.StringIO()) as o: mos.unpack(str(f), d)
    if "sha1_exit=0|len_exit=0" not in o.getvalue(): raise ValueError(f)
    return {p.name: p.read_bytes() for p in Path(d).iterdir()}
def make(cells):
    s = source(cells)
    with tempfile.TemporaryDirectory() as d:
        for n, b in s.items(): Path(d, n).write_bytes(b)
        mos.pack(str(H / "403.mos"), [f"{d}/403.cells"]); mos.pack(str(H / "200.mos"), [f"{d}/200.cells"])
        mos.pack(str(H / F), [f"{d}/{n}" for n in M])
    l, r = (blob((H / f"{x}.mos").read_bytes()) for x in (L, R))
    (H / "mos.fet.mos").write_text(f"{l}\nfet\n{r}\n")
    (H / "forward").write_text(f"{L}\nmos\nfet\nmos\n{R}\n"); (H / "reverse").write_text(f"{R}\nmos\nfet\nmos\n{L}\n")
def check(cells):
    s, bad = source(cells), 0
    def eq(tag, a, b):
        nonlocal bad
        for h in ("md5", "sha256"):
            x, y = (hashlib.new(h, v).hexdigest() for v in (a, b)); bad += x != y
            print(f"CHNK|{tag}|{'sha2' if h == 'sha256' else h}|{x} {'==' if x == y else '!='} {y}")
    with tempfile.TemporaryDirectory() as d: got = unpack(H / F, d)
    for way, o in (("forward", M), ("reverse", M[::-1])):
        for n in o: eq(f"mos.fet|{way}|{n}", s[n], got[n])
    for x in (L, R):
        with tempfile.TemporaryDirectory() as d: eq(f"mos|{x}.mos", s[f"{x}.cells"], unpack(H / f"{x}.mos", d)[f"{x}.cells"])
    want = "\n".join([blob((H / "403.mos").read_bytes()), "fet", blob((H / "200.mos").read_bytes())]) + "\n"
    eq("mos.fet.mos", want.encode(), (H / "mos.fet.mos").read_bytes())
    eq("paddling|reverse(reverse)", (H / "forward").read_bytes(), ("\n".join((H / "reverse").read_text().split()[::-1]) + "\n").encode())
    print(f"CHNK|mos.fet|{F}|exit={125 if bad else 0}"); return 125 if bad else 0
if __name__ == "__main__": sys.exit(make(sys.argv[2]) if sys.argv[1] == "make" else check(sys.argv[2]))
