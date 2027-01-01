#!/usr/bin/env python3
"""plumb.py: hourly plumbing, by git objects only. Writes nothing to any repository.
  init      grep every fuse and mos on every ref, choose build | main, pack the mos into the envelope ymlc.pack
  open      (inner) open the envelope into $ELS/mos
  gates     each mos against its identity: git gate (blob sha1), or shell gate (sha1 broken, completed by sha256)
  cir       write the ring of the mos as a .cir netlist; every fet gate is the state measured by `gates`
  indicate  the residue of the run: gitignore | githistory by ledger/.gitignore and ymlc/spec.ymlc, and its gate
  shell     run the steps of plumbing.yml in the git bare directory
Exit: 0 = T, 125 = F, 2 = U."""
import argparse, hashlib, json, math, os, re, subprocess, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
MOS = re.compile(r"(^|[/.])(mos|fet\.mos)(\.|$)")
FUSE = re.compile(r"fuse|(^|[/.])(mos|fet)(\.|$)")
PRIVATE = "foldo1"                              # never listed, read or printed here
EXIT = {"T": 0, "F": 125, "U": 2}
NOT = {"T": "F", "F": "T", "U": "U"}

def chnk(*a):
    """The last field is the exit that is communicated, never a letter."""
    a = [str(x) for x in a]
    if a[-1] in EXIT: a[-1] = "exit=%d" % EXIT[a[-1]]
    print("CHNK|" + "|".join(a), flush=True)
def k3all(xs):
    xs = list(xs)
    return "F" if "F" in xs else "U" if "U" in xs or not xs else "T"
def git(bare, *a, data=None):
    return subprocess.run(["git", "-C", str(bare), *a], input=data, stdout=subprocess.PIPE, check=True).stdout
def oid(b): return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
def env(k): return Path(os.environ[k])
def plan(): return yaml.safe_load((HERE / "plumbing.yml").read_text("utf-8"))

def listing(bare, private=True):
    """(path, blob) -> refs, over the tip of every branch."""
    seen, trees = {}, {}
    refs = git(bare, "for-each-ref", "--format=%(refname) %(objectname)^{tree}", "refs/heads").decode().splitlines()
    for line in refs:
        ref, rev = line.rsplit(" ", 1)
        if private and PRIVATE in ref: continue
        trees.setdefault(git(bare, "rev-parse", rev).decode().strip(), []).append(ref)
    for tree, rs in trees.items():
        for row in git(bare, "ls-tree", "-r", "-z", tree).decode("utf-8", "surrogateescape").split("\0"):
            if not row: continue
            meta, path = row.split("\t", 1); mode, typ, h = meta.split()
            if typ == "blob" and mode != "120000" and not (private and PRIVATE in path):
                seen.setdefault((path, h), []).extend(rs)
    return seen, sum(map(len, trees.values()))

def fetch(bare, oids):
    """Bring the wanted blobs into a blobless bare clone in one request."""
    if git(bare, "config", "--default", "", "--get", "remote.origin.promisor").strip():
        subprocess.run(["git", "-C", str(bare), "-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "--recurse-submodules=no", "--no-tags", "--no-write-fetch-head", "--refmap=",
                        "--filter=blob:none", "--stdin", "origin"], input="\n".join(oids).encode(), check=True)

