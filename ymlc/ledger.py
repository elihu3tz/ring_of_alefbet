#!/usr/bin/env python3
"""Runs ledger/ by its own .gitignore + .githistory + sparse pack header.
Every entry is run; each gets T (ran, held), F (ran, failed) or U (cannot be decided here).
Writes run.yml, copies the ledger files into out/ran or out/failed, writes cache.yml.
Read-only on the repository."""
import sys, os, re, io, tarfile, subprocess, hashlib, shutil, yaml
L, OUT = sys.argv[1], sys.argv[2]
os.makedirs(f"{OUT}/ran", exist_ok=True); os.makedirs(f"{OUT}/failed", exist_ok=True)
ex = lambda p: os.path.lexists(os.path.join(L, p))
def ignored(p):
    return subprocess.run(["git", "check-ignore", "-q", "--no-index", os.path.join(L, p)]).returncode == 0
R = []
def rec(src, gate, path, expect, result, why):
    R.append({"source": src, "gate": gate, "path": path, "expect": expect, "result": result, "why": why})
gi = open(f"{L}/.gitignore").read()
# 1. NAND list: bit pair, second bit = present in the ledger
for bits, path in re.findall(r"^#\s+(0[01])\s+(\S.*?)\s*$", gi, re.M):
    want = bits[1] == "1"; have = ex(path)
    rec(".gitignore", "NAND", path, bits, "T" if want == have else "F",
        f"expected {'present' if want else 'absent'}, {'present' if have else 'absent'}")
# 2. .githistory lines GATE|PAIR|MODE|PATH ; PAIR = (gitignore-rule, in-repository)
for line in open(f"{L}/.githistory"):
    m = re.match(r"^(NAND|XOR)\|([01]{2})\|(\w+)\|(.+)$", line.strip())
    if not m: continue
    g, pair, mode, path = m.groups()
    rule, have = ignored(path), ex(path)
    got = f"{int(rule)}{int(have)}"
    rec(".githistory", g, path, pair, "T" if got == pair else "F", f"{mode}: rule={int(rule)} present={int(have)}")
# 3. sparse pack inside the tar: logical size and holes
with tarfile.open(f"{L}/SCH-LEDGER.gitlink.sparse.tar.gz") as t:
    m = t.getmember("SCH-LEDGER.gitlink.sparse.pack"); d = t.extractfile(m).read()
hdr = yaml.safe_load(d[:d.index(b"\n...\n") + 5].decode())
lay = hdr["layout"]
rec("sparse.pack", "SIZE", "SCH-LEDGER.gitlink.sparse.pack", lay["logical_size"], "T" if len(d) == lay["logical_size"] else "F", f"size {len(d)}")
for s in lay["slots"] + [dict(name="unassigned_hole", **lay["unassigned_hole"])]:
    seg = d[s["offset"]:s["offset"] + s["logical_size"]]
    hole = len(seg) == s["logical_size"] and not any(seg)
    rec("sparse.pack", "HOLE", s["name"], s["logical_size"], "T" if hole else "F", "payload absent, logical size kept" if hole else "not a hole")
# 4. the git graph is user reported; no repository holds those commits here
for c in hdr["git_graph"]["commits"]:
    rec("sparse.pack", "GRAPH", c["name"], c["oid_prefix"], "U", "evidence USER_REPORTED, not in this repository")
for g in ("NOT",):
    rec(".githistory", g, "-", "2 repos", "U", "no second repository connected")
# files: ran/ for T, failed/ for F (a present file is copied, an absent one gets a .fail.yml)
for r in R:
    if r["result"] == "U": continue
    dst = f"{OUT}/{'ran' if r['result'] == 'T' else 'failed'}"
    p = os.path.join(L, r["path"])
    if r["source"] != "sparse.pack" and os.path.isfile(p):
        shutil.copy2(p, os.path.join(dst, os.path.basename(r["path"])))
    elif r["result"] == "F":
        open(os.path.join(dst, r["path"].replace("/", "__") + ".fail.yml"), "w").write(yaml.safe_dump(r, sort_keys=False, allow_unicode=True))
cnt = {k: sum(r["result"] == k for r in R) for k in "TFU"}
h = hashlib.sha256()
for f in sorted(os.listdir(L)): h.update(f.encode() + open(os.path.join(L, f), "rb").read())
key = f"ymlc-ledger-{h.hexdigest()[:16]}"
yaml.safe_dump({".WRITING": "YMLC", "RUN": cnt, "VERDICT": "F" if cnt["F"] else ("U" if cnt["U"] else "T"),
                "ENTRIES": R, "GIT_WRITE": "F", "EXECUTION": "READ_ONLY", ".END": "YMLC"},
               open(f"{OUT}/run.yml", "w"), sort_keys=False, allow_unicode=True, width=140)
yaml.safe_dump({"cache": {"key": key, "restore-keys": ["ymlc-ledger-"], "path": ["out/"],
                          "inputs": sorted(os.listdir(L)),
                          "entries": {"ran": sorted(os.listdir(f"{OUT}/ran")), "failed": sorted(os.listdir(f"{OUT}/failed"))},
                          "counts": cnt}},
               open(f"{OUT}/cache.yml", "w"), sort_keys=False, allow_unicode=True)
open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a").write(f"key={key}\n")
print("LEDGER", cnt, "key", key)
for r in R: print(r["result"], r["gate"], r["path"], "|", r["why"])
