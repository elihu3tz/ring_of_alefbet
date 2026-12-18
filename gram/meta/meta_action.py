# SPDX-License-Identifier: Apache-2.0
"""Meta-repo action: the system that holds the per-file repos (repos/INDEX).

Every value comes from one of three sources, each pinned by hash:
  src/          the sources of truth (HEAD.git anchor checked by gram_layers)
  inputs/SCH-LEDGER.ymlc.pack     the YMLC activation spec (CTX, REG, LEDGER, PLUMBING)
  inputs/layer-cache.h8 3         the HDF5 cache (lean / layer / layer-2 groups)
Nothing here assigns a value. A field the pack leaves as U is printed as U.
Read-only: no git object, ref, note or commit is written by this file.

  python3 meta/meta_action.py anchors    hashes of every source and every cross-match
  python3 meta/meta_action.py values     every pack value with its path; U stays U
  python3 meta/meta_action.py conflicts  places where two sources disagree (not resolved)
  python3 meta/meta_action.py boundary [--commit|--execute]
"""
import hashlib, os, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
GRAM = os.path.dirname(HERE)
PACK = os.path.join(HERE, "inputs", "SCH-LEDGER.ymlc.pack")
CACHE = os.path.join(HERE, "inputs", "layer-cache.h8 3")
ACTION = os.path.join(HERE, "inputs", "SCH-LEDGER.action.yml")
PINNED = {  # sha256 of the files exactly as uploaded
    PACK: "de4b2c53961b423503287230e120f919fa99c90dcbcbda02b51ceb5270e58409",
    CACHE: "257fa60ab0204f319d6769410165c3f042da31fc7cd9f80fa2656ca5d524bd99",
    ACTION: "ab9e31457c0e247ce814f85d06cd773800e28d4bd5ac8240fe4fee5c69aefbf1",
}

def sha256(b): return hashlib.sha256(b).hexdigest()
def oid(b): return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
def rd(p): return open(p, "rb").read()

def check_pins():
    for p, want in PINNED.items():
        got = sha256(rd(p))
        if got != want:
            sys.exit(f"PIN changed: {os.path.relpath(p, GRAM)} {got} != {want}")
    sys.path.insert(0, GRAM)
    import gram_layers
    gram_layers.check_anchor(GRAM)

def load_pack():
    import yaml
    return yaml.safe_load(rd(PACK))

def open_cache():
    import h5py
    f = h5py.File(CACHE, "r")
    return f, f[f.attrs["root"]]

def truth_blobs():
    out = {}
    for d in ("src", "root", "assert"):
        for n in sorted(os.listdir(os.path.join(GRAM, d))):
            out.setdefault(oid(rd(os.path.join(GRAM, d, n))), []).append(f"{d}/{n}")
    return out

def anchors():
    check_pins()
    print("SOURCE\tPATH\tSHA256\tGIT_BLOB")
    for p in (PACK, CACHE):
        b = rd(p); print(f"input\t{os.path.relpath(p, GRAM)}\t{sha256(b)}\t{oid(b)}")
    tb = truth_blobs()
    for o, paths in sorted(tb.items(), key=lambda x: x[1]):
        print(f"truth\t{','.join(paths)}\t{sha256(rd(os.path.join(GRAM, paths[0])))}\t{o}")
    f, m = open_cache()
    import h5py
    bad = 0; n = 0
    for name, d in m["objects"].items():
        raw = zlib.decompress(bytes(d[()])); n += 1
        if hashlib.sha1(raw).hexdigest() != name or sha256(bytes(d[()])) != d.attrs["sha256"]:
            bad += 1
    print(f"cache\tobjects\t{n} objects, {bad} failing\t-")
    def walk(g, path):
        for k, v in g.items():
            if isinstance(v, h5py.Dataset):
                b = bytes(v[()]); o = oid(b)
                ok = sha256(b) == v.attrs.get("sha256") and v.attrs.get("oid", o) == o
                tag = "cache=truth:" + ",".join(tb[o]) if o in tb else "cache"
                print(f"{tag}\t{path}/{k}\t{sha256(b)}\t{o}{'' if ok else '  HASH MISMATCH'}")
            else:
                walk(v, f"{path}/{k}")
    for grp in ("code", "linked"):
        walk(m[grp], grp)
    pk = load_pack()
    for bk in pk["ledger"]["buckets"]:
        e = bk["entries"]; j = e["mos.fet"]["bytes"]; x = e["fet.mos"]["bytes"]
        gb = bk["gitblob"]["payload"]; z = zlib.decompress(bk["zlib"]["bytes"])
        print(f"pack\tledger.{bk['id']}.concat\t{j + x == gb}\t{oid(gb)}")
        print(f"pack\tledger.{bk['id']}.zlib_restore\t{z == b'blob %d\0' % len(gb) + gb}\t-")
    k = pk["gitkeep"]["payload"]
    print(f"pack\tgitkeep.prefix\t{oid(k).startswith(pk['gitkeep']['expected_sha1_prefix'])}\t{oid(k)}")
    f.close()

