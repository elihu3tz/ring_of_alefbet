"""GRAM layers: build git objects from an .els spec with no git binary and no shell.

Layer 3 TRIGRAM  (A, NOT, B)        leaf blobs from PACKFILE/PLUMBING/OBJECTS
Layer 1 UNIGRAM  BIND(A,NOT,B)      own blob = LEVEL_01 @UNIT
Layer 2 BIGRAM   (UNIGRAM, TRIGRAM) tree pairing the two, own blob = LEVEL_02 @BIGRAM(A,B)
Object hashing, tree encoding, loose objects and the PACK file are written here by hand.
"""
import hashlib, os, re, struct, zlib

# ---------- .els reader ----------
class Frame:
    def __init__(self, name, parent):
        self.name, self.parent, self.attrs, self.kids = name, parent, {}, []
    def find(self, *path):
        out = [self]
        for p in path:
            out = [k for f in out for k in f.kids if k.name == p]
        return out[0] if out else None
    def walk(self):
        yield self
        for k in self.kids: yield from k.walk()

def read_els(path):
    root = Frame("<file>", None); cur = root; key = None
    for raw in open(path, encoding="utf-8"):
        s = raw.strip()
        if not s or s.startswith(";") or s.startswith("```"): continue
        if s.startswith(".WRITING"):
            f = Frame(s.split(None, 1)[1], cur); cur.kids.append(f); cur = f; key = None
        elif s == ".END":
            cur = cur.parent or root; key = None
        elif s[0] in "@#$" and "=" in s and not s.startswith(("@NOT(", "@EXPAND(", "@COLLAPSE(")) or re.match(r"^[@#$][A-Za-z_0-9(),]+\s*=", s):
            k, v = s[1:].split("=", 1)
            key = s[0] + k.strip(); cur.attrs.setdefault(key, []).append(v.strip())
        elif key:
            cur.attrs[key][-1] = (cur.attrs[key][-1] + " " + s).strip()
    return root

def attr(frame, key):
    v = frame.attrs.get(key) if frame else None
    return v[-1] if v else None

def norm(text):
    return re.sub(r"\s+", "", text)

# ---------- git object layer ----------
def obj(kind, body):
    data = f"{kind} {len(body)}\0".encode() + body
    return hashlib.sha1(data).hexdigest(), kind, body

def tree_body(entries):
    # entries: (name, mode, sha). Git sorts by name, comparing directories as name + "/".
    key = lambda e: e[0].encode() + (b"/" if e[1] == "40000" else b"")
    return b"".join(f"{m} {n}".encode() + b"\0" + bytes.fromhex(s) for n, m, s in sorted(entries, key=key))

# ---------- the three layers ----------
def build(els_path, payload_dir=None):
    root = read_els(els_path)
    gram = next((f for f in root.walk() if f.name == "GRAM" and f.find("LEVEL_01")), None)
    pack = next(f for f in root.walk() if f.name == "PACKFILE")
    objects, known, notes = {}, {}, []

    # Layer 3 leaves: A, NOT, B
    leaf_by_token = {}
    for f in pack.find("PLUMBING", "OBJECTS").kids:
        name, want = attr(f, "@NAME").strip('"'), norm(attr(f, "@GIT_SHA1") or "")
        payload = attr(f, "@PAYLOAD")
        body = None
        if payload and payload.startswith("["):
            body = bytes(int(x, 16) for x in re.findall(r"0x[0-9A-Fa-f]+", payload))
        elif payload_dir and os.path.exists(os.path.join(payload_dir, name)):
            body = open(os.path.join(payload_dir, name), "rb").read()
        if body is not None:
            o = obj("blob", body); objects[o[0]] = o
            if want and o[0] != want: raise SystemExit(f"{f.name} {name}: payload hashes to {o[0]}, spec says {want}")
            sha = o[0]
        else:
            sha = want; known[sha] = name; notes.append(f"{f.name} ({name}) payload missing, referenced by SHA only")
        leaf_by_token[f.name] = sha

    # own blobs from the GRAM levels (spec leaves $SERIALIZATION = U)
    lv = lambda n, k: norm(attr(gram.find(n), k)) if gram else None
    own_text = {
        "UNIGRAM_BLOB": lv("LEVEL_01", "@UNIT") or "BIND(A,NOT,B)",
        "TRIGRAM_BLOB": lv("LEVEL_03", "@TRIGRAM(A,B)") or "(A,NOT,B)",
        "BIGRAM_BLOB":  lv("LEVEL_02", "@BIGRAM(A,B)") or "(UNIGRAM(A,B),TRIGRAM(A,B))",
        "BLOB_ROOT":    "GRAM;LEVELS=[UNIGRAM,BIGRAM,TRIGRAM];SOURCE=(A,NOT,B)",
    }
    sym = dict(leaf_by_token)
    for k, t in own_text.items():
        o = obj("blob", (t + "\n").encode()); objects[o[0]] = o; sym[k] = o[0]

    # trees: deepest @ENTRIES first
    tm = pack.find("TREE_MAP")
    ent_frames = [f for f in tm.walk() if any(k.startswith("@ENTRIES(") for k in f.attrs)]
    order = {}
    for f in reversed(ent_frames):
        for k, v in f.attrs.items():
            if not k.startswith("@ENTRIES("): continue
            tname = k[len("@ENTRIES("):-1]
            pairs = re.findall(r'\(\s*"([^"]+)"\s*,\s*([A-Z_0-9]+)\s*\)', v[-1])
            order[tname] = [p[0] for p in pairs]
            ents = [(n, "40000" if ref.endswith("_TREE") else "100644", sym[ref]) for n, ref in pairs]
            o = obj("tree", tree_body(ents)); objects[o[0]] = o; sym[tname] = o[0]
    top = norm(attr(tm, "@ROOT"))
    top_name = next(f.name for f in tm.kids if any(norm(x).endswith(top + ")") or norm(x) == top for x in sum(f.attrs.values(), [])) or f.name + "_TREE" == top)
    o = obj("tree", tree_body([(".own", "100644", sym[norm(attr(tm, "@OWN"))]), (top_name, "40000", sym[top])]))
    objects[o[0]] = o; sym[norm(attr(tm, "@FRAME"))] = o[0]
    return sym, objects, known, notes, order

