#!/usr/bin/env python3
"""net.py <manifest.json> <repo dir> <older pack> <out dir>: 1 mA over the chart of the two sources, as a netlist. A simulation.
Owner, 2026-12-30T23:39:26Z: "כעת נסה להעביר זרם 1 mA לפי" + his flowchart; 23:42:31Z: "הזרם גם כאן" + manifest.json (here without its els_env_id line).
His cell, from plumbing/plumb.py cir(): an arc = ln2 V and two branches (pi, 2pi), on each two fets, one per end; a gate is 5 V only where that mos verified (exit 0 = T, 125 = F, 2 = U).
Read, not written by hand: the stages from els-seven/rerun-4cdc0ddb.txt, S3 and T3 from a run of poincare-torus/check.py, the packs by plumb.gate().
Ours: a group of the chart is one mos; the two returns, which the chart does not draw:
  pipeline: last stage -> adapter, by the line "links|PAIR|mos.fet.mos|bridge--adapter" of that log
  root: state -> root, by the line "external_binding, els.server_uri on the root|U" of that log"""
import hashlib, json, math, os, re, subprocess, sys
from pathlib import Path
man, repo, old, out = json.loads(Path(sys.argv[1]).read_text("utf-8")), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
sys.path.insert(0, str(repo / "plumbing")); import plumb
chnk, LN2, RON = plumb.chnk, math.log(2), 0.025
K3 = {0: "T", 125: "F", 2: "U"}; EX = {k: "exit=%d" % v for k, v in plumb.EXIT.items()}
log = (repo / "els-seven/rerun-4cdc0ddb.txt").read_text("utf-8").splitlines()
s1, s2 = man["sources"]["source_1"], man["sources"]["source_2"]; diff = man["ymlc_pack_diff"]
def said(prefix):
    """the state that the log communicated: exit=N, or a == b, or U"""
    l = [x for x in log if x.startswith("CHNK|" + prefix)]
    if not l: return "U"
    l = l[-1]; m = re.search(r"exit=(\d+)$", l)
    if m: return K3.get(int(m[1]), "F")
    if l.endswith("|U == U") or "NOT_BOUND" in l: return "U"
    m = re.search(r"\|([^|]*) == ([^|]*)$", l); return "T" if m and m[1] == m[2] else "F"
# the two packs: each against its own identity, and one against the other's
def pack(b, sha): return plumb.gate(b, plumb.oid(b), sha, "git")
P1, P2 = (repo / "idles-fuses/ymlc.pack").read_bytes(), old.read_bytes()
own1, own2 = (plumb.gate(b, "-", s, "shell")[1] for b, s in ((P1, diff["sha256"]["source_1"]), (P2, diff["sha256"]["source_2"])))
cross = plumb.gate(P1, "-", diff["sha256"]["source_2"], "shell")[1]
chnk("pack", "source_1", "own identity", own1); chnk("pack", "source_2", "own identity", own2); chnk("pack", "source_1 against source_2", cross)
assert (cross == "T") == diff["match"]
torus = subprocess.run([sys.executable, "-I", str(repo / "poincare-torus/check.py")], capture_output=True, text=True)
cond = {m[1]: K3[int(m[2])] for m in re.finditer(r"conditions\|(\w+)\|.*\|(\d+)$", torus.stdout, re.M)}
chnk("poincare", "S3", cond["S3"]); chnk("poincare", "T3", cond["T3"])
line = {"fuse": "fuse|namespace_status.mos|exit="}
stage = {s: said(line.get(s, s + "|environment=")) for s in s2["local_pipeline"]["stages"]}
for s, k in stage.items(): chnk("stage", s, k)
back = said("links|PAIR|mos.fet.mos|bridge--adapter"); state = said("links|bridge|external_binding, els.server_uri on the root")
assert {s2["state_markers"][k] for k in ("external_binding", "els_server_uri", "els_uuid")} == {state}
chnk("return", "pipeline", "bridge--adapter", back); chnk("return", "root", "external_binding", state)

