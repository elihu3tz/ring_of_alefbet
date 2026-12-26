# tpu_hash.py: the same hashes on JAX, so they run on a TPU where there is one. Every hash is compared
# with git or hashlib. Usage: GIT_DIR=<bare> tpu_hash.py <commit>...
# For each commit: the commit, its tree and every new blob (sha1, as git ids) and md5 and sha256 of each blob.
# All objects are hashed at once (vmap). TPU=T is printed only when JAX reports a TPU device.
# Exit: 0 every hash equal, 1 otherwise.
import functools, hashlib, math, struct, subprocess, sys
import jax, jax.numpy as jnp, numpy as np
from jax import lax
sys.stdout.reconfigure(encoding="utf-8", newline="\n")
U = jnp.uint32
u = lambda v: jnp.asarray(np.array(v, dtype=np.uint32))
rol = lambda x, n: (x << U(n)) | (x >> U(32 - n))
ror = lambda x, n: rol(x, 32 - n)

def primes(n):
    r, k = [], 2
    while len(r) < n:
        if all(k % p for p in r): r.append(k)
        k += 1
    return r

def frac(p, k):  # first 32 bits of the fractional part of the k-th root of p, exact integers
    n = p << (32 * k); lo, hi = 0, 1 << 40
    while lo < hi:
        m = (lo + hi + 1) // 2
        lo, hi = (m, hi) if m ** k <= n else (lo, m - 1)
    return lo & 0xFFFFFFFF

K256, I256 = u([frac(p, 3) for p in primes(64)]), u([frac(p, 2) for p in primes(8)])
KMD5 = u([int(abs(math.sin(i + 1)) * 2 ** 32) & 0xFFFFFFFF for i in range(64)])
SMD5 = u([s for r in ([7, 12, 17, 22], [5, 9, 14, 20], [4, 11, 16, 23], [6, 10, 15, 21]) for _ in range(4) for s in r])
I1 = u([0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0])

def md5(h, w):
    def f(s, i):
        a, b, c, d = s; r = i // 16
        g = lax.switch(r, [lambda: (b & c) | (~b & d), lambda: (d & b) | (~d & c), lambda: b ^ c ^ d, lambda: c ^ (b | ~d)])
        k = lax.switch(r, [lambda: i, lambda: (5 * i + 1) % 16, lambda: (3 * i + 5) % 16, lambda: (7 * i) % 16])
        x = a + g + KMD5[i] + w[k]; n = SMD5[i]
        return jnp.stack([d, b + ((x << n) | (x >> (U(32) - n))), b, c]), None
    return h + lax.scan(f, h, jnp.arange(64))[0]

def sha1(h, w):
    def f(c, i):
        (a, b, c_, d, e), w = c
        g, k = lax.switch(i // 20, [lambda: ((b & c_) | (~b & d), U(0x5A827999)), lambda: (b ^ c_ ^ d, U(0x6ED9EBA1)),
                                    lambda: ((b & c_) | (b & d) | (c_ & d), U(0x8F1BBCDC)), lambda: (b ^ c_ ^ d, U(0xCA62C1D6))])
        n = rol(w[13] ^ w[8] ^ w[2] ^ w[0], 1)
        return (jnp.stack([rol(a, 5) + g + e + k + w[0], a, rol(b, 30), c_, d]), jnp.append(w[1:], n)), None
    return h + lax.scan(f, (h, w), jnp.arange(80))[0][0]

def sha256(h, w):
    def f(c, k):
        (a, b, c_, d, e, f_, g, h_), w = c
        t = h_ + (ror(e, 6) ^ ror(e, 11) ^ ror(e, 25)) + ((e & f_) ^ (~e & g)) + k + w[0]
        v = t + (ror(a, 2) ^ ror(a, 13) ^ ror(a, 22)) + ((a & b) ^ (a & c_) ^ (b & c_))
        n = w[0] + (ror(w[1], 7) ^ ror(w[1], 18) ^ (w[1] >> U(3))) + w[9] + (ror(w[14], 17) ^ ror(w[14], 19) ^ (w[14] >> U(10)))
        return (jnp.stack([v, a, b, c_, d + t, e, f_, g]), jnp.append(w[1:], n)), None
    return h + lax.scan(f, (h, w), K256)[0][0]

ALG = {"md5": (md5, I1[:4], "<"), "sha1": (sha1, I1, ">"), "sha256": (sha256, I256, ">")}

@functools.partial(jax.jit, static_argnums=0)
def run(alg, words, count):
    f, iv, _ = ALG[alg]
    def one(ws, n):
        return lax.scan(lambda h, x: (jnp.where(x[1] < n, f(h, x[0]), h), None), iv, (ws, jnp.arange(ws.shape[0])))[0]
    return jax.vmap(one)(words, count)

def digest(alg, msgs):
    e = ALG[alg][2]
    p = [m + b"\x80" + b"\0" * ((55 - len(m)) % 64) + struct.pack(e + "Q", 8 * len(m)) for m in msgs]
    n = [len(x) // 64 for x in p]; top = max(n)
    w = np.stack([np.frombuffer(x.ljust(top * 64, b"\0"), dtype=e + "u4").astype(np.uint32).reshape(top, 16) for x in p])
    return [np.asarray(r).astype(e + "u4").tobytes().hex() for r in run(alg, jnp.asarray(w), jnp.asarray(n))]

git = lambda *a: subprocess.run(["git", *a], capture_output=True, check=True).stdout
objs = {}
for c in sys.argv[1:]:
    c = git("rev-parse", c).decode().strip(); objs[c] = "commit"
    objs[git("rev-parse", c + "^{tree}").decode().strip()] = "tree"
    for l in git("ls-tree", "-r", c).decode().splitlines():
        m, p = l.split("\t"); s = m.split()[2]
        if p.startswith(("mount-links/", "plumbing-tpu/out/")): objs[s] = "blob"
ids = list(objs); raw = [git("cat-file", objs[s], s) for s in ids]
framed = [objs[s].encode() + b" %d\0" % len(b) + b for s, b in zip(ids, raw)]
tf = lambda x: "T" if x else "F"
dev = jax.devices()
print("CHNK|plumbing|jax=%s|device=%s|n=%d|TPU=%s" % (jax.__version__, dev[0].platform, len(dev), tf(dev[0].platform == "tpu")))
ok = [a == b for a, b in zip(digest("sha1", framed), ids)]
for t in ("commit", "tree", "blob"):
    q = [k for k, s in zip(ok, ids) if objs[s] == t]
    print("CHNK|plumbing|jax|sha1|%s|%d/%d|==git|%s" % (t, sum(q), len(q), tf(all(q))))
bl = [b for s, b in zip(ids, raw) if objs[s] == "blob"]
for a in ("md5", "sha256"):
    q = [x == hashlib.new(a, b).hexdigest() for x, b in zip(digest(a, bl), bl)]; ok += q
    print("CHNK|plumbing|jax|%s|blob|%d/%d|==hashlib|%s" % (a, sum(q), len(q), tf(all(q))))
    if a == "md5":  # owner: where md5 does not verify, sha1 first and then sha3 (as mount-links/links.py)
        for x, b in zip(q, bl):
            if not x:
                s1 = hashlib.sha1(b).hexdigest()
                print("CHNK|plumbing|md5_on_break=F|sha1=%s|sha3_256=%s" % (s1, hashlib.sha3_256(s1.encode() + b).hexdigest()))
sys.exit(0 if all(ok) else 1)
