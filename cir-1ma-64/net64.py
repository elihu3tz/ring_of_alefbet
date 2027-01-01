#!/usr/bin/env python3
"""net64.py <manifest.json> <repo dir> <older pack> <out dir>: the netlist of cir-1ma/net.py, with 64 as the reverse direction. A simulation.
Owner, 2026-12-31T00:03:36Z: "64 זה הכיוון ההפוך על הכל"
Reverse, from node-adapter/fet/fet.not.mos and els-seven/rerun-4cdc0ddb.txt: NOT(source, drain), so the arc a -> b is turned to b -> a, its ln2 V with it.
So pack(64) != ymlc(63) is a direction, and its arc is no longer open. The cell, the mos and their states are those of net.py as it stands.
Two readings, both ours, of "על הכל":
  turned: the arcs of source 1, the 64, are turned; the two returns stay as in net.py
  return: every arc of the drawing has its reverse beside it, out on 63 and back on 64; the two returns of net.py are left out
Sign: + is along the arrow of the drawing."""
import contextlib, io, sys
from pathlib import Path
N = {"__name__": "net"}
with contextlib.redirect_stdout(io.StringIO()):
    try: exec(compile((Path(sys.argv[2]) / "cir-1ma/net.py").read_text("utf-8"), "net.py", "exec"), N)
    except SystemExit as e: rc = e.code
chnk, solve, chart, state = N["chnk"], N["solve"], N["chart"], N["state"]
if rc: chnk("net", "exit=%d" % rc); sys.exit(rc)
good = True
for name, split in (("chart", False), ("manifest", True)):
    mos, arcs = chart(split); drawn, back = [(a, b) for a, b, _ in arcs[:-2]], arcs[-2:]
    turn = {("root", "pack"), ("root", "torus"), ("pack", "ymlc")}
    cases = {"turned": [((b, a, "T") if (a, b) in turn else (a, b, "T"), (a, b), -1 if (a, b) in turn else 1) for a, b in drawn] + [(x, x[:2], 1) for x in back],
             "return": [((a, b, "T"), (a, b), 1) for a, b in drawn] + [((b, a, "T"), (a, b), -1) for a, b in drawn]}
    for case, L in cases.items():
        for s, tag in ((state, "now"), ("T", "bound")):
            I, ok = solve("%s.%s.%s" % (name, case, tag), dict(mos, state=s), [x for x, _, _ in L], False); good &= ok; got = {}
            for (_, d, sg), i in zip(L, I): got.setdefault(d, []).append((sg, 1000 * i))
            for d, v in got.items():
                f = lambda sg: sum(sg * i for g, i in v if g == sg) + 0.0
                z = lambda x: "%+.6fmA" % (0.0 if abs(x) < 5e-7 else x)
                if case == "return": chnk("arc64", name, case, tag, "%s -> %s" % d, "63: " + z(f(1)), "64: " + z(f(-1)), "sum: " + z(f(1) + f(-1)))
                else: chnk("arc64", name, case, tag, "%s -> %s" % d, z(sum(sg * i for sg, i in v)))
chnk("net64", "exit=%d" % (0 if good else 125)); sys.exit(0 if good else 125)
