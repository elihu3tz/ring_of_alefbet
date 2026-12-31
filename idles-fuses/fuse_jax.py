#!/usr/bin/env python3
"""Fuse network -> JAX. Binds the unchanged fuse_machine_tpu.py beside this file to a chosen JAX platform.
Usage: fuse_jax.py --repo DIR | --blobs DIR  [--platform tpu|cpu|gpu]
Host: Git/zlib byte checks give each fuse F, T or U. JAX: gate round trips, NOT, and the state of every
station and blob over the 56 edges (any F -> F, else any U -> U, else T), compared with a NumPy reference.
Exit: 0 all T, 2 otherwise. The platform is strict: if it is missing -> STOP, never another one.
T = bytes identical to the pinned blob, nothing more."""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import fuse_machine_tpu as m

STATIONS = list(dict.fromkeys(r["path"].split("/")[0] for r in m.ROW))
BLOBS = list(dict.fromkeys(r["blob"] for r in m.ROW))
EDGE_STATION = np.array([STATIONS.index(r["path"].split("/")[0]) for r in m.ROW], dtype=np.int32)
EDGE_BLOB = np.array([BLOBS.index(r["blob"]) for r in m.ROW], dtype=np.int32)
# F, T, U <-> rank 0, 2, 1, so that min() is the three-state AND. The swap is its own inverse.
SWAP = np.array([0, 2, 1], dtype=np.int32)


def gate_inputs():
    failed = [t for t, good in m.map_cases() if not good]
    return (np.array([m.GATES for _ in failed], dtype=np.int32),
            np.array([[t[g] for g in m.GATES] for t in failed], dtype=np.int32))


def reference(states):
    def group(edge, n):
        return np.array([SWAP[SWAP[states[edge == i]].min()] for i in range(n)], dtype=np.int32)
    return (*m.tensor_ops(np, *gate_inputs(), states),
            group(EDGE_STATION, len(STATIONS)), group(EDGE_BLOB, len(BLOBS)))


def run_jax(states, platform):
    """Run on the first local device of `platform`; returns (device, outputs as NumPy)."""
    import jax
    import jax.numpy as jnp
    device = jax.local_devices(backend=platform)[0]

    @jax.jit
    def network(origins, targets, states, edge_station, edge_blob, swap):
        def group(edge, n):
            return swap[jax.ops.segment_min(swap[states], edge, num_segments=n)]
        return (*m.tensor_ops(jnp, origins, targets, states),
                group(edge_station, len(STATIONS)), group(edge_blob, len(BLOBS)))

    args = jax.device_put((*gate_inputs(), states, EDGE_STATION, EDGE_BLOB, SWAP), device)
    out = jax.block_until_ready(network(*args))
    if any(a.devices() != {device} for a in out):
        m.fail("result not on " + str(device))
    return jax.__version__, device, [np.asarray(a) for a in out]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--repo", type=Path); g.add_argument("--blobs", type=Path)
    ap.add_argument("--platform", choices=("tpu", "cpu", "gpu"), default="tpu")
    a = ap.parse_args()
    m.check_manifest()
    obs = m.read_observations(a.blobs or a.repo, "blobs" if a.blobs else "repo")
    states = np.array(["FTU".index(o["fuse"]) for o in obs], dtype=np.int32)
    version, device, out = run_jax(states, a.platform)
    m.chnk("backend", "JAX_" + device.platform.upper(), "jax=" + version, "device=" + str(device))
    if not all(np.array_equal(x, y) for x, y in zip(out, reference(states), strict=True)):
        m.fail("JAX result differs from NumPy reference")
    for o in obs:
        m.chnk("fuse", o["index"], o["path"], o["expected_blob"][:8], o["fuse"])
    for name, s in zip(STATIONS, out[6]):
        m.chnk("station", name, "FTU"[s])
    for name, s in zip(BLOBS, out[7]):
        m.chnk("blob", name[:8], "FTU"[s])
    m.chnk("sum", *(f"{k}={int((states == i).sum())}" for i, k in enumerate("FTU")), "numpy_reference=equal")
    return 0 if (states == m.T).all() else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ImportError, OSError, ValueError) as e:
        m.chnk("STOP", type(e).__name__, str(e).replace("\n", " ")[:200]); sys.exit(2)