def init(a):
    bare, out = Path(a.bare), Path(a.out); out.mkdir(parents=True, exist_ok=True)
    seen, nrefs = listing(bare, not a.own)
    fuses = {k for k in seen if FUSE.search(k[0])}
    mos = {}
    for path, h in sorted(k for k in fuses if MOS.search(k[0]) and not k[0].endswith((".yml", ".yaml"))):
        mos.setdefault(h, path)                 # one node per distinct blob, named by its first path
    chnk("init", "grep", "refs=%d" % nrefs, "fuse_paths=%d" % len({p for p, _ in fuses}), "fuse_blobs=%d" % len({h for _, h in fuses}), "mos_blobs=%d" % len(mos))
    prev = Path(a.prev); old = json.loads((prev / "manifest.json").read_text("utf-8")) if (prev / "manifest.json").exists() else None
    new = [h for h in mos if h not in {r["blob"] for r in old["mos"]}] if old else list(mos)
    pack = prev / "ymlc.pack"
    kept = bool(old and pack.exists() and hashlib.sha256(pack.read_bytes()).hexdigest() == old["pack_sha256"])
    code = "main" if old and not new and kept else "build"
    chnk("init", "code", code, "previous=%s" % ("read" if old else "none"), "new=%d" % len(new), "removed=%d" % (len([r for r in old["mos"] if r["blob"] not in mos]) if old else 0))
    if code == "build":
        fetch(bare, mos)
        rows = []
        for i, (h, path) in enumerate(mos.items()):
            b = git(bare, "cat-file", "blob", h)
            rows.append({"i": i, "path": path, "blob": h, "bytes": len(b), "md5": hashlib.md5(b).hexdigest(), "sha256": hashlib.sha256(b).hexdigest()})
            if a.own: rows[-1]["path"] = "mos-%d" % i
        if old and not a.own:
            for r in rows:
                if r["blob"] in new: chnk("init", "new", r["path"], r["blob"][:12])
        tree = git(bare, "mktree", data="".join("100644 blob %s\t%03d.mos\n" % (r["blob"], r["i"]) for r in rows).encode()).decode().strip()
        data = git(bare, "pack-objects", "-q", "--stdout", data="\n".join([tree, *mos]).encode())
        man = {"code": code, "tree": tree, "pack_md5": hashlib.md5(data).hexdigest(), "pack_sha256": hashlib.sha256(data).hexdigest(), "mos": rows}
    else:
        data, man = pack.read_bytes(), dict(old, code="main")
    (out / "ymlc.pack").write_bytes(data)
    (out / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), "utf-8")
    chnk("init", "envelope", "ymlc.pack", "bytes=%d" % len(data), "sha256=" + man["pack_sha256"], "mos=%d" % len(man["mos"]))
    return "T" if len(man["mos"]) >= 2 else "U"

def manifest(): return json.loads((env("ENVELOPE") / "manifest.json").read_text("utf-8"))

def open_(a):
    els, m = env("ELS"), manifest(); src = els / "mos.src"; src.mkdir(parents=True, exist_ok=True)
    g = els / "ymlc.git"; subprocess.run(["git", "init", "-q", "--bare", str(g)], check=True)
    git(g, "index-pack", "--stdin", data=(env("ENVELOPE") / "ymlc.pack").read_bytes())
    for row in git(g, "ls-tree", m["tree"]).decode().splitlines():
        meta, name = row.split("\t")
        (src / name).write_bytes(git(g, "cat-file", "blob", meta.split()[2]))
    n = len(list(src.iterdir())); chnk("init", "open", "files=%d" % n, "T" if n == len(m["mos"]) else "F")
    return "T" if n == len(m["mos"]) else "F"

def gate(b, want_oid, want_sha256, by):
    """by=git: the object identity, sha1 over the git frame. by=shell: the raw bytes; the sha1 that a shell computes has no
    git frame, so it is compared as is, and sha256 of the content completes it."""
    s1 = (oid(b) if by == "git" else hashlib.sha1(b).hexdigest()) == want_oid
    s2 = hashlib.sha256(b).hexdigest() == want_sha256
    if s1: return "not", "T", s1, s2
    return ("shell", "T", s1, s2) if s2 else ("none", "F", s1, s2)