def values():
    check_pins()
    def walk(x, path):
        if isinstance(x, dict):
            for k, v in x.items(): walk(v, f"{path}.{k}" if path else str(k))
        elif isinstance(x, list) and not all(isinstance(i, (int, float, str)) for i in x):
            for i, v in enumerate(x): walk(v, f"{path}[{i}]")
        elif isinstance(x, bytes):
            print(f"{path}\t<{len(x)} bytes, blob {oid(x)}>")
        else:
            print(f"{path}\t{x}")
    walk(load_pack(), "")

def conflicts():
    check_pins()
    pk = load_pack(); f, m = open_cache()
    O = m["objects"]
    def obj(s):
        h, b = zlib.decompress(bytes(O[s][()])).split(b"\0", 1); return h, b
    def tree(s):
        b = obj(s)[1]; out = {}; i = 0
        while i < len(b):
            sp = b.index(b" ", i); nul = b.index(b"\0", sp)
            out[b[sp + 1:nul].decode()] = b[nul + 1:nul + 21].hex(); i = nul + 21
        return out
    refs = dict(l.split()[::-1] for l in bytes(m["refs/packed-refs"][()]).decode().splitlines() if not l.startswith("#"))
    for c in pk["ctx"]["commits"]:
        ref = "refs/comm/" + ("json" if c["id"] == "COMMIT_JSON" else "xml")
        sha = refs.get(ref, "-")
        msg = obj(sha)[1].split(b"\n\n", 1)[1].decode().strip() if sha in O else "-"
        print(f"{c['id']}\tpack oid={c['oid']}\tcache {ref}={sha} message={msg!r}")
    note_pack = oid(pk["gitnote"]["payload"])
    t = tree(obj(refs["refs/comm/json"])[1].split()[1].decode())
    print(f"GITNOTE\tpack blob={note_pack}\tcache blob={t.get('GITNOTE')}\tsame={note_pack == t.get('GITNOTE')}")
    a = m["comm"].attrs
    print(f"bucket_selection\tpack={pk['ledger']['bucket_selection']}\tcache status.json={list(a['status.json'])} status.xml={list(a['status.xml'])}")
    print(f"reg.presence\tpack={pk['ctx']['reg']['presence']}\tcache inner.independent={a['inner.independent']} inner.shared={a['inner.shared']}")
    print(f"affine\tpack sequence_state={pk['ctx']['affine_protocol']['sequence_state']}\tcache affine={a['affine']}")
    print(f"balance\tpack weights={pk['ledger']['balance']['weights']}\tcache balance.log2={a['balance.log2']}")
    lk = m["linked/links/HEAD/SCH-OBSERVE-adapted.smtv"].attrs["oid"]
    tb = truth_blobs()
    print(f"label\tcache linked/links/HEAD/SCH-OBSERVE-adapted.smtv\tholds blob {lk} = {','.join(tb.get(lk, ['?']))}")
    f.close()

