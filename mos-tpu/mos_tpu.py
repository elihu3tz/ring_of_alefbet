# mos_tpu.py: the mos of the namespace as a TPU system: one core per mos, the cores in a ring.
# Owner, 2026-12-28: "הרץ על mos שבגיטהב כמערכת tpu". Order of the hashes, owner, 2026-12-23:
# "אמת בmd5 במקום sha256 כל קישור ואז לבר ביניהם ואמת בsha2 חיבור כל זוג
#  אם יוצא מעגל אז על כולו בצע sha1 ואז עם הmount השלם sha256"
# Core i holds mos i: it computes its git id (sha1) and its md5, takes the md5 of the next core and joins the
# pair as sha256(md5_i + md5_next). The closed ring gets one sha1 over all git ids, then sha256(sha1 + mount).
# Then an int8 matrix product, systolic, with the bytes of the mos as the weights. Nothing in a mos is executed.
# "one core per mos" and the ring order (by path) are Claude's reading. On a TPU the same program runs with the
# cores as a vmap axis; elsewhere the cores are virtual devices of the host CPU, and the device line says so.
# Usage: mos_tpu.py <els dir>.  Exit: 0 every hash and product equal, 1 otherwise.
import hashlib, os, struct, sys
sys.stdout.reconfigure(encoding="utf-8", newline="\n")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
els = sys.argv[1]
ROWS = [l.rstrip("\n").split("\t") for l in open(os.path.join(els, "mos.tsv"), encoding="utf-8")]
B = [open(os.path.join(els, "mos", i), "rb").read() for i, _ in ROWS]
N, COLS = len(B), 8
os.environ["XLA_FLAGS"] = os.environ.get("XLA_FLAGS", "") + " --xla_force_host_platform_device_count=%d" % N
import jax, jax.numpy as jnp, numpy as np
from jax import lax
from jax.sharding import Mesh, PartitionSpec as P
import kernels as k

out = lambda *a: print("CHNK|mos-tpu|" + "|".join(map(str, a)))
H = lambda n, b: hashlib.new(n, b).hexdigest()
swap = lambda x: (x << 24) | ((x & 0xFF00) << 8) | ((x >> 8) & 0xFF00) | (x >> 24)
u32 = jnp.uint32

def pad(m, e):
    p = m + b"\x80" + b"\0" * ((55 - len(m)) % 64) + struct.pack(e + "Q", 8 * len(m))
    return np.frombuffer(p, dtype=e + "u4").astype(np.uint32).reshape(-1, 16)

def stack(msgs, e):
    w = [pad(m, e) for m in msgs]; top = max(map(len, w))
    return np.stack([np.pad(x, ((0, top - len(x)), (0, 0))) for x in w]), np.array([len(x) for x in w], np.int32)

def absorb(f, iv, words, n):
    return lax.scan(lambda h, x: (jnp.where(x[1] < n, f(h, x[0]), h), None), iv, (words, jnp.arange(words.shape[0])))[0]

def tail(nbytes):  # sha padding words for a message of nbytes, nbytes % 4 == 0
    return jnp.asarray(pad(b"\0" * nbytes, ">").reshape(-1)[nbytes // 4:])

def hexwords(d):  # 32-bit words -> the words of their lower case hex text
    n = (d[..., None] >> u32(4) * jnp.arange(7, -1, -1, dtype=u32)) & 15
    c = n + 48 + 39 * (n > 9)
    c = c.reshape(-1, 4).astype(u32)
    return (c[:, 0] << 24) | (c[:, 1] << 16) | (c[:, 2] << 8) | c[:, 3]

def core(g, gn, r, rn, w, x):
    ring = [(i, (i - 1) % N) for i in range(N)]
    i = lax.axis_index("core")
    own = lambda iv: iv + u32(0) * i.astype(u32)  # the start value, held per core
    git, md5 = absorb(k.sha1, own(k.I1), g, gn), absorb(k.md5, own(k.I1[:4]), r, rn)
    nxt = lax.ppermute(md5, "core", ring)
    pair = k.sha256(own(k.I256), jnp.concatenate([swap(md5), swap(nxt), tail(32)]))
    ids = lax.all_gather(git, "core")
    m = jnp.concatenate([hexwords(ids.reshape(-1)), tail(40 * N)]).reshape(-1, 16)
    cycle = lax.scan(lambda h, b: (k.sha1(h, b), None), own(k.I1), m)[0]
    def tick(c, t):
        acc, x = c
        return (acc + w[(i + t) % N].astype(jnp.int32) * x.astype(jnp.int32), lax.ppermute(x, "core", ring)), None
    acc = lax.scan(tick, (0 * x.astype(jnp.int32), x), jnp.arange(N))[0][0]
    return git, md5, pair, cycle, acc

Z = [b[:N + COLS].ljust(N + COLS, b"\0") for b in B]  # a mos shorter than the system: its row ends in zeros
W = np.stack([np.frombuffer(z[:N], np.int8) for z in Z])
X = np.stack([np.frombuffer(z[N:], np.int8) for z in Z])
args = (*stack([b"blob %d\0" % len(b) + b for b in B], ">"), *stack(B, "<"), W, X)
dev = jax.devices()
if len(dev) == N:
    lift = lambda *a: tuple(v[None] for v in core(*(v[0] for v in a)))
    run = jax.shard_map(lift, mesh=Mesh(np.array(dev), ("core",)), in_specs=P("core"), out_specs=P("core"))
else:
    run = jax.vmap(core, axis_name="core")
out("system", "cores=%d" % N, "jax=" + jax.__version__, "device=" + dev[0].platform, "devices=%d" % len(dev),
    "layout=" + ("one device per core" if len(dev) == N else "vmap"))
git, md5, pair, cycle, acc = (np.asarray(v) for v in jax.jit(run)(*args))
hx = lambda v, e=">": v.astype(e + "u4").tobytes().hex()

exits = []
def check(name, got, want, show=""):
    q = sum(a == b for a, b in zip(got, want)); exits.append(0 if q == len(want) else 125)
    out(name, "%d/%d" % (q, len(want)), *([show] if show else []), "exit=%d" % exits[-1])
M = [H("md5", b) for b in B]
for (i, p), m, a in zip(ROWS, md5, git):
    out("core", p, "blob=" + hx(a)[:7], "md5=" + hx(m, "<")[:8])
check("git|sha1", [hx(v) for v in git], [i for i, _ in ROWS])
check("link|md5", [hx(v, "<") for v in md5], M)
check("pair|sha2", [hx(v) for v in pair], [H("sha256", bytes.fromhex(M[i] + M[(i + 1) % N])) for i in range(N)])
c = H("sha1", "".join(i for i, _ in ROWS).encode())
check("cycle|sha1", [hx(v) for v in cycle], [c] * N, c)
mount = c.encode() + b"".join(B); mw = jnp.asarray(pad(mount, ">"))
z = hx(np.asarray(jax.jit(lambda m: lax.scan(lambda h, b: (k.sha256(h, b), None), k.I256, m)[0])(mw)))
check("close|sha256", [z], [H("sha256", mount)], z)
check("systolic|int8 %dx%d @ %dx%d|ticks=%d" % (N, N, N, COLS, N), acc.tolist(), (W.astype(np.int32) @ X.astype(np.int32)).tolist())
sys.exit(max(exits) and 1)