def commit(tree, author, when, message="GRAM: 3 levels\n"):
    body = (f"tree {tree}\nauthor {author} {when}\ncommitter {author} {when}\n\n{message}").encode()
    return obj("commit", body)

def write_loose(gitdir, objects):
    for sha, kind, body in objects.values():
        p = os.path.join(gitdir, "objects", sha[:2], sha[2:])
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if not os.path.exists(p):
            open(p, "wb").write(zlib.compress(f"{kind} {len(body)}\0".encode() + body))

def write_pack(path_noext, objects):
    """PACK v2 (signature 'PACK' = 0x50,0x41,0x43,0x4B) + idx v2, undeltified."""
    types = {"commit": 1, "tree": 2, "blob": 3}
    items = list(objects.values())
    out = bytearray(b"PACK" + struct.pack(">II", 2, len(items)))
    offsets = {}
    for sha, kind, body in items:
        offsets[sha] = len(out)
        n = len(body); b = (types[kind] << 4) | (n & 15); n >>= 4; hdr = bytearray()
        while n: hdr.append(b | 0x80); b = n & 0x7F; n >>= 7
        hdr.append(b); start = len(out)
        out += hdr + zlib.compress(body)
        offsets[sha] = (start, zlib.crc32(bytes(out[start:])))
    checksum = hashlib.sha1(out).digest(); out += checksum
    open(path_noext + ".pack", "wb").write(out)
    shas = sorted(offsets)
    idx = bytearray(b"\xfftOc" + struct.pack(">I", 2))
    fan = [0] * 256
    for s in shas: fan[int(s[:2], 16)] += 1
    total = 0
    for i in range(256): total += fan[i]; idx += struct.pack(">I", total)
    for s in shas: idx += bytes.fromhex(s)
    for s in shas: idx += struct.pack(">I", offsets[s][1])
    for s in shas: idx += struct.pack(">I", offsets[s][0])
    idx += checksum; idx += hashlib.sha1(idx).digest()
    open(path_noext + ".idx", "wb").write(idx)
    return checksum.hex(), len(items)


# ---------------------------------------------------------------------------
# ROOT = SRC and LC.bin
# Two directories hold the same two files at the start (root/ and src/).
# Each becomes a git tree. LC.bin is the 4-byte slot between them, as in
# SCH-VERTICAL (SRC_A | LC_SLOT 4 bytes | SRC_B): an unsigned 32-bit
# big-endian count of entries whose blob differs between root and src.
# LC.diff lists those entries, one per line: name, root sha, src sha.
# ---------------------------------------------------------------------------
import struct as _struct

ROOT_FILES = ("SCH-OBSERVE.smtv", "SCH-VERTICAL.smt")


def _dir_tree(path):
    ents = {}
    objs = {}
    for name in sorted(os.listdir(path)):
        p = os.path.join(path, name)
        if not os.path.isfile(p):
            continue
        data = open(p, "rb").read()
        sha = obj("blob", data)[0]
        ents[name] = sha
        objs[sha] = ("blob", data)
    body = b"".join(b"100644 " + n.encode() + b"\0" + bytes.fromhex(s)
                    for n, s in sorted(ents.items()))
    tsha = obj("tree", body)[0]
    objs[tsha] = ("tree", body)
    return tsha, ents, objs


def flatten(objects, tree_sha, prefix=""):
    """path -> blob sha for every file under a tree built by build()."""
    out = {}
    body = objects[tree_sha][2]
    i = 0
    while i < len(body):
        sp = body.index(b" ", i); nul = body.index(b"\0", sp)
        mode, name = body[i:sp].decode(), body[sp + 1:nul].decode()
        sha = body[nul + 1:nul + 21].hex(); i = nul + 21
        if mode == "40000":
            out.update(flatten(objects, sha, prefix + name + "/"))
        else:
            out[prefix + name] = sha
    return out