def boundary(args):
    check_pins()
    b = load_pack()["boundary"]
    for k, v in b.items(): print(f"boundary.{k}\t{v}")
    blocked = ("--commit" in args and (b["commit_creation"] == "NOT_RUN" or not b["git_write"])) or \
              ("--execute" in args and b["execution"] == "NOT_RUN")
    if blocked:
        print("BLOCKED by the pack's boundary: needs Elihu's explicit approval"); sys.exit(3)

def _main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "anchors"
    if cmd == "run-action":
        return run_action(sys.argv[2])
    {"anchors": anchors, "values": values, "conflicts": conflicts}.get(cmd, lambda: boundary(sys.argv[2:]))() \
        if cmd != "boundary" else boundary(sys.argv[2:])


# ---------------------------------------------------------------------------
# run-action: recompute every field of an expected-results file (SCH-LEDGER.action.yml)
# from the pack bytes, then compare field by field. Read-only.
# Each READING below is a place where the sources leave the method open; they are
# printed with the result so nothing is decided silently.
READINGS = [
    "R1 the attached action file is a list of expected results; each field is recomputed and compared",
    "R2 exists_in_repo is checked against the stack's cache repo (layer-cache objects); gram main is shown beside it",
    "R3 bucket NOT_FOUND is the pack bucket whose status.code is 404 (pack id '404')",
    "R4 json==xml compares JSON status/code with XML text/code attribute",
    "R5 plumbing read DONE / write NOT_DONE and boundary execution READ_ONLY describe this run",
]

def _TF(x): return "T" if x else "F"

def _vec(s):
    import re
    return [[int(v) for v in m.split(",")] for m in re.findall(r"\[([-\d,]+)\]", s)]

