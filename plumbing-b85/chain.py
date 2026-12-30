#!/usr/bin/env python3
"""chain.py: the plumbing chain of the namespace in base 85, and its reading by the MSB only (msb.zig). Owner, 2026-12-30: "הבדיקה שזה עובד זה אם הקריאה msb only"
chain.py build <repo> <els> <chain.b85>            line 1 = stream/doc/plumbing.zlib.b85 as it stands; then one line per mos of <els>/mos.tsv, in ring order
chain.py read  <repo> <els> <lib.so> <chain.b85>   the frame comes from the library made of the IR; what is read back is held against the namespace: md5 and sha2 of
                                                   the plumbing (order/pack.py), the git id of each mos. Snippets are printed verbatim. Exit 0: msb only, 125: a !=.
chain.py wrap  <spec.chnk> <run.chnk> <msb.ll> <out.ymlc>   the lines in the ymlc envelope, form of dumps/mos-tpu.ymlc, read back with PyYAML"""
import base64, ctypes, hashlib, json, os, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", newline="\n")
said = []
def chnk(scope, op, target, payload, ok=None):
    if ok is not None: said.append(ok)
    print("|".join(("CHNK", "plumbing-b85", scope, op, target, "U", payload + ("" if ok is None else " exit=%d" % (0 if ok else 125)))))
eq = lambda a, b: "==" if a == b else "!="
DOC = "stream/doc/plumbing.zlib.b85"

def ring(els): return [l.split("\t") for l in Path(els, "mos.tsv").read_text("utf-8").splitlines()]

def build(repo, els, out):
    rows = ring(els)
    Path(out).write_bytes(Path(repo, DOC).read_bytes() + b"".join(base64.b85encode(Path(els, "mos", i).read_bytes()) + b"\n" for i, _ in rows))
    chnk("chain", "build", "chain.b85", "base=85 root=$elihu3tz env=$els plumbing=1 mos=%d" % len(rows)); return 0

class Msb:
    """The functions of the IR."""
    def __init__(self, so):
        self.l = ctypes.CDLL(os.path.abspath(so)); self.l.chain_len.restype = self.l.read_msb.restype = ctypes.c_size_t
    def held(self): b = ctypes.create_string_buffer(self.l.chain_len()); self.l.chain_frame(b); return b.raw
    def frame(self, s): b = ctypes.create_string_buffer(len(s)); self.l.frame(s, ctypes.c_size_t(len(s)), b); return b.raw
    def read(self, f): b = ctypes.create_string_buffer(len(f)); bad = self.l.read_msb(f, ctypes.c_size_t(len(f)), b); return bad, b.raw

def read(repo, els, so, path):
    sys.path.insert(0, str(Path(repo, "order"))); import pack
    m, chain, rows = Msb(so), Path(path).read_bytes(), ring(els); n = len(chain)
    f = m.held(); bad, got = m.read(f)
    chnk("msb", "read", "chain.b85", "overlap bit[0]==msb(next) %d/%d ident=8 u8[]" % (n - bad, n), n > 0 and bad == 0)
    chnk("msb", "back", "chain.b85", "sha2 %s%s%s" % (h(got), eq(got, chain), h(chain)), got == chain)
    lines = got.split(b"\n"); r = pack.unpack(lines[0] + b"\n")
    chnk("plumbing", "unpack", DOC, "root=$elihu3tz env=$els md5 sha2 " + ("==" if r else "!="), bool(r))
    ids = [hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() for b in map(b85, lines[1:-1])]
    good = sum(a == i for a, (i, _) in zip(ids, rows)); chnk("mos", "gitblob", "mos.tsv", "%d/%d" % (good, len(rows)), good == len(rows) == len(ids) > 0)
    if os.environ.get("OUTSIDE"):   # the same blob as GitHub hands it out of the namespace, in base 64
        o = base64.b64decode(Path(os.environ["OUTSIDE"]).read_bytes()); chnk("namespace", "outside", DOC, "base=64 %s base=85" % eq(o, lines[0] + b"\n"), o == lines[0] + b"\n")
    for l in (r[1].decode() if r else "").splitlines():
        if l: chnk("snippet", "verbatim", "plumbing", l)
    # the other side: what must come out !=, or the reading above says nothing
    lsb = bytes((c << 1 | chain[(i + 1) % n] & 1) & 255 for i, c in enumerate(chain)); bad, _ = m.read(lsb)
    chnk("not", "lsb", "chain.b85", "overlap by lsb(next) %d/%d !=" % (bad, n), bad > 0)
    low = b"".join(lines[0][i:i + 5][::-1] for i in range(0, len(lines[0]), 5)) + b"\n"
    chnk("not", "lsd", DOC, "digits from the low end !=", pack.unpack(low) is None)
    raw = b"".join(Path(els, "mos", i).read_bytes() for i, _ in rows); back = m.read(m.frame(raw))[1]; lost = sum(a != b for a, b in zip(raw, back))
    chnk("not", "raw", "mos u8[] without base 85", "steps cut by & 0x7f: %d" % lost + (" !=" if lost else " =="))
    miss = sum(m.read(f[:i] + bytes([f[i] ^ b]) + f[i + 1:])[0] == 0 for i in range(0, n, max(1, n // 500)) for b in (1, 128))
    chnk("not", "flip", "bit[0] and bit[7]", "flips not seen=%d" % miss, miss == 0)
    rc = 0 if all(said) else 125; chnk("msb", "only", "chain", "root=$elihu3tz env=$els %s exit=%d" % ("==" if rc == 0 else "!=", rc)); return rc

def h(b): return hashlib.sha256(b).hexdigest()[:8]
def b85(l):
    try: return base64.b85decode(l)
    except ValueError: return b""

def wrap(spec, run, ir, out):
    import yaml
    q, body = json.dumps, lambda p: "".join("  " + l + "\n" for l in Path(p).read_text("utf-8").splitlines()); sha = hashlib.sha256(Path(ir).read_bytes()).hexdigest()
    Path(out).write_text('.WRITING: YMLC\n\nARCH: UINT8\n\nROOT: "$elihu3tz"\n\nENV: "$els"\n\nIDENT:\n  domain: "positive integer"\n  value: 8\n\nSOURCE: {file: %s, sha256: %s}\n\n'
        "spec: |\n%s\nrun: |\n%s\n.END: YMLC\n" % (os.path.basename(ir), q(sha), body(spec), body(run)), "utf-8", newline="\n")
    y = yaml.safe_load(Path(out).read_text("utf-8")); ok = [y["ROOT"] == "$elihu3tz", y["ENV"] == "$els", y["IDENT"]["value"] == 8, y["SOURCE"]["sha256"] == sha] + [y[k] == Path(p).read_text("utf-8") for k, p in (("spec", spec), ("run", run))]
    chnk("envelope", "read", os.path.basename(out), "root env ident=8 source spec run %d/%d" % (sum(ok), len(ok)), all(ok)); return 0 if all(ok) else 125

if __name__ == "__main__":
    a = sys.argv[2:]; f, k = {"build": (build, 3), "read": (read, 4), "wrap": (wrap, 4)}.get((sys.argv + [""])[1], (None, 0))
    sys.exit(f(*a) if f and len(a) == k else __doc__)