def compare(ref, part):
    """Diff of one part of the system against the reference (root = src).
    Matched by content (blob sha), since the layers use their own file names."""
    rs, ps = set(ref.values()), set(part.values())
    shared = sorted(n for n, s in ref.items() if s in ps)
    missing = sorted(n for n, s in ref.items() if s not in ps)
    extra = sorted(n for n, s in part.items() if s not in rs)
    return {"shared": shared, "missing": missing, "extra": extra,
            "count": len(missing) + len(extra)}


LC_PARTS = ("SRC", "LEVEL_01", "LEVEL_02", "LEVEL_03", "GRAM")


def lc_bin(root_dir, src_dir, els_path=None, payload_dir=None):
    """root = src are the sources of truth. Every part of the system is
    compared with them. LC.bin holds one 4-byte slot per part, in LC_PARTS
    order: an unsigned 32-bit big-endian count of differences (reference
    files missing from the part + part files not in the reference).
    SRC is the guard: src/ against root/, which must stay 0."""
    rt, ref, ro = _dir_tree(root_dir)
    st, src, so = _dir_tree(src_dir)
    parts = {"SRC": (st, src)}
    if els_path:
        sym, objs, _known, _notes, _order = build(els_path, payload_dir)
        for lvl, tname in (("LEVEL_01", "UNIGRAM_TREE"), ("LEVEL_02", "BIGRAM_TREE"),
                           ("LEVEL_03", "TRIGRAM_TREE"), ("GRAM", "TREE_ROOT")):
            if tname in sym and sym[tname] in objs:
                parts[lvl] = (sym[tname], flatten(objs, sym[tname]))
    res = {}
    lc = b""
    for name in LC_PARTS:
        if name not in parts:
            continue
        tsha, files = parts[name]
        d = compare(ref, files) if name != "SRC" else {
            "shared": sorted(n for n in ref if src.get(n) == ref[n]),
            "missing": sorted(n for n in ref if src.get(n) != ref[n]),
            "extra": sorted(n for n in src if n not in ref), "count": 0}
        if name == "SRC":
            d["count"] = len(d["missing"]) + len(d["extra"])
        d["tree"] = tsha
        res[name] = d
        lc += _struct.pack(">I", d["count"])
    lines = []
    for name, d in res.items():
        lines.append("%s tree=%s diff=%d" % (name, d["tree"], d["count"]))
        lines += ["  = %s" % n for n in d["shared"]]
        lines += ["  - %s" % n for n in d["missing"]]
        lines += ["  + %s" % n for n in d["extra"]]
    return {"REF_TREE": rt, "ref": ref, "parts": res, "LC": lc,
            "LC_DIFF": ("\n".join(lines) + "\n").encode()}


def run_smt(path):
    """Run the SMT-LIB2 lines of a .smt/.smtv file (els frame lines skipped)
    and pair each echoed check with its result."""
    import z3
    lines = []
    for ln in open(path, encoding="utf-8"):
        s = ln.lstrip()
        if s[:1] in (".", "#", "@", "$"):
            continue
        lines.append(ln)
    ctx = z3.Context()  # fresh context per file: the two files declare the same names
    out = z3.Z3_eval_smtlib2_string(ctx.ref(), "".join(lines))
    rows, pend = [], None
    for ln in out.splitlines():
        m = re.match(r"^(\d\d) (\S+)\s+expected (sat|unsat)\s*$", ln)
        if m:
            pend = m.groups()
        elif pend and ln.strip() in ("sat", "unsat", "unknown"):
            rows.append((pend[0], pend[1], pend[2], ln.strip()))
            pend = None
    return rows, out


# ---------------------------------------------------------------------------
# ASSERT and dated measurements
# An assert is one blob (an ar archive) whose members are compared with the
# sources of truth (root = src). Each run is a measurement at one moment and
# is stored under measurements/<stamp>/; root/ is never changed by it.
# ---------------------------------------------------------------------------
def read_ar(path):
    data = open(path, "rb").read()
    if not data.startswith(b"!<arch>\n"):
        raise SystemExit(f"{path}: not an ar archive")
    i, names, out = 8, b"", []
    while i + 60 <= len(data):
        hdr = data[i:i + 60]; i += 60
        name = hdr[0:16].rstrip(b" ")
        size = int(hdr[48:58].strip())
        body = data[i:i + size]; i += size + (size & 1)
        if name == b"//":
            names = body; continue
        if name.startswith(b"/") and name[1:].isdigit():
            off = int(name[1:]); end = names.index(b"/\n", off)
            name = names[off:end]
        elif name.endswith(b"/"):
            name = name[:-1]
        out.append((name.decode("utf-8"), body))
    return out


def _stem(n):
    return re.sub(r"\(.*?\)", "", n).rsplit(".", 1)[0]