def compute():
    import json, re, xml.etree.ElementTree as ET
    import z3
    raw = rd(PACK); pk = load_pack(); f, m = open_cache(); O = m["objects"]
    in_cache = lambda o: o in O
    gram_objs = set()
    for dp, _, fns in os.walk(os.path.join(GRAM, ".git", "objects")):
        for fn in fns:
            if len(fn) == 38: gram_objs.add(os.path.basename(dp) + fn)
    R = {}
    R["pack"] = {"sha256": sha256(raw), "bytes": len(raw), "format": pk["format"]}
    c = pk["ctx"]; cm = c["commits"]
    b = [x["basis"] for x in cm]
    dot = lambda u, v: sum(i * j for i, j in zip(u, v))
    R["ctx"] = {
        "commits": [x["id"] for x in cm],
        "distinct_ids": _TF(len({x["id"] for x in cm}) == len(cm)),
        "parents_empty": _TF(all(x["parent"] == [] for x in cm)),
        "inner": dot(b[0], b[1]),
        "gram_matches": _TF([[dot(u, v) for v in b] for u in b] == c["orthogonality"]["gram"]),
        "commit_oid": "U" if all(x["oid"] == "U" for x in cm) else [x["oid"] for x in cm],
        "git_ancestry_verification": c["orthogonality"]["git_ancestry_verification"],
    }
    rg = c["reg"]; J = rg["present"]["swap"]; I = rg["absent"]["matrix"]
    mv = lambda A, x: [dot(r, x) for r in A]
    mm = lambda A, B: [[dot(r, col) for col in zip(*B)] for r in A]
    ej, ex = b
    R["reg"] = {
        "presence": rg["presence"],
        "application": rg["unknown"]["application"] if rg["presence"] == "U" else rg["presence"],
        "if_present": {"J*e_json": mv(J, ej), "J*e_xml": mv(J, ex),
                       "dot(e_json,J*e_xml)": dot(ej, mv(J, ex)), "J*J==I": _TF(mm(J, J) == I)},
        "if_absent": {"application": rg["absent"]["application"], "I*e_json": mv(I, ej)},
    }
    ap = c["affine_protocol"]; g = ap["balance_guard"]
    s_, d_ = _vec(g["necessary_and_sufficient_for_all_balanced_inputs"][0])
    s2, = _vec(g["necessary_and_sufficient_for_all_balanced_inputs"][1])
    def guard(A, bb): return dot(s_, mv(A, d_)) == 0 and dot(s2, bb) == 0
    concat = lambda R2, R1: (mm(R2[0], R1[0]), [p + q for p, q in zip(mv(R2[0], R1[1]), R2[1])])
    Id = (ap["identity"]["A"], ap["identity"]["b"]); Sw = (ap["swap"]["A"], ap["swap"]["b"])
    # symbolic proofs with Z3 over all real 2x2 registers
    def reg(n):
        A = [[z3.Real(f"{n}a{i}{j}") for j in range(2)] for i in range(2)]
        return A, [z3.Real(f"{n}b{i}") for i in range(2)]
    zdot = lambda u, v: sum(i * j for i, j in zip(u, v))
    zmv = lambda A, x: [zdot(r, x) for r in A]
    zg = lambda A, bb: z3.And(zdot(s_, zmv(A, d_)) == 0, zdot(s2, bb) == 0)
    A1, b1 = reg("r1"); A2, b2 = reg("r2")
    A3 = [[zdot(A2[i], [A1[0][j], A1[1][j]]) for j in range(2)] for i in range(2)]
    b3 = [p + q for p, q in zip(zmv(A2, b1), b2)]
    def proved(claim):
        sv = z3.Solver(); sv.add(z3.Not(claim)); return sv.check() == z3.unsat
    t = z3.Real("t")
    x = [t * d_[0], t * d_[1]]
    R["affine"] = {
        "guard_identity": _TF(guard(*Id)), "guard_swap": _TF(guard(*Sw)),
        "swap_o_swap==identity": _TF(concat(Sw, Sw) == Id),
        "identity_o_swap==swap": _TF(concat(Id, Sw) == Sw),
        "guard_closed_under_concat": _TF(proved(z3.Implies(z3.And(zg(A1, b1), zg(A2, b2)), zg(A3, b3)))),
        "balanced_input_stays_balanced": _TF(proved(z3.Implies(zg(A1, b1), zdot(s2, [p + q for p, q in zip(zmv(A1, x), b1)]) == 0))),
        "registers": len(ap["registers"]), "sequence_state": ap["sequence_state"],
        "register_execution": g["unverified_register_execution"],
    }
    L = pk["ledger"]; rx = L["regex"]
    B = {}
    for bk in L["buckets"]:
        e = bk["entries"]; j = e["mos.fet"]["bytes"]; xm = e["fet.mos"]["bytes"]
        jd = json.loads(j); xe = ET.fromstring(xm)
        gb = bk["gitblob"]; z = bk["zlib"]; restored = zlib.decompress(z["bytes"])
        code = bk["status"]["code"]
        name = "NOT_FOUND" if code == 404 else bk["id"]
        o = oid(gb["payload"])
        B[name] = {
            "code": code, "json_parses": "T", "xml_parses": "T",
            "json==xml": _TF(str(jd["status"]) == xe.text and str(jd["code"]) == xe.attrib["code"]),
            "status_regex": _TF(bool(re.match(rx["status"], str(code)))),
            "payload==CONCAT": _TF(j + xm == gb["payload"]),
            "payload_size": f"{len(gb['payload'])} declared {gb['size']}",
            "zlib_restores": _TF(restored == b"blob %d\0" % len(gb["payload"]) + gb["payload"]),
            "zlib_size": f"{len(z['bytes'])} declared {z['size']}",
            "blob_oid_computed": o, "exists_in_repo": _TF(in_cache(o)),
            "observation": bk["status"]["observation"], "radix": bk["radix"], "reg": bk["reg"],
            "_exists_in_gram": _TF(o in gram_objs),
        }
    rd_ = L["radices"]; NOT = lambda r: eval(rd_["complement"], {"__builtins__": {}}, {"r": r})
    import sympy as sp
    w1, w2 = sp.symbols("w_json w_xml", positive=True)
    eq_equiv = sp.simplify(sp.expand_log(sp.log(w1 * w2), force=False) - (sp.log(w1) + sp.log(w2))) == 0
    R["ledger"] = {
        "buckets": B,
        "filename_regex": _TF(all(re.match(rx["filename"], n) for n in ("mos.fet", "fet.mos"))),
        "bucket_selection": L["bucket_selection"],
        "radix": {f"NOT({rd_['left']})": NOT(rd_["left"]), f"NOT({rd_['right']})": NOT(rd_["right"]),
                  "involution": _TF(all(NOT(NOT(r)) == r for r in (rd_["left"], rd_["right"]))),
                  "mapping_to_buckets": rd_["mapping_to_buckets"]},
        "balance": {"invariant": L["balance"]["equations"][0].replace("=", "==", 1).replace("===", "=="),
                    "weights": "U" if all(v == "U" for v in L["balance"]["weights"].values()) else L["balance"]["weights"],
                    "evidence": L["balance"]["evidence"], "equations_equivalent": _TF(eq_equiv)},
    }
    k = pk["gitkeep"]["payload"]; n = pk["gitnote"]["payload"]
    R["gitkeep"] = {"size": len(k), "oid_computed": oid(k),
                    f"prefix_{pk['gitkeep']['expected_sha1_prefix']}": _TF(oid(k).startswith(pk["gitkeep"]["expected_sha1_prefix"])),
                    "exists_in_repo": _TF(in_cache(oid(k)))}
    R["gitnote"] = {"bytes": len(n), "oid_computed": oid(n), "exists_in_repo": _TF(in_cache(oid(n))),
                    "git_note_created": _TF(pk["gitnote"]["git_note_created"])}
    mn = pk["main"]
    R["plumbing"] = {"main": mn["type"], "Everything": mn["everything"],
                     "read": "FREE_WITH_EXISTING_PERMISSION: DONE", "write": "APPROVAL_REQUIRED: NOT_DONE",
                     "authorization": mn["authorization"]}
    bd = pk["boundary"]
    R["boundary"] = {kk: (_TF(v) if isinstance(v, bool) else v) for kk, v in bd.items()}
    R["boundary"]["execution"] = "READ_ONLY"
    f.close()
    return R

