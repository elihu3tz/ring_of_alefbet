#!/usr/bin/env python3
"""dumps.py: the CHNK|mos-tpu lines of a run in a .clipy, by json.dumps, and back. Owner, 2026-12-30: "שיקרא לבד שורות מהnamespace דרך clipy בdumps"
dumps.py pack <clipy> (<from> <file>)...         <file>: the lines as printed, or a notebook (.ipynb) whose outputs hold them
dumps.py read <clipy>                            the lines, then md5 and sha2 of each run, stored == counted. Exit 0: all ==, 125: a !=.
dumps.py wrap <clipy> <ymlc>                     the .clipy in the ymlc envelope: every line as it was printed, so it reads as it is
dumps.py envelope <ymlc> <clipy>                 the envelope read back (PyYAML): writing, root, env, ident, source, then its body against the .clipy
Envelope: the form of gate/pair-switch.ymlc. Owner, 2026-12-30: "לnamespace עם שורש $elihu3tz וסביבת $els אבל על גבי המעטפת ואז זה קריא"
Schema ring-of-ma/clipy/1, as in mount-clock/clock.py and els-model/els.py. runs is append only, the newest is last; a <from> that is there is not written again.
Append only, the owner, 2026-12-30: "רק append only על $els $elihu3tz". An envelope that is there is added to, never written again: each new
run brings a source of its own, the sha256 of the .clipy that holds it. The SOURCE at the head stays as it was, of the .clipy before that.
Left out: the |core| lines, one for each mos and with no exit of their own; they stay in the log of the run."""
import hashlib, json, os, sys
P = "CHNK|mos-tpu|"
sys.stdout.reconfigure(encoding="utf-8", newline="\n")
h = lambda ls: tuple(hashlib.new(n, "".join(l + "\n" for l in ls).encode()).hexdigest() for n in ("md5", "sha256"))

def lines(path):
    t = open(path, encoding="utf-8").read()
    if path.endswith(".ipynb"):   # the outputs only: the marker stands in the source of the cell too
        t = "".join("".join(o.get("text", [])) for c in json.loads(t)["cells"] for o in c.get("outputs", []) if o.get("output_type") == "stream")
    return [l for l in t.splitlines() if l.startswith(P) and not l.startswith(P + "core|")]

def pack(out, *a):
    c = {"schema": "ring-of-ma/clipy/1", "version": "0.1.0", "source": "els-mos-tpu", "target": ["@elihu3tz"], "state": "PROPOSED",
         "root": "$elihu3tz", "environment": "$els", "view": {"format": "clipy JSON UTF-8", "fields": ["runs"]}, "actual_access_changes": False, "runs": []}
    if os.path.exists(out) and os.path.getsize(out): c.update(json.load(open(out, encoding="utf-8")))
    for src, f in zip(a[::2], a[1::2]):
        ls = lines(f); m, s = h(ls)
        if ls and src not in [x["from"] for x in c["runs"]]: c["runs"].append({"from": src, "md5": m, "sha2": s, "chnk": ls})
        else: print("CHNK|dumps|%s|lines=%d|kept as it was" % (src, len(ls)))
    open(out, "w", encoding="utf-8", newline="\n").write(json.dumps(c, ensure_ascii=False, indent=1) + "\n")

def read(path):
    c = json.load(open(path, encoding="utf-8")); rc = 0
    for r in c["runs"]:
        got = h(r["chnk"]); print("\n".join(r["chnk"]))
        for n, a, b in (("md5", r["md5"], got[0]), ("sha2", r["sha2"], got[1])):
            print("CHNK|dumps|%s|lines=%d|%s %s%s%s" % (r["from"], len(r["chnk"]), n, a[:8], "==" if a == b else "!=", b[:8])); rc = rc if a == b else 125
    return rc