def chart(split):
    """mos and arcs. split: the manifest has fet and fet.not as two stages, the flowchart as one."""
    st = list(stage) if split else [s for s in stage if s != "fet.not"]
    mos = {"root": K3[s1["environment"]["exit"]], "pack": own1, "torus": K3[torus.returncode], "ymlc": own2, "bin": own2, **{s: stage[s] for s in st}, "state": state}
    if not split: mos["fet"] = plumb.k3all([stage["fet"], stage["fet.not"]])
    arcs = [("root", "pack", "T"), ("root", "torus", "T"), ("pack", "ymlc", cross), ("ymlc", "bin", "T"), ("ymlc", st[0], "T"),
            *((a, b, "T") for a, b in zip(st, st[1:])), (st[-1], "state", "T"), (st[-1], st[0], back), ("state", "root", "T")]
    return mos, arcs
def netlist(name, mos, arcs):
    node = {m: "0" if m == "root" else "m%d" % i for i, m in enumerate(mos)}
    v = nodal(mos, arcs)[0]; hint = [(node[m], x) for m, x in v.items() if m != "root"]     # where ngspice starts from; it still solves the point itself
    L = ["* %s: %d mos, %d arcs" % (name, len(mos), len(arcs)), ".param vbit=%.15g rbit=%.15g" % (LN2, 1000 * LN2 - RON), ".options reltol=1e-6 abstol=1e-13 vntol=1e-9 gmin=1e-13", ".model fet nmos (level=1 vto=1 kp=10)"]
    prt = []
    for k, (a, b, e) in enumerate(arcs):
        L += ["* arc %d: %s -> %s" % (k, a, b), "VE%d e%d %s dc {vbit}" % (k, k, node[a])]
        for br, (g1, g2) in (("p", (a, b)), ("q", (b, a))):
            t = "%s%d" % (br, k); g = [5 * (mos[g] == "T" and e == "T") for g in (g1, g2)]
            L += ["V%s e%d %sa dc 0" % (t, k, t), "R%s1 %sa %sb {rbit}" % (t, t, t), "M%s1 %sb %sg1 %sc %sc fet w=1 l=1" % (t, t, t, t, t), "VG%s1 %sg1 %sc dc %d" % (t, t, t, g[0]),
                  "R%s2 %sc %sd {rbit}" % (t, t, t), "M%s2 %sd %sg2 %s %s fet w=1 l=1" % (t, t, t, node[b], node[b]), "VG%s2 %sg2 %s dc %d" % (t, t, node[b], g[1])]
            prt.append("v%s#branch" % t); top, low = v[a] + LN2, v[b]; mid = (top + low) / 2 if g[0] and g[1] else top if g[0] else low
            hint += [(t + "a", top), (t + "b", mid if g[0] else top), (t + "c", mid), (t + "d", low if g[1] else mid), (t + "g1", mid + g[0]), (t + "g2", low + g[1])]
    for m, n in node.items():
        if n != "0": L.append("RL%s %s 0 1e12" % (n, n))     # keeps a dead end solvable, as gmin does in kirchhoff.R
    L += [".nodeset v(%s)=%.15g" % h for h in hint]
    f = out / (name + ".cir"); o = out / (name + ".out"); o.unlink(missing_ok=True)
    f.write_text("\n".join(L + [".control", "set numdgt=12", "op"] + ["print %s >> %s" % (p, o.name) for p in prt] + ["quit 0", ".endc", ".end"]) + "\n")
    subprocess.run(["ngspice", "-b", f.name], cwd=out, capture_output=True)
    v = [float(l.split("=")[1]) for l in o.read_text().splitlines() if "#branch" in l]
    if len(v) != 2 * len(arcs): sys.exit(2)
    return [v[2 * k] + v[2 * k + 1] for k in range(len(arcs))]
