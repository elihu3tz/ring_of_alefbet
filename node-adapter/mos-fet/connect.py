#!/usr/bin/env python3
"""Node.jl <-> Node.js as a mos.fet, namespace @elihu3tz. Owner, 2026-12-29 13:36Z: "חבר Node.jl לNose.js בmos fet"; Nose.js has 0 hits here, read as Node.js.
Owner, 13:38Z: "אסור בייט לבייט אלא רק שימור  snipets verbatim": the members are snippets, kept verbatim, and the check looks for each one in its source.
  LEFT      Node.jl  = snippets of scripts/Node.jl of ma/main
  RIGHT     Node.js  = snippets of node-adapter/node_adapter.mjs
  shape     as graph-403/mos-fet: LEFT.mos / fet / RIGHT.mos ; paddling forward / reverse
  envelope  mount-haskell/mos.py (MOS1), names under .els/ymlc.pack@github.com/elihu3tz.ymlc/ as in mount-links/els.mos.fet
usage: connect.py make | connect.py check <Node.jl>
"""
import contextlib, hashlib, io, sys, tempfile
sys.dont_write_bytecode = True
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "mount-haskell")); import mos
mos.PFX = ".els/ymlc.pack@github.com/elihu3tz.ymlc/"
L, R, F = "Node.jl", "Node.js", "Node.jl-Node.js.mos.fet"
M = ["Node.jl.snippets", "fet.cells", "Node.js.snippets"]
SNIPPETS = {
    M[0]: ['''    println("NODE | embedded R ", rcopy(String, reval("as.character(getRversion())")))''',
           '''ARGS[1]=="r-smoke" ? r_runtime_init() : ARGS[1]=="integrity" ? integrity() : ARGS[1]=="party" ? party() : error("unknown mode")'''],
    M[1]: [f"fet|{L}|{R}|GET http://127.0.0.1:8762/els_status", f"fet|{R}|{L}|julia scripts/Node.jl r-smoke"],
    M[2]: ['''    if (req.url === JUNCTION || req.url === "/els_status") return json(200, status(req.socket.localPort));''',
           '''    if (req.url === "/root") return send(200, "text/plain; charset=utf-8", root.lines.join("\\n") + "\\n");'''],
}
def unpack(f):
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
        mos.unpack(str(f), d); return {p.name: p.read_text("utf-8").splitlines() for p in Path(d).iterdir()}
def make():
    with tempfile.TemporaryDirectory() as d:
        for n, s in SNIPPETS.items(): Path(d, n).write_text("\n".join(s) + "\n", "utf-8")
        for x, n in ((L, M[0]), (R, M[2])): mos.pack(str(H / f"{x}.mos"), [f"{d}/{n}"])
        mos.pack(str(H / F), [f"{d}/{n}" for n in M])
    l, r = (hashlib.sha1(mos.obj((H / f"{x}.mos").read_bytes())).hexdigest() for x in (L, R))
    (H / "mos.fet.mos").write_text(f"{l}\nfet\n{r}\n")
    (H / "forward").write_text(f"{L}\nmos\nfet\nmos\n{R}\n"); (H / "reverse").write_text(f"{R}\nmos\nfet\nmos\n{L}\n")
def check(jl):
    src = {M[0]: Path(jl), M[1]: H / "link.mjs", M[2]: H.parent / "node_adapter.mjs"}
    text, bad = {n: p.read_text("utf-8").splitlines() for n, p in src.items()}, 0
    def snip(tag, n, lines):
        nonlocal bad
        for s in lines:
            ok = any(s in t for t in text[n]); bad += not ok
            print(f"CHNK|{tag}|{src[n].name}|verbatim {'==' if ok else '!='}|{s.strip()}")
        bad += not lines
    got = unpack(H / F)
    for way, o in (("forward", M), ("reverse", M[::-1])):
        for n in o: snip(f"mos.fet|{way}", n, got[n] if way == "forward" else got[n][::-1])
    for x, n in ((L, M[0]), (R, M[2])): snip(f"mos|{x}.mos", n, unpack(H / f"{x}.mos")[n])
    print(f"CHNK|mos.fet|{F}|exit={125 if bad else 0}"); return 125 if bad else 0
if __name__ == "__main__": sys.exit(make() if sys.argv[1] == "make" else check(sys.argv[2]))