def _flat(x, p=""):
    out = {}
    if isinstance(x, dict):
        for k, v in x.items(): out.update(_flat(v, f"{p}.{k}" if p else str(k)))
    else:
        out[p] = x
    return out

def run_action(expected_path):
    import yaml
    check_pins()
    exp = yaml.safe_load(rd(expected_path))
    got = compute()
    all_ok = True
    fe = _flat({k: v for k, v in exp.items() if k != "write_request"})
    fg = _flat(got)
    # model_verification is the summary of every other check
    fe_m = fe.pop("boundary.model_verification", None)
    print("FIELD\tEXPECTED\tCOMPUTED\tRESULT")
    for k in fe:
        g = fg.get(k, "<missing>")
        ok = str(g) == str(fe[k]); all_ok &= ok
        print(f"{k}\t{fe[k]}\t{g}\t{'MATCH' if ok else 'DIFF'}")
    for k in fg:
        if k not in fe and not k.endswith("_exists_in_gram") and k != "boundary.model_verification":
            print(f"{k}\t<not in action>\t{fg[k]}\tEXTRA")
    for k in fg:
        if k.endswith("_exists_in_gram"): print(f"{k}\t-\t{fg[k]}\tINFO")
    mvv = _TF(all_ok)
    print(f"boundary.model_verification\t{fe_m}\t{mvv}\t{'MATCH' if str(fe_m) == mvv else 'DIFF'}")
    print("write_request.state\t" + str(exp.get("write_request", {}).get("state")) + "\t(not executed)\tINFO")
    for r in READINGS: print("READING\t" + r)
    if not all_ok: sys.exit(4)

if __name__ == "__main__":
    _main()