def nodal(mos, arcs):
    """the second solver: nodal analysis, a conducting fet = its on-resistance"""
    ix = {m: i for i, m in enumerate(x for x in mos if x != "root")}; n = len(ix); G = 1 / (1000 * LN2)
    M = [[1e-12 * (i == j) for j in range(n)] + [0.0] for i in range(n)]; on = [mos[a] == mos[b] == e == "T" for a, b, e in arcs]
    for (a, b, _), c in zip(arcs, on):
        if not c: continue
        for x, y, s in ((a, b, -1), (b, a, 1)):
            if x in ix:
                M[ix[x]][ix[x]] += G; M[ix[x]][n] += s * G * LN2
                if y in ix: M[ix[x]][ix[y]] -= G
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c])); M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c]:
                f = M[r][c] / M[c][c]; M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    v = {m: M[i][n] / M[i][i] for m, i in ix.items()}; v["root"] = 0.0
    return v, [G * (v[a] + LN2 - v[b]) if c else 0.0 for (a, b, _), c in zip(arcs, on)]
def solve(name, mos, arcs, show):
    I, J = netlist(name, mos, arcs), nodal(mos, arcs)[1]
    kcl = max(abs(sum(i for i, (a, b, _) in zip(I, arcs) if b == m) - sum(i for i, (a, b, _) in zip(I, arcs) if a == m)) for m in mos)
    same = max(abs(x - y) for x, y in zip(I, J)); ok = kcl < 1e-9 and same < 1e-9
    for (a, b, e), i in zip(arcs, I):
        if show: chnk("arc", name, "%s -> %s" % (a, b), "I=%.6fmA" % (1000 * abs(i)), "fets off: " + ",".join(["%s %s" % (m, EX[mos[m]]) for m in (a, b) if mos[m] != "T"] + ["the arc " + EX[e]] * (e != "T")) if (mos[a], mos[b], e) != ("T", "T", "T") else "fets on" if abs(i) > 1e-7 else "fets on, no way back")
    chnk("residue", name, "current_law=%.1e A" % kcl, "ngspice-nodal=%.1e A" % same)
    chnk("cir", name, "Kirchhoff,ngspice==nodal", "T" if ok else "F"); return I, ok
good = True; tab = {}
for name, split in (("chart", False), ("manifest", True)):
    mos, arcs = chart(split); n = len(arcs)
    drawn, ok = solve(name + ".drawn", mos, arcs[:-2], False); good &= ok
    chnk("case", name, "as drawn, no return", "arcs=%d" % (n - 2), "max=%.6fmA" % (1000 * max(map(abs, drawn))))
    for case, e, s in (("now", cross, state), ("one version", "T", state), ("bound", cross, "T"), ("one version, bound", "T", "T")):
        m2 = dict(mos, state=s); a2 = [(a, b, e if (a, b) == ("pack", "ymlc") else x) for a, b, x in arcs]
        I, ok = solve(name + "." + case.replace(", ", ".").replace(" ", "-"), m2, a2, case == "now"); good &= ok; g = lambda x, y: 1000 * abs(I[[z[:2] for z in arcs].index((x, y))])
        chnk("case", name, case, "source 1 -> source 2: %.6fmA" % g("pack", "ymlc"), "inside the pipeline: %.6fmA" % g("adapter", "fuse"), "back to the root: %.6fmA" % g("state", "root"))
    tab[name] = dict(mos=mos, arcs=arcs)
# the rings, for plumb.py cir and kirchhoff.R as they stand: only the mos and their states are handed over
mos, arcs = chart(True); path = ["root", "pack", "ymlc", *stage, "state"]
rings = {"pipeline": [stage[s] for s in stage], "whole.now": [mos[m] for m in path], "whole.bound": ["T" if m == "state" else mos[m] for m in path],
         "S3": ["T", cond["S3"]], "T3": ["T", cond["T3"]]}
for r, st in rings.items():
    d = out / "rings" / r; (d / "env").mkdir(parents=True, exist_ok=True)
    (d / "env/manifest.json").write_text(json.dumps({"mos": [{"i": i} for i in range(len(st))]})); (d / "gates.els.json").write_text(json.dumps([{"i": i, "k3": k} for i, k in enumerate(st)]))
sys.exit(0 if good else 125)
