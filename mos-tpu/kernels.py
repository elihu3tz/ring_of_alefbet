# kernels.py: md5, sha1 and sha256 compress functions on uint32, for JAX (same code as plumbing-tpu/tpu_hash.py).
import math
import jax.numpy as jnp, numpy as np
from jax import lax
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