def measure(ar_path, root_dir):
    """Compare every member of the assert blob with the reference files.
    A member matches a reference file when the reference name's stem starts
    its own stem (SCH-OBSERVE-adapted.smtv -> SCH-OBSERVE.smtv)."""
    ref = {}
    for n in sorted(os.listdir(root_dir)):
        p = os.path.join(root_dir, n)
        if os.path.isfile(p):
            ref[n] = open(p, "rb").read()
    members = read_ar(ar_path)
    stamp = next((m.group(1) for n, _ in members
                  for m in [re.search(r"\((\d{8}-\d{6})\)", n)] if m), None)
    rows, used = [], set()
    for name, body in members:
        sha = obj("blob", body)[0]
        match = None
        for rn in sorted(ref, key=lambda r: -len(_stem(r))):
            if _stem(name).startswith(_stem(rn)):
                match = rn; break
        if match is None:
            rows.append(("+", name, None, sha, None)); continue
        used.add(match)
        rsha = obj("blob", ref[match])[0]
        if rsha == sha:
            rows.append(("=", name, match, sha, None))
        else:
            import difflib
            a = ref[match].decode("utf-8", "replace").splitlines()
            b = body.decode("utf-8", "replace").splitlines()
            add = rem = 0
            for ln in difflib.unified_diff(a, b, lineterm="", n=0):
                if ln.startswith("+") and not ln.startswith("+++"): add += 1
                elif ln.startswith("-") and not ln.startswith("---"): rem += 1
            rows.append(("~", name, match, sha, (rsha, add, rem)))
    for rn in sorted(set(ref) - used):
        rows.append(("-", rn, rn, obj("blob", ref[rn])[0], None))
    return {"ASSERT_BLOB": obj("blob", open(ar_path, "rb").read())[0],
            "stamp": stamp, "members": members, "rows": rows,
            "count": sum(1 for r in rows if r[0] != "=")}


