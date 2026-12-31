#!/usr/bin/env python3
"""Mount mos TPU: every mounted mos is one core, the cores sit in a ring.
Owner, 2026-12-26 14:55Z: "Mount mos TPU"; 00:14Z: "נסה להפעיל את הפיוזים על הjax דרך הפיוזים כTPU".
Same form as fuses-tpu/fuse_tpu.pyaml.clipy on els/fuses-tpu. The cores are JAX devices on the host CPU unless a TPU is present;
the device line prints what JAX reports.
Usage: mos_tpu.py MOUNT MANIFEST LOG"""
import hashlib, json, os, sys
from pathlib import Path
mount, man, log = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text("utf-8")), Path(sys.argv[3])
rows = man["mos"]; N = len(rows)
if not any(Path("/dev").glob("accel*")):
    os.environ["JAX_PLATFORMS"] = "cpu"
    os.environ["XLA_FLAGS"] = os.environ.get("XLA_FLAGS", "") + f" --xla_force_host_platform_device_count={N}"
import jax, jax.numpy as jnp, numpy as np
from jax.sharding import Mesh, NamedSharding, PartitionSpec as P
out = []
def chnk(*a): out.append("CHNK|" + "|".join(map(str, a))); print(out[-1], flush=True)
h = lambda b: (hashlib.md5(b).hexdigest(), hashlib.sha256(b).hexdigest())
eq = lambda x: "==" if x else "!="

blobs = [(mount / ("%03d.mos" % r["i"])).read_bytes() for r in rows]
dev = jax.devices()
if len(dev) != N: chnk("mos-tpu", "cores=%d" % len(dev), "mos=%d" % N, "exit=2"); sys.exit(2)
mesh = Mesh(np.array(dev), ("core",)); put = lambda v: jax.device_put(v, NamedSharding(mesh, P("core")))
chnk("mos-tpu", "jax=" + jax.__version__, "cores=%d" % N, "arcs=%d" % N, "device=" + dev[0].platform)
ring = [(k, (k + 1) % N) for k in range(N)]
run = lambda f, *v: np.asarray(jax.jit(jax.shard_map(f, mesh=mesh, in_specs=P("core"), out_specs=P("core")))(*v))

# 1. the mos bytes go onto the cores and travel the whole ring, one core per tick, back to their own core
L = max(map(len, blobs)); X = np.zeros((N, L), np.uint8)
for k, b in enumerate(blobs): X[k, :len(b)] = np.frombuffer(b, np.uint8)
def travel(ticks):
    def f(x):
        x, _ = jax.lax.scan(lambda c, _: (jax.lax.ppermute(c, "core", ring), None), x, None, length=ticks); return x
    return f
half = run(travel(1), put(X)); chnk("mos-tpu", "ring", "tick=1", "core k holds mos k-1", eq(all((half[(k + 1) % N] == X[k]).all() for k in range(N))))
back = run(travel(N), put(X))
bad = 0
for k in reversed(range(N)):                       # from the end to the start
    r, got = rows[k], h(back[k, :len(blobs[k])].tobytes()); a, b = got[0] == r["md5"], got[1] == r["sha256"]
    bad += not (a and b)
    chnk("mos-tpu", "core=%d" % k, r["path"], "md5", r["md5"][:8] + eq(a) + got[0][:8], "sha2", r["sha256"][:8] + eq(b) + got[1][:8])

# 2. the int8 matrix product as a TPU does it, systolic: weights from the head of each mos, inputs from its tail
W = np.stack([np.resize(np.frombuffer(b, np.int8), N) for b in blobs]); Y = np.stack([np.resize(np.frombuffer(b, np.int8)[::-1], 8) for b in blobs])
def systolic(w, x):
    i = jax.lax.axis_index("core"); rev = [(k, (k - 1) % N) for k in range(N)]
    def tick(c, t):
        acc, x = c
        return (acc + w[0, (i + t) % N].astype(jnp.int32) * x.astype(jnp.int32), jax.lax.ppermute(x, "core", rev)), None
    (acc, _), _ = jax.lax.scan(tick, (jnp.zeros_like(x, jnp.int32) + 0 * x.astype(jnp.int32), x), jnp.arange(N)); return acc
ref = W.astype(np.int32) @ Y.astype(np.int32); got = run(systolic, put(W), put(Y))
a, b = h(ref.tobytes()), h(got.astype(np.int32).tobytes())
chnk("mos-tpu", "systolic", f"int8 {N}x{N} @ {N}x8", "ticks=%d" % N, "md5", a[0][:8] + eq(a[0] == b[0]) + b[0][:8], "sha2", a[1][:8] + eq(a[1] == b[1]) + b[1][:8])
rc = 125 if bad or a != b else 0
chnk("mos-tpu", "assert", "end to start", "%d..1" % N, "md5+sha2", "==%d" % (N - bad), "!=%d" % bad, "exit=%d" % rc)
log.write_text("\n".join(out) + "\n", "utf-8"); sys.exit(rc)
