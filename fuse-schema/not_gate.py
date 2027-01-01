# NOT gate over fuse records. Table = knot() in ymlc/sch_k3.R and handshake/chnk-handshake.mlc.
#   make TREE.json  build fuses.chnk (T: run 51503849497) and fuses.not.chnk
#   check           recompute NOT from fuses.chnk and compare with fuses.not.chnk
import json, pathlib, re, sys
KNOT = {"T": "F", "F": "T", "U": "U"}
HERE = pathlib.Path(__file__).resolve().parent
A, B = HERE / "fuses.chnk", HERE / "fuses.not.chnk"

def invert(text):
    out = []
    for line in text.splitlines():
        c, agent, scope, kind, key, tri, value = line.split("|", 6)
        out.append("|".join([c, agent, f"NOT({scope})", kind, key, KNOT[tri], value]))
    return "\n".join(out) + "\n"

if sys.argv[1] == "make":
    tree = json.load(open(sys.argv[2], encoding="utf-8"))
    assert not tree["truncated"], "tree truncated"
    rows = sorted((e["path"], e["sha"]) for e in tree["tree"] if e["type"] == "blob"
                  and re.search(r"fet.*mos|mos.*fet|\.mos$", e["path"], re.I))
    assert len(rows) == 56 and len({s for _, s in rows}) == 8, "inventory differs"
    assert not any("|" in p for p, _ in rows)
    text = "".join(f"CHNK|mos-fet|fuse|identity|{p}|T|{s}\n" for p, s in rows)
    A.write_text(text, encoding="utf-8"); B.write_text(invert(text), encoding="utf-8")
else:
    a, b = A.read_text(encoding="utf-8"), B.read_text(encoding="utf-8")
    n = {k: sum(l.split("|")[5] == k for l in b.splitlines()) for k in "TFU"}
    ok = invert(a) == b
    print(f"CHNK|fuse|NOT|rows={len(b.splitlines())}|T={n['T']}|F={n['F']}|U={n['U']}|{'T' if ok else 'F'}")
    sys.exit(0 if ok else 125)