def gates(a):
    m, mnt, res = manifest(), env("MOS_MOUNT"), []
    for r in m["mos"]:
        f = mnt / ("%03d.mos" % r["i"])
        try: b = f.read_bytes()
        except OSError: res.append({"i": r["i"], "k3": "U", "git": "U", "shell": "U"}); continue
        g, s = gate(b, r["blob"], r["sha256"], "git"), gate(b, r["blob"], r["sha256"], "shell")
        res.append({"i": r["i"], "k3": k3all([g[1], s[1]]), "git": g[0], "shell": s[0], "raw_sha1": "T" if s[2] else "F"})
        if g[1] == "F": chnk("gate", a.env, r["path"], "sha1!=", "sha256" + ("!=", "==")[g[3]], "F")
    c = lambda k, v: sum(x[k] == v for x in res)
    env("OUT").mkdir(parents=True, exist_ok=True)
    (env("OUT") / ("gates.%s.json" % a.env)).write_text(json.dumps(res))
    chnk("gate", a.env, "git", "not", "sha1==%d/%d" % (c("git", "not"), len(res)))
    chnk("gate", a.env, "shell", "raw_sha1==%d" % sum(x.get("raw_sha1") == "T" for x in res), "completed_by_sha256=%d/%d" % (c("shell", "shell"), len(res)))
    chnk("gate", a.env, "mos", "verified=%d" % c("k3", "T"), "differs=%d" % c("k3", "F"), "not reached=%d" % c("k3", "U"))
    return k3all(x["k3"] for x in res)

def cir(a):
    m, res = manifest(), json.loads((env("OUT") / ("gates.%s.json" % a.env)).read_text())
    n = len(res); on = ["T" == x["k3"] for x in res]; ln2 = math.log(2)
    L = ["* ring of %d mos, environment=%s: each arc has two branches (pi, 2pi) in parallel, two fets in series on each" % (n, a.env),
         "* input: vbit = ln2 V per arc, rbit = 1000*ln2 ohm less the 0.025 ohm of its fet, so an arc carries 1 mA. input: a gate is 5 V only where that mos verified. output: the currents.",
         ".param vbit=%.15g rbit=%.15g" % (ln2, 1000 * ln2 - 0.025), ".options reltol=1e-6 abstol=1e-13 vntol=1e-9", ".model fet nmos (level=1 vto=1 kp=10)", "Vring m0 0 dc {%d*vbit}" % n]
    prt = ["Vring#branch"]
    for k in range(n):
        A, B, x, y = k, (k + 1) % n, "m%d" % k, "m%d" % (k + 1) if k + 1 < n else "0"
        L.append("* arc %d: mos %03d -> mos %03d" % (k, A, B))
        for b, (g1, g2) in (("p", (A, B)), ("q", (B, A))):
            t = "%s%d" % (b, k)
            L += ["V%s %s %sa dc 0" % (t, x, t), "R%s1 %sa %sb {rbit}" % (t, t, t),
                  "M%s1 %sb %sg1 %sc %sc fet w=1 l=1" % (t, t, t, t, t), "VG%s1 %sg1 %sc dc %d" % (t, t, t, 5 * on[g1]),
                  "R%s2 %sc %sd {rbit}" % (t, t, t),
                  "M%s2 %sd %sg2 %s %s fet w=1 l=1" % (t, t, t, y, y), "VG%s2 %sg2 %s dc %d" % (t, t, y, 5 * on[g2])]
            prt.append("V%s#branch" % t)
    out = "ring.%s.out" % a.env
    L += [".control", "set numdgt=12", "op"] + ["print %s >> %s" % (v.lower(), out) for v in prt] + ["quit 0", ".endc", ".end"]
    p = env("OUT") / ("ring.%s.cir" % a.env); p.write_text("\n".join(L) + "\n"); (env("OUT") / out).unlink(missing_ok=True)
    chnk("cir", a.env, p.name, "arcs=%d" % n, "gates_on=%d/%d" % (sum(on), n), "sha256=" + hashlib.sha256(p.read_bytes()).hexdigest()[:16])
    return "T"