# ---------------------------------------------------------------------------
# The repository is here: the folder that holds the stack is itself the git
# repository. Objects, index and refs are written by this engine (no git
# binary). Layout of the commit tree:
#   root/  src/         the sources of truth; root = src, so both names point
#                       to the same tree object
#   GRAM/               LEVEL_02 BIGRAM at GRAM/BIGRAM, LEVEL_01 UNIGRAM at
#                       GRAM/BIGRAM/UNIGRAM, LEVEL_03 TRIGRAM at GRAM/BIGRAM/TRIGRAM
#   assert/             the assert blob (an ar archive)
#   measurements/<t>/   one dated measurement each: LC.bin, LC.diff, MEASURE.log
#   runtime files       PACKFILE.els, gram_layers.py, src_z3.py, .els/, .github/, spec/, payloads/
# ---------------------------------------------------------------------------
def checkout_gram(here, els_path, payload_dir):
    sym, objs, _k, notes, _o = build(els_path, payload_dir)
    for path, sha in flatten(objs, sym["TREE_ROOT"]).items():
        p = os.path.join(here, "GRAM", path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(objs[sha][2])
    return sym, notes


def _ignored(here):
    pats = []
    p = os.path.join(here, ".gitignore")
    if os.path.exists(p):
        pats = [l.strip().rstrip("/") for l in open(p) if l.strip() and not l.startswith("#")]
    return set(pats) | {".git"}


def tree_from_disk(here, rel="", objects=None, files=None, ignore=None):
    objects = {} if objects is None else objects
    files = [] if files is None else files
    ignore = _ignored(here) if ignore is None else ignore
    ents = []
    for name in os.listdir(os.path.join(here, rel)):
        if name in ignore:
            continue
        r = os.path.join(rel, name) if rel else name
        p = os.path.join(here, r)
        if os.path.isdir(p):
            sha = tree_from_disk(here, r, objects, files, ignore)
            if sha:
                ents.append((name, "40000", sha))
        elif os.path.isfile(p):
            o = obj("blob", open(p, "rb").read()); objects[o[0]] = o
            mode = "100755" if os.access(p, os.X_OK) and name.endswith((".els", ".py")) and False else "100644"
            ents.append((name, mode, o[0])); files.append((r, mode, o[0]))
    if not ents:
        return None
    o = obj("tree", tree_body(ents)); objects[o[0]] = o
    return o[0]


def write_index(gitdir, here, files):
    """Index v2 so the folder reads as a clean checkout."""
    files = sorted(files, key=lambda f: f[0].encode())
    out = b"DIRC" + struct.pack(">II", 2, len(files))
    for path, mode, sha in files:
        st = os.stat(os.path.join(here, path))
        e = struct.pack(">10I", int(st.st_ctime) & 0xffffffff, 0, int(st.st_mtime) & 0xffffffff, 0,
                        st.st_dev & 0xffffffff, st.st_ino & 0xffffffff, int(mode, 8),
                        st.st_uid, st.st_gid, st.st_size & 0xffffffff)
        name = path.encode()
        e += bytes.fromhex(sha) + struct.pack(">H", min(len(name), 0xfff)) + name
        e += b"\0" * (8 - (len(e) % 8))
        out += e
    out += hashlib.sha1(out).digest()
    open(os.path.join(gitdir, "index"), "wb").write(out)


def commit_here(here, author, when, message):
    gitdir = os.path.join(here, ".git")
    for d in ("objects", "refs/heads", "refs/tags"):
        os.makedirs(os.path.join(gitdir, d), exist_ok=True)
    if not os.path.exists(os.path.join(gitdir, "HEAD")):
        open(os.path.join(gitdir, "HEAD"), "w").write("ref: refs/heads/main\n")
    if not os.path.exists(os.path.join(gitdir, "config")):
        open(os.path.join(gitdir, "config"), "w").write(
            "[core]\n\trepositoryformatversion = 0\n\tfilemode = false\n\tbare = false\n")
    objects, files = {}, []
    tree = tree_from_disk(here, "", objects, files)
    ref = os.path.join(gitdir, "refs", "heads", "main")
    parent = open(ref).read().strip() if os.path.exists(ref) else None
    if parent:
        ptree = zlib.decompress(open(os.path.join(gitdir, "objects", parent[:2], parent[2:]), "rb").read())
        if ptree.split(b"\0", 1)[1].startswith(b"tree " + tree.encode()):
            write_index(gitdir, here, files)
            return parent, tree, files, False
    body = f"tree {tree}\n" + (f"parent {parent}\n" if parent else "") + \
           f"author {author} {when}\ncommitter {author} {when}\n\n{message}"
    c = obj("commit", body.encode()); objects[c[0]] = c
    write_loose(gitdir, objects)
    open(ref, "w").write(c[0] + "\n")
    write_index(gitdir, here, files)
    return c[0], tree, files, True


# ---------------------------------------------------------------------------
# ANCHOR: src/HEAD.git is the src of the whole system. It is never changed,
# only built on. Every build, measurement and commit checks it first and
# stops if it is missing or not byte-identical to the pinned hash.
# root = src, so root/HEAD.git carries the same bytes.
# ---------------------------------------------------------------------------
ANCHOR_NAME = "HEAD.git"
ANCHOR_SHA256 = "f700e4b4b35949de6d94b73bc9cc8528b93014100d8123c9bb0af72337e911a8"
ANCHOR_BLOB = "e402b63055d6739721fa42c78c46b9871f3128e8"


def check_anchor(here):
    for d in ("src", "root"):
        p = os.path.join(here, d, ANCHOR_NAME)
        if not os.path.isfile(p):
            raise SystemExit(f"ANCHOR missing: {d}/{ANCHOR_NAME}")
        data = open(p, "rb").read()
        if hashlib.sha256(data).hexdigest() != ANCHOR_SHA256 or obj("blob", data)[0] != ANCHOR_BLOB:
            raise SystemExit(f"ANCHOR changed: {d}/{ANCHOR_NAME}")
        # The shared folder keeps no file permissions (chmod has no effect
        # there), so the guard is the pinned hash, checked on every run.
    return ANCHOR_BLOB


_build_unanchored = build
def build(els_path, payload_dir=None):
    check_anchor(os.path.dirname(os.path.abspath(__file__)))
    return _build_unanchored(els_path, payload_dir)

_commit_here_unanchored = commit_here
def commit_here(here, author, when, message):
    check_anchor(here)
    return _commit_here_unanchored(here, author, when, message)


# ---------------------------------------------------------------------------
# REPOS: every file in a stack is its own bare git repo (like a gist: one
# file, one blob), at repos/<stack path>/<file name>. Each repo is linked
# into the main repo as a gitlink (mode 160000) listed in .gitmodules, and
# repos/INDEX lists every repo with its blob and commit; every repo there is
# linked to every stack in STACKS. root = src, so root's files use src's repos.
# The rule runs inside commit_here: a file added to any stack gets its repo
# and its links on the next commit. src files are only read, never written.
# ---------------------------------------------------------------------------
STACKS = ("src", "root", "GRAM", "GRAM/BIGRAM", "GRAM/BIGRAM/UNIGRAM", "GRAM/BIGRAM/TRIGRAM", "assert")
REPO_AUTHOR = "GRAM els <els@gram>"
REPO_DATE = "1765929600 +0200"


def _stack_files(here):
    """(path in main repo, repo path) for every file in every stack."""
    out = []
    for top in ("src", "GRAM", "assert"):
        base = os.path.join(here, top)
        if not os.path.isdir(base):
            continue
        for dp, dns, fns in os.walk(base):
            dns.sort()
            for fn in sorted(fns):
                rel = os.path.relpath(os.path.join(dp, fn), here).replace(os.sep, "/")
                out.append((rel, "repos/" + rel))
    for rel in sorted(os.listdir(os.path.join(here, "meta", "inputs"))) if os.path.isdir(os.path.join(here, "meta", "inputs")) else []:
        out.append(("meta/inputs/" + rel, "repos/meta/inputs/" + rel))
    for cc in (os.path.join(here, "control-center"), os.path.join(here, "helper")):
      for dp, dns, fns in os.walk(cc) if os.path.isdir(cc) else []:
        dns.sort()
        for fn in sorted(fns):
            rel = os.path.relpath(os.path.join(dp, fn), here).replace(os.sep, "/")
            out.append((rel, "repos/" + rel))
    for sub in ("gates", "ring"):
        gd = os.path.join(here, "meta", sub)
        for rel in sorted(os.listdir(gd)) if os.path.isdir(gd) else []:
            out.append((f"meta/{sub}/" + rel, f"repos/meta/{sub}/" + rel))
    if os.path.isfile(os.path.join(here, "LICENSE")):
        out.append(("LICENSE", "repos/LICENSE"))
    if os.path.isfile(os.path.join(here, "meta", ".gitignore")):
        out.append(("meta/.gitignore", "repos/meta/.gitignore"))
    return out


def _read_ref(gitdir):
    p = os.path.join(gitdir, "refs", "heads", "main")
    return open(p).read().strip() if os.path.exists(p) else None


def file_repo(here, rel, repo_rel):
    """Create or advance the bare repo for one file. Returns (blob, commit, created, advanced)."""
    data = open(os.path.join(here, rel), "rb").read()
    name = os.path.basename(rel)
    gitdir = os.path.join(here, repo_rel)
    created = not os.path.exists(os.path.join(gitdir, "HEAD"))
    if created:
        for d in ("objects", "refs/heads", "refs/tags"):
            os.makedirs(os.path.join(gitdir, d), exist_ok=True)
        open(os.path.join(gitdir, "HEAD"), "w").write("ref: refs/heads/main\n")
        open(os.path.join(gitdir, "config"), "w").write(
            "[core]\n\trepositoryformatversion = 0\n\tbare = true\n")
        open(os.path.join(gitdir, "description"), "w").write(rel + "\n")
    b = obj("blob", data)
    t = obj("tree", tree_body([(name, "100644", b[0])]))
    parent = _read_ref(gitdir)
    if parent:
        cur = zlib.decompress(open(os.path.join(gitdir, "objects", parent[:2], parent[2:]), "rb").read())
        if cur.split(b"\0", 1)[1].startswith(b"tree " + t[0].encode()):
            return b[0], parent, False, False
    body = f"tree {t[0]}\n" + (f"parent {parent}\n" if parent else "") + \
           f"author {REPO_AUTHOR} {REPO_DATE}\ncommitter {REPO_AUTHOR} {REPO_DATE}\n\n{rel}\n"
    c = obj("commit", body.encode())
    write_loose(gitdir, {x[0]: x for x in (b, t, c)})
    open(os.path.join(gitdir, "refs", "heads", "main"), "w").write(c[0] + "\n")
    return b[0], c[0], created, not created


def sync_repos(here):
    rows = []
    for rel, repo_rel in _stack_files(here):
        blob, commit, created, advanced = file_repo(here, rel, repo_rel)
        rows.append((repo_rel, rel, blob, commit, created, advanced))
    anchor = next((r for r in rows if r[1] == "src/" + ANCHOR_NAME), None)
    if anchor is None or anchor[2] != ANCHOR_BLOB:
        raise SystemExit("ANCHOR repo missing or changed: repos/src/" + ANCHOR_NAME)
    gm = "".join(f'[submodule "{r[0]}"]\n\tpath = {r[0]}\n\turl = ./{r[0]}\n' for r in rows)
    open(os.path.join(here, ".gitmodules"), "w").write(gm)
    idx = "# repo\tfile\tblob\tcommit\n" + "".join(f"{r[0]}\t{r[1]}\t{r[2]}\t{r[3]}\n" for r in rows)
    idx += "# root = src: root/<name> is served by repos/src/<name>\n"
    open(os.path.join(here, "repos", "INDEX"), "w").write(idx)
    st = "# every repo in INDEX is linked to every stack below\n" + "".join(s + "\n" for s in STACKS)
    open(os.path.join(here, "repos", "STACKS"), "w").write(st)
    return rows


def _gitlinks(here):
    p = os.path.join(here, ".gitmodules")
    if not os.path.exists(p):
        return {}
    links = {}
    for path in re.findall(r"^\tpath = (.+)$", open(p).read(), re.M):
        c = _read_ref(os.path.join(here, path))
        if c:
            links[path] = c
    return links


_tree_from_disk_plain = tree_from_disk
def tree_from_disk(here, rel="", objects=None, files=None, ignore=None, links=None):
    """Like before, but a directory that is a linked repo becomes a gitlink."""
    objects = {} if objects is None else objects
    files = [] if files is None else files
    ignore = _ignored(here) if ignore is None else ignore
    links = _gitlinks(here) if links is None else links
    ents = []
    keep = _kept(here)
    for name in os.listdir(os.path.join(here, rel)):
        r = (rel + "/" + name) if rel else name
        if name in ignore and r not in keep:
            continue
        p = os.path.join(here, r)
        if r in links:
            ents.append((name, "160000", links[r])); files.append((r, "160000", links[r]))
        elif os.path.isdir(p):
            sha = tree_from_disk(here, r, objects, files, ignore, links)
            if sha:
                ents.append((name, "40000", sha))
        elif os.path.isfile(p):
            o = obj("blob", open(p, "rb").read()); objects[o[0]] = o
            ents.append((name, "100644", o[0])); files.append((r, "100644", o[0]))
    if not ents:
        return None
    key = lambda e: e[0].encode() + (b"/" if e[1] == "40000" else b"")
    body = b"".join(f"{m} {n}".encode() + b"\0" + bytes.fromhex(s) for n, m, s in sorted(ents, key=key))
    o = obj("tree", body); objects[o[0]] = o
    return o[0]


_write_index_plain = write_index
def write_index(gitdir, here, files):
    files = sorted(files, key=lambda f: f[0].encode())
    out = b"DIRC" + struct.pack(">II", 2, len(files))
    for path, mode, sha in files:
        if mode == "160000":
            e = struct.pack(">10I", 0, 0, 0, 0, 0, 0, 0o160000, 0, 0, 0)
        else:
            st = os.stat(os.path.join(here, path))
            e = struct.pack(">10I", int(st.st_ctime) & 0xffffffff, 0, int(st.st_mtime) & 0xffffffff, 0,
                            st.st_dev & 0xffffffff, st.st_ino & 0xffffffff, int(mode, 8),
                            st.st_uid, st.st_gid, st.st_size & 0xffffffff)
        name = path.encode()
        e += bytes.fromhex(sha) + struct.pack(">H", min(len(name), 0xfff)) + name
        e += b"\0" * (8 - (len(e) % 8))
        out += e
    out += hashlib.sha1(out).digest()
    open(os.path.join(gitdir, "index"), "wb").write(out)


_commit_here_anchored = commit_here
def commit_here(here, author, when, message):
    check_anchor(here)
    os.makedirs(os.path.join(here, "repos"), exist_ok=True)
    sync_repos(here)
    return _commit_here_anchored(here, author, when, message)



# ---------------------------------------------------------------------------
# KEEP paths and PACK repos
# ---------------------------------------------------------------------------
def _kept(here):
    """Paths written as "!path" in the root .gitignore are kept even when a name rule ignores them."""
    p = os.path.join(here, ".gitignore")
    if not os.path.exists(p):
        return set()
    return {l.strip()[1:].strip("/") for l in open(p) if l.strip().startswith("!")}


def unpack_pack(pack_path, gitdir):
    """Unpack a git PACK v2 with no deltas into loose objects of a bare repo.
    Objects keep their exact bytes. refs/heads/main is set only when the pack holds exactly one commit;
    otherwise no ref is written (U). Returns (objects, trailer_ok, ref_or_None)."""
    data = open(pack_path, "rb").read()
    if data[:4] != b"PACK":
        raise ValueError("not a PACK")
    ver, n = struct.unpack(">II", data[4:12])
    if ver != 2:
        raise ValueError(f"PACK version {ver}")
    trailer_ok = hashlib.sha1(data[:-20]).digest() == data[-20:]
    if not trailer_ok:
        raise ValueError("PACK trailer sha1 mismatch")
    kinds = {1: "commit", 2: "tree", 3: "blob", 4: "tag"}
    pos, objs = 12, {}
    for _ in range(n):
        c = data[pos]; pos += 1
        t = (c >> 4) & 7; size = c & 15; shift = 4
        while c & 0x80:
            c = data[pos]; pos += 1
            size |= (c & 0x7f) << shift; shift += 7
        if t not in kinds:
            raise ValueError(f"object type {t} (delta) not handled: U")
        d = zlib.decompressobj()
        body = d.decompress(data[pos:])
        pos = len(data) - len(d.unused_data)
        if len(body) != size:
            raise ValueError("size mismatch")
        o = obj(kinds[t], body)
        objs[o[0]] = o
    if pos != len(data) - 20:
        raise ValueError("trailing bytes before trailer")
    for d_ in ("objects", "refs/heads", "refs/tags"):
        os.makedirs(os.path.join(gitdir, d_), exist_ok=True)
    if not os.path.exists(os.path.join(gitdir, "HEAD")):
        open(os.path.join(gitdir, "HEAD"), "w").write("ref: refs/heads/main\n")
        open(os.path.join(gitdir, "config"), "w").write("[core]\n\trepositoryformatversion = 0\n\tbare = true\n")
        open(os.path.join(gitdir, "description"), "w").write(os.path.basename(pack_path) + " (unpacked PACK)\n")
    write_loose(gitdir, objs)
    commits = [k for k, v in objs.items() if v[1] == "commit"]
    ref = None
    if len(commits) == 1:
        ref = commits[0]
        open(os.path.join(gitdir, "refs", "heads", "main"), "w").write(ref + "\n")
    return objs, trailer_ok, ref


def _pack_inputs(here):
    d = os.path.join(here, "meta", "inputs")
    out = []
    for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        p = os.path.join(d, name)
        if os.path.isfile(p) and open(p, "rb").read(4) == b"PACK":
            out.append(("meta/inputs/" + name, "repos/packs/" + name + ".git"))
    return out


_sync_repos_files = sync_repos
def sync_repos(here):
    """Per-file repos as before, plus one unpacked repo for every PACK file in meta/inputs."""
    rows = _sync_repos_files(here)
    extra = []
    for rel, repo_rel in _pack_inputs(here):
        objs, ok, ref = unpack_pack(os.path.join(here, rel), os.path.join(here, repo_rel))
        extra.append((repo_rel, rel, "PACK:%d objects" % len(objs), ref or "U", False, False))
    if extra:
        with open(os.path.join(here, ".gitmodules"), "a") as f:
            for r in extra:
                if r[3] != "U":
                    f.write(f'[submodule "{r[0]}"]\n\tpath = {r[0]}\n\turl = ./{r[0]}\n')
        with open(os.path.join(here, "repos", "INDEX"), "a") as f:
            f.write("# PACK repos: unpacked as given; ref main = the pack's one commit, or U\n")
            for r in extra:
                f.write(f"{r[0]}\t{r[1]}\t{r[2]}\t{r[3]}\n")
    return rows + extra


# ---------------------------------------------------------------------------
# RING: repos/Node.jl is the center of the ring of repos (Elihu 2026-12-17 16:53Z)
# ---------------------------------------------------------------------------
HUB_DIR = "Node.jl"
HUB_REPO = "repos/Node.jl"

def hub_repo(here):
    """One bare repo for the whole Node.jl/ folder. Returns (tree, commit, created, advanced) or None."""
    base = os.path.join(here, HUB_DIR)
    if not os.path.isdir(base):
        return None
    gitdir = os.path.join(here, HUB_REPO)
    created = not os.path.exists(os.path.join(gitdir, "HEAD"))
    if created:
        for d in ("objects", "refs/heads", "refs/tags"):
            os.makedirs(os.path.join(gitdir, d), exist_ok=True)
        open(os.path.join(gitdir, "HEAD"), "w").write("ref: refs/heads/main\n")
        open(os.path.join(gitdir, "config"), "w").write("[core]\n\trepositoryformatversion = 0\n\tbare = true\n")
        open(os.path.join(gitdir, "description"), "w").write("Node.jl: center of the ring of repos\n")
    objs = {}
    ents = []
    for fn in sorted(os.listdir(base)):
        fp = os.path.join(base, fn)
        if os.path.isfile(fp):
            b = obj("blob", open(fp, "rb").read()); objs[b[0]] = b; ents.append((fn, "100644", b[0]))
    t = obj("tree", tree_body(ents)); objs[t[0]] = t
    parent = _read_ref(gitdir)
    if parent:
        cur = zlib.decompress(open(os.path.join(gitdir, "objects", parent[:2], parent[2:]), "rb").read())
        if cur.split(b"\0", 1)[1].startswith(b"tree " + t[0].encode()):
            return t[0], parent, False, False
    body = f"tree {t[0]}\n" + (f"parent {parent}\n" if parent else "") + \
           f"author {REPO_AUTHOR} {REPO_DATE}\ncommitter {REPO_AUTHOR} {REPO_DATE}\n\n{HUB_DIR}\n"
    c = obj("commit", body.encode()); objs[c[0]] = c
    write_loose(gitdir, objs)
    open(os.path.join(gitdir, "refs", "heads", "main"), "w").write(c[0] + "\n")
    return t[0], c[0], created, not created

_sync_repos_packs = sync_repos
def sync_repos(here):
    rows = _sync_repos_packs(here)
    h = hub_repo(here)
    if h is None:
        return rows
    tree, commit, created, advanced = h
    with open(os.path.join(here, ".gitmodules"), "a") as f:
        f.write(f'[submodule "{HUB_REPO}"]\n\tpath = {HUB_REPO}\n\turl = ./{HUB_REPO}\n')
    with open(os.path.join(here, "repos", "INDEX"), "a") as f:
        f.write("# HUB: center of the ring; one repo for the folder Node.jl/ (column 3 = its tree)\n")
        f.write(f"{HUB_REPO}\t{HUB_DIR}/\t{tree}\t{commit}\n")
    members = [r[0] for r in rows]
    links = []
    hg = os.path.join(here, "repos", "src", ANCHOR_NAME)
    for name, ref, cid in (("mos.fet", "refs/comm/json", "COMMIT_JSON"), ("fet.mos", "refs/comm/xml", "COMMIT_XML")):
        rp = os.path.join(hg, ref)
        links.append((name, cid, "repos/src/" + ANCHOR_NAME, ref, open(rp).read().strip() if os.path.exists(rp) else "U"))
    ring = ("# RING of repos (Elihu 2026-12-17 16:53Z): center = " + HUB_REPO + "\n"
            "# Elihu 2026-12-17 16:58Z: a repo links to the center by a mos.fet link or a fet.mos link\n"
            "# link column: which of the two each repo has = F (not defined by Elihu); what a link is physically = F\n"
            f"center\t{HUB_REPO}\t{commit}\n"
            + "".join(f"link\t{n}\t{c}\t{g}\t{r}\t{sha}\n" for n, c, g, r, sha in links)
            + "".join(f"member\t{m}\t{HUB_REPO}\tF\n" for m in members))
    open(os.path.join(here, "repos", "RING"), "w").write(ring)
    return rows + [(HUB_REPO, HUB_DIR + "/", tree, commit, created, advanced)]
