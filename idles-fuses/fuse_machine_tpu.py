#!/usr/bin/env python3
"""MOS/FET fuse machine, target .els / TPU, root elihu3tz.

Pinned Git source, 56 paths / 8 blobs. The payload is opaque bytes.
zlib and Git digest verification run on the host; logical fuse and CNOT
operations run on explicitly selected tensor backend. No mounting,
network, installs, repository writes, workflow dispatch, or execution of
input files. No implicit fallback from TPU to CPU.

CNOT repair is reversible embedding: keep the original register and
control mask; transform a target copy, then reverse gates. It does not
turn a non-bijective function into an invertible function on that
target alone. U (unknown) is never promoted to T.
"""
import argparse
import hashlib
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
import zlib

MANIFEST = json.loads(r'''{
  "root": "elihu3tz",
  "env": ".els",
  "target": "TPU",
  "source_commit": "9cd3674e6756a511e65508b1722581e61989027b",
  "schema_fuse_commit": "6232f0f29f9393f84afa53ce062064215d43f8ac",
  "fuses_blob": "60eed6c83e84a1c7c82d5b65cdf885c7402694c3",
  "not_blob": "3b930cefb193592d5870409a9a3ea07799180e3b",
  "run_id": 51503849497,
  "canonical_sha256": "ba892e451a2fbccc5919e9a7195784bc19169fbb4ac82f4456771145efaf55fb",
  "forward_job": 159168671961,
  "reverse_job": 159168671463,
  "rows": [
    {
      "index": 0,
      "path": "main/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 1,
      "path": "main/main.mos",
      "blob": "87ca9d6c5ac5674ba0351e97002ca8a0e60171c2",
      "bytes": 225,
      "fuse": "T"
    },
    {
      "index": 2,
      "path": "main/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 3,
      "path": "main/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 4,
      "path": "register/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 5,
      "path": "register/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 6,
      "path": "register/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 7,
      "path": "tn/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 8,
      "path": "tn/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 9,
      "path": "tn/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 10,
      "path": "א/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 11,
      "path": "א/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 12,
      "path": "א/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 13,
      "path": "א/א.mos",
      "blob": "d116606244d48fcf995a622249ffa941b920bca7",
      "bytes": 122,
      "fuse": "T"
    },
    {
      "index": 14,
      "path": "א/ב.mos",
      "blob": "8fb05f1a627fb06c9fe1f8d52abc17fa51e37b57",
      "bytes": 103,
      "fuse": "T"
    },
    {
      "index": 15,
      "path": "ב/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 16,
      "path": "ב/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 17,
      "path": "ב/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 18,
      "path": "ג/ג.mos",
      "blob": "1572394f78bcead3503e753f3e4d5a05dd8f4cb0",
      "bytes": 102,
      "fuse": "T"
    },
    {
      "index": 19,
      "path": "ד/ד.mos",
      "blob": "6ddfb74b4c0fd94c0d9984f634d22c7db2f619aa",
      "bytes": 103,
      "fuse": "T"
    },
    {
      "index": 20,
      "path": "ח/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 21,
      "path": "ח/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 22,
      "path": "ח/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 23,
      "path": "ט/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 24,
      "path": "ט/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 25,
      "path": "ט/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 26,
      "path": "כ/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 27,
      "path": "כ/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 28,
      "path": "כ/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 29,
      "path": "ל/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 30,
      "path": "ל/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 31,
      "path": "ל/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 32,
      "path": "מ/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 33,
      "path": "מ/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 34,
      "path": "מ/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 35,
      "path": "נ/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 36,
      "path": "נ/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 37,
      "path": "נ/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 38,
      "path": "ס/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 39,
      "path": "ס/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 40,
      "path": "ס/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 41,
      "path": "ע/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 42,
      "path": "ע/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 43,
      "path": "ע/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 44,
      "path": "פ/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 45,
      "path": "פ/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 46,
      "path": "פ/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 47,
      "path": "ר/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 48,
      "path": "ר/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 49,
      "path": "ר/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 50,
      "path": "ש/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 51,
      "path": "ש/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 52,
      "path": "ש/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    },
    {
      "index": 53,
      "path": "ת/RadixMount_Node.fet.i.mos.shc.ghc",
      "blob": "aa51f61d8a4153c2312c1437a1eb42ee7b20eb52",
      "bytes": 7364910,
      "fuse": "T"
    },
    {
      "index": 54,
      "path": "ת/mos.fet.c.stdout.txt",
      "blob": "26b4559a4daaaa947d51ea38f8ca27924ec8e0f8",
      "bytes": 2010,
      "fuse": "T"
    },
    {
      "index": 55,
      "path": "ת/mos.fet.cpp.stdout.txt",
      "blob": "4401108b23b22f1099b7d55dd17823272a150e0c",
      "bytes": 2569,
      "fuse": "T"
    }
  ]
}''')
ROW = MANIFEST["rows"]
F, T, U = 0, 1, 2
GATES = (0o404, 0o403, 0o444, 0o443)