def indicate(a):
    """Residue = what the run left behind: the mounted mos and the files it wrote. ident = 2 <=> a rule of the ledger matches."""
    out, mnt = env("OUT"), env("MOS_MOUNT"); bare = env("BARE")
    rules = env("ELS") / "ledger.gitignore"
    known = {h for _, h in listing(bare, os.environ.get("OWN") != "1")[0]}
    stamp = json.loads((out / "stamp.json").read_text()) if (out / "stamp.json").exists() else {}
    files = [(m, "mos/" + m.name) for m in (sorted(mnt.iterdir()) if mnt.is_dir() else [])]
    names = {"mos/%03d.mos" % r["i"]: r["path"] for r in manifest()["mos"]}
    files += [(f, f.name) for f in sorted(out.iterdir()) if f.is_file() and f.name != "stamp.json"]
    tally, states = {}, []
    for f, rel in files:
        b = f.read_bytes(); h = oid(b); path = names.get(rel, rel)
        ig = subprocess.run(["git", "-C", str(bare), "--work-tree=.", "-c", "core.excludesFile=" + str(rules), "check-ignore", "-q", "--no-index", "--", path], capture_output=True).returncode
        A, B = ig == 0, h in known
        nand, xor, and_ = not (A and B), A != B, A and B
        fam = "GITHISTORY" if A and (xor or and_) else "GITIGNORE" if nand else "U"          # ledger/.gitignore, header
        if a.dir == "B": fam = {"GITIGNORE": "GITHISTORY", "GITHISTORY": "GITIGNORE", "U": "U"}[fam]     # NOT(A,B,family)
        # gate between the residue and the run: git holds the object (sha1) -> not; else the shell stamp completes it by sha256
        g, s = ("not", "T") if B else ("shell", "T") if stamp.get(rel) == hashlib.sha256(b).hexdigest() else ("none", "U")
        k = (fam, "ident=2" if A else "ident!=2", g, "sha1" + ("!=", "==")[B], "sha256" + ("==" if g == "shell" else "!=" if g == "none" else " not needed"), s)
        tally[k] = tally.get(k, 0) + 1; states.append(s)
    for k, n in sorted(tally.items()): chnk("indicator", "run=" + a.dir, *k[:1], k[1], "gate=" + k[2], *k[3:5], "files=%d" % n, k[5])
    chnk("indicator", "run=" + a.dir, "residue=%d" % len(files), k3all(states))
    return k3all(states)

def stamp(a):
    out = env("OUT")
    (out / "stamp.json").write_text(json.dumps({f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in out.iterdir() if f.is_file() and f.name != "stamp.json"}))

def shell(a):
    P, bad = plan(), 0; e = dict(os.environ, PLUMB=str(HERE))
    for s in P[a.key]:
        if s["id"] == "indicator": stamp(a)
        rc = subprocess.run(["bash", "--noprofile", "--norc", "-o", "pipefail", "-c", s["run"]], cwd=env("BARE"), env=e).returncode
        chnk("shell", "yml", a.key, s["id"], "exit=%d" % rc, *(["communicated"] if s.get("communicate") else []))
        if rc and not s.get("communicate"): bad = bad or rc
    return bad

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("init"); p.add_argument("--bare", required=True); p.add_argument("--prev", required=True); p.add_argument("--out", required=True)
    p.add_argument("--own", action="store_true", help="the repository lists itself; paths are not printed")
    for c in ("open", "stamp"): sp.add_parser(c)
    for c in ("gates", "cir"): sp.add_parser(c).add_argument("--env", choices=("els",), required=True)
    sp.add_parser("indicate").add_argument("--dir", choices=("A", "B"), required=True)
    sp.add_parser("shell").add_argument("key")
    a = ap.parse_args()
    r = {"init": init, "open": open_, "gates": gates, "cir": cir, "indicate": indicate, "stamp": stamp, "shell": shell}[a.cmd](a)
    sys.exit(EXIT.get(r, r) if r is not None else 0)