def add(raw, c, out):
    t = open(out, encoding="utf-8").read(); end = "\n.END: YMLC\n"; assert t.endswith(end)
    j = lambda v: json.dumps(v, ensure_ascii=False); o = []
    for r in c["runs"]:
        if "  - from: " + j(r["from"]) + "\n" in t: continue
        o += ["  - from: " + j(r["from"]), "    source: {file: dumps/mos-tpu.clipy, sha256: %s}" % j(hashlib.sha256(raw).hexdigest())]
        o += ["    %s: %s" % (n, j(r[n])) for n in ("md5", "sha2")] + ["    chnk: |"] + ["      " + l for l in r["chnk"]]
    open(out, "w", encoding="utf-8", newline="\n").write(t[:-len(end)] + "".join(l + "\n" for l in o) + end)

def wrap(path, out):
    raw = open(path, "rb").read(); c = json.loads(raw); j = lambda v: json.dumps(v, ensure_ascii=False)
    if os.path.exists(out) and os.path.getsize(out): return add(raw, c, out)
    o = [".WRITING: YMLC", "", "ARCH: UINT8", "", "ROOT: " + j(c["root"]), "", "ENV: " + j(c["environment"]), "", "IDENT:", '  domain: "positive integer"', "  value: 8", "",
         "SOURCE: {file: dumps/%s, sha256: %s}" % (os.path.basename(path), j(hashlib.sha256(raw).hexdigest())), ""]
    o += ["%s: %s" % (k, j(v)) for k, v in c.items() if k != "runs"] + ["", "runs:"]
    for r in c["runs"]: o += ["  - from: " + j(r["from"])] + ["    %s: %s" % (n, j(r[n])) for n in ("md5", "sha2")] + ["    chnk: |"] + ["      " + l for l in r["chnk"]]
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(o + ["", ".END: YMLC", ""]))

def envelope(path, clipy):
    import yaml
    y = yaml.safe_load(open(path, encoding="utf-8")); raw = open(clipy, "rb").read(); c = json.loads(raw)
    head = {k: y.pop(k, None) for k in (".WRITING", "ARCH", "ROOT", "ENV", "IDENT", "SOURCE", ".END")}
    for r in y["runs"]: r["chnk"] = r["chnk"].splitlines()
    for r in y["runs"]: head["SOURCE"] = r.pop("source", head["SOURCE"])   # the newest run says which .clipy
    a, b = (json.dumps(d, sort_keys=True, ensure_ascii=False).encode() for d in (y, c)); eq = lambda p, q: "==" if p == q else "!="
    said = [("writing", eq((head[".WRITING"], head["ARCH"], head[".END"]), ("YMLC", "UINT8", "YMLC"))), ("root", eq(head["ROOT"], os.environ.get("ROOT"))),
            ("env", eq(head["ENV"], "$" + os.environ.get("ENV", "")[1:])), ("ident=8", eq((head["IDENT"] or {}).get("value"), 8)),   # the shell writes .els, the owner $els
            ("source", eq((head["SOURCE"] or {}).get("sha256"), hashlib.sha256(raw).hexdigest())),
            ("md5", eq(hashlib.md5(a).digest(), hashlib.md5(b).digest())), ("sha2", eq(hashlib.sha256(a).digest(), hashlib.sha256(b).digest()))]
    rc = 0 if all(v == "==" for _, v in said) else 125
    print("CHNK|envelope|%s|" % os.path.basename(path) + "|".join(n + v for n, v in said) + "|exit=%d" % rc); return rc

if __name__ == "__main__":
    if len(sys.argv) > 4 and sys.argv[1] == "pack" and len(sys.argv) % 2 == 1: sys.exit(pack(*sys.argv[2:]))
    if len(sys.argv) == 3 and sys.argv[1] == "read": sys.exit(read(sys.argv[2]))
    if len(sys.argv) == 4 and sys.argv[1] in ("wrap", "envelope"): sys.exit({"wrap": wrap, "envelope": envelope}[sys.argv[1]](*sys.argv[2:]))
    sys.exit(__doc__)