def chnk(*fields):
    print("CHNK|" + "|".join(map(str, fields)))


def fail(message):
    raise RuntimeError(message)


def check_manifest():
    orig = sorted(ROW, key=lambda r: r["path"])
    if len(orig) != 56 or len({r["blob"] for r in orig}) != 8:
        fail("manifest cardinality")
    if orig != ROW or [r["index"] for r in ROW] != list(range(56)):
        fail("manifest order")
    for invert, key in [(False,"fuses_blob"),(True,"not_blob")]:
        raw = "".join("CHNK|mos-fet|" + ("NOT(fuse)" if invert else "fuse") +
                      "|identity|" + r["path"] + ("|F|" if invert else "|T|") +
                      r["blob"] + "\n" for r in ROW).encode()
        oid = hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        if oid != MANIFEST[key]:
            fail("manifest Git blob mismatch: " + key)


def input_path(base, relative):
    base = base.resolve(strict=True)
    p = base / relative
    if p.is_symlink() or not p.resolve(strict=True).is_relative_to(base) or not p.is_file():
        raise OSError("not a regular file within input root")
    return p


def observe(raw, r):
    obj = b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
    oid = hashlib.sha1(obj).hexdigest()
    restored = zlib.decompress(zlib.compress(obj))
    result = {"actual_blob":oid, "sha256":hashlib.sha256(raw).hexdigest(),
              "bytes":len(raw), "identity":oid==r["blob"],
              "size_match":len(raw)==r["bytes"], "zlib_roundtrip":restored==obj}
    result["fuse"] = "T" if all(result[x] for x in
          ("identity","size_match","zlib_roundtrip")) else "F"
    return result


def read_observations(base, mode):
    if mode=="repo":
        root = subprocess.check_output(["git","-C",str(base),"rev-parse","--show-toplevel"],text=True).strip()
        head = subprocess.check_output(["git","-C",str(base),"rev-parse","HEAD"],text=True).strip()
        if Path(root).resolve()!=base.resolve() or head!=MANIFEST["source_commit"]:
            fail("checkout must be the pinned source commit")
    cached = {}
    observations = []
    for r in ROW:
        out = {"index":r["index"],"path":r["path"],"expected_blob":r["blob"],"expected_size":r["bytes"]}
        name = r["blob"] if mode=="blobs" else r["path"]
        if name not in cached:
            try:
                with input_path(base,name).open("rb") as stream:
                    # A bound also accepts one extra byte to detect excess length.
                    raw = stream.read(r["bytes"]+1)
                if len(raw)>r["bytes"]:
                    # Only a prefix was read, so report no hash for it.
                    cached[name] = {"size_match":False,"fuse":"F"}
                else:
                    cached[name] = observe(raw,r)
            except OSError:
                cached[name] = {"fuse":"U"}
        out.update(cached[name])
        observations.append(out)
    return observations


def map_cases():
    cases = []
    for values in itertools.product(GATES[2:],GATES[2:],GATES[:2],GATES[:2]):
        table = dict(zip(GATES,values))
        good = all(table[table[x]]==x for x in GATES)
        cases.append((table,good))
    return cases


def tensor_ops(xp, origins, targets, states):
    # Original values and controls are retained. Each control line is the
    # corresponding bit of the mask (origin XOR desired destination).
    control = xp.bitwise_xor(origins,targets)
    forward = origins
    for bit in range(9):
        gate = xp.bitwise_and(control, 1 << bit)
        forward = xp.bitwise_xor(forward, gate)
    reverse = forward
    for bit in reversed(range(9)):
        gate = xp.bitwise_and(control, 1 << bit)
        reverse = xp.bitwise_xor(reverse, gate)
    # Tri-state NOT is its own inverse; unknown is invariant.
    neg = xp.where(states == U, U, 1-states)
    back = xp.where(neg == U, U, 1-neg)
    # CNOT with unknown control cannot resolve an unknown schema/data result.
    tri_control = xp.asarray([F,T,U], dtype=xp.int32)
    tri_target = xp.asarray([T,T,T], dtype=xp.int32)
    tri_forward = xp.where(tri_control==U, U, xp.bitwise_xor(tri_control,tri_target))
    tri_reverse = xp.where((tri_control==U)|(tri_forward==U), U,
                           xp.bitwise_xor(tri_control,tri_forward))
    return forward, reverse, neg, back, tri_forward, tri_reverse


def execute_tensor(backend, origins, targets, states):
    import numpy as np
    args = tuple(np.asarray(x,dtype=np.int32) for x in (origins,targets,states))
    if backend=="cpu":
        chnk("backend","CPU_REFERENCE","explicit")
        return tensor_ops(np,*args)
    import jax
    import jax.numpy as jnp
    devices = jax.devices("tpu")
    local = [d for d in devices if d.platform=="tpu" and d.process_index==jax.process_index()]
    if not local:
        fail("no local TPU")
    device = local[0]
    inputs = tuple(jax.device_put(a,device) for a in args)
    with jax.default_device(device):
        fn = jax.jit(lambda a,b,c: tensor_ops(jnp,a,b,c))
        outputs = fn(*inputs)
        for a in outputs:
            a.block_until_ready()
            if not a.devices() or any(d.platform!="tpu" for d in a.devices()):
                fail("result not on TPU")
        chnk("backend","TPU","device="+str(device),"execution=T")
        return tuple(np.asarray(a) for a in outputs)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--backend",choices=("tpu","cpu"),default="tpu",
                    help="TPU is strict; cpu explicitly selects reference execution")
    inp = ap.add_mutually_exclusive_group()
    inp.add_argument("--blobs",type=Path,help="eight files named by pinned Git blob SHA")
    inp.add_argument("--repo",type=Path,help="pinned source checkout")
    ap.add_argument("--self-test",action="store_true",help="gate tests without claiming live MOS checks")
    ap.add_argument("--list",action="store_true",help="print mapped fuses without execution")
    a=ap.parse_args()
    check_manifest()
    chnk("root",MANIFEST["root"],"target="+MANIFEST["env"],"desired_backend=TPU")
    chnk("source_commit",MANIFEST["source_commit"])
    chnk("map","paths=56","unique_blobs=8","T")
    if a.list:
        for r in ROW:
            chnk("fuse",r["index"],r["path"],r["blob"],r["bytes"],"historical="+r["fuse"])
        return 0
    if not (a.blobs or a.repo or a.self_test):
        ap.error("provide --blobs, --repo, or --self-test")
    obs=None
    if a.blobs or a.repo:
        obs=read_observations(a.blobs or a.repo,"blobs" if a.blobs else "repo")
        canonical=hashlib.sha256(json.dumps(obs,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
        counts={k:sum(o["fuse"]==k for o in obs) for k in "TFU"}
        chnk("host_zlib","scope="+("8_verified_blobs_56_tree_links" if a.blobs else "56_checkout_paths"),
             *(f"{k}={v}" for k,v in counts.items()))
        chnk("canonical_sha256",canonical,"T" if canonical==MANIFEST["canonical_sha256"] else "F")
        states=["FTU".index(o["fuse"]) for o in obs]
    else:
        # Historical status supplies no assertion about live input bytes.
        states=[U]*56
        chnk("host_zlib","U","NOT_EXECUTED")
    cases=map_cases()
    failed=[(i,table) for i,(table,good) in enumerate(cases) if not good]
    import numpy as np
    origins=np.array([[g for g in GATES] for _ in failed],dtype=np.int32)
    targets=np.array([[table[g] for g in GATES] for _,table in failed],dtype=np.int32)
    states=np.asarray(states,dtype=np.int32)
    f,b,n,back,tri,tri_back=execute_tensor(a.backend,origins,targets,states)
    chnk("original_maps","16","T=2","F=14")
    if len(failed)!=14 or not np.array_equal(f,targets) or not np.array_equal(b,origins):
        fail("CNOT round-trip")
    for idx,(i,table) in enumerate(failed):
        chnk("CNOT",f"map={i+1}","|".join(f"{x:o}->{y:o}->{z:o}" for x,y,z in
             zip(origins[idx],f[idx],b[idx])),"original_round_trip=F","preserved_control=T","reverse=T")
    chnk("CNOT","maps=14","pairs=56","reverse=T")
    if not np.array_equal(back,states): fail("NOT involution")
    chnk("NOT","rows=56", "T="+str(int((n==T).sum())), "F="+str(int((n==F).sum())),
         "U="+str(int((n==U).sum())), "reverse=T")
    if tri.tolist()!=[T,F,U] or tri_back.tolist()!=[T,T,U]:fail("tri-state CNOT")
    chnk("schema","U","CNOT(U)=U","unresolved_reference=/schemas/HLGlobalStats.json")
    if obs is not None:
        for o in obs:
            if o["fuse"]!="T":
                chnk("unresolved_fuse",o["path"],o["fuse"],"CNOT_cannot_certify_input")
    chnk("ELS_RUNTIME","U","external_binding_not_verified")
    return 0 if obs is None or all(o["fuse"]=="T" for o in obs) else 2

if __name__=="__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ImportError, OSError, ValueError) as e:
        chnk("STOP",type(e).__name__,str(e).replace("\n"," ")[:200])
        sys.exit(2)
