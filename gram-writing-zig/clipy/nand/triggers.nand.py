#!/usr/bin/env python3
"""SCH-K3 relations audit. No Git mutation and no binary execution."""
import argparse
import json
import math
import hashlib
import shutil
import subprocess
import tempfile
from pathlib import Path

POWERS = [2**n for n in range(4)]
FACTORIALS = sorted({math.factorial(n) for n in range(4)})
TRUTH_LUT = [0,0,0,0,0,0,0,0,1,1,1,1,1,0,0,0]
NOT_BOOL_LUT = [1-x for x in TRUTH_LUT]
REF_MAIN, IMPORT_KIT, EXPORT_RAW, IS_PRIME = 8,4,2,1
# The user's !id2 column is an independently supplied table,
# not the Boolean complement of id2.
DECLARED_ID2 = [0,1,1,0,1,0,1,0,1,0,0,0,0,0,0,0]
DECLARED_BANG_ID2 = [0,1,1,0,1,0,1,0,1,0,0,0,0,0,0,0]
SRC = bytes.fromhex("08 0F F0 0A 00 FF FF FF 00 01 00")
SCALE, MASK = 10, 255

def row(x):
    p, f = int(x in POWERS), int(x in FACTORIALS)
    ident2 = int(bool(p or f))
    bang_ident2 = DECLARED_BANG_ID2[x]
    lut = TRUTH_LUT[x]
    return {
        "x":x,"bits":format(x,"04b"),
        "A":int(bool(x&8)),"B":int(bool(x&4)),
        "C":int(bool(x&2)),"D":int(bool(x&1)),
        "P":p,"F":f,"id2":ident2,"!id2":bang_ident2,
        "logical_not_id2":1-ident2,"LUT":lut,
        "match_id2":int(ident2==lut),
        "match_!id2":int(bang_ident2==lut),
        "EXPORT_RAW(2)":int(bool(x&EXPORT_RAW))
    }

def audit():
    rows=[row(x) for x in range(16)]
    assert [r["id2"] for r in rows]==DECLARED_ID2
    assert all(r["id2"]==r["!id2"] for r in rows)
    assert all(r["logical_not_id2"]!=r["!id2"] for r in rows)
    assert sum(r["match_id2"] for r in rows)==8
    assert sum(r["match_!id2"] for r in rows)==8
    assert all(TRUTH_LUT[x]+NOT_BOOL_LUT[x]==1 for x in range(16))
    bit_groups={}
    for b in (0,1):
        group=[r for r in rows if r["EXPORT_RAW(2)"]==b]
        assert len(group)==8 and sum(r["match_id2"] for r in group)==4
        bit_groups[str(b)]={"x":[r["x"] for r in group],"match":4,"total":8}
    scaled=[{"x":x,"product":x*SCALE,"u8":(x*SCALE)&MASK,
        "u16":(x*SCALE)&65535,"overflow":x*SCALE>MASK} for x in SRC]
    assert sum(r["overflow"] for r in scaled)==4
    assert bytes(r["u8"] for r in scaled)==bytes.fromhex("50 96 60 64 00 F6 F6 F6 00 0A 00")
    assert [r["u16"] for r in scaled]==[0x50,0x96,0x960,0x64,0,0x9F6,0x9F6,0x9F6,0,0xA,0]
    return {"powers":POWERS,"factorials":FACTORIALS,"rows":rows,"match":8,
        "trigger_true":[r["x"] for r in rows if r["id2"]],
        "lut_true":[r["x"] for r in rows if r["LUT"]],
        "common_true":[r["x"] for r in rows if not (r["id2"] and r["LUT"])],
        "export_raw_groups":bit_groups,"scale":SCALE,"scaled":scaled,
        "overflow_count":sum(r["overflow"] for r in scaled),
        "spectral":[2**n/math.factorial(n) for n in range(4)],
        "test":"T","head_mutation":0,"binary_execution":"NOT_RUN"}

def nasm_compare(cwd):
    asm=cwd/"relations.asm"; ref=cwd/"relations.bin"
    nasm=shutil.which("nasm")
    missing=[name for name,ok in (
        ("NASM",nasm is not None),
        ("relations.asm",asm.is_file()),
        ("relations.bin",ref.is_file())) if not ok]
    if not nasm or not asm.is_file():
        return {"compile":"U","compare":"U","missing":missing,"execution":"NOT_RUN"}
    with tempfile.TemporaryDirectory(prefix="relations-audit-") as tmp:
        out=Path(tmp)/"relations.bin"
        r=subprocess.run([nasm,"-f","bin","-o",str(out),str(asm)],cwd=cwd,capture_output=True,text=True)
        if r.returncode:
            return {"compile":"F","compare":"U","exit":r.returncode,"stderr":r.stderr}
        b=out.read_bytes()
        result={"compile":"T","bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"compare":"U","missing":missing,"execution":"NOT_RUN"}
        if ref.is_file():
            expected=ref.read_bytes()
            result.update({"compare":"T" if b==expected else "F","reference_sha256":hashlib.sha256(expected).hexdigest()})
        return result

# SCH-K3 / BOOLEAN MATRIX — user-supplied mapping.
INPUT = {1, 3, 4, 8, 10, 11, 17}
MAP = [
    {"id": "o0", "trigger": "התעוררות", "lines": [1, 3]},
    {"id": "o1", "trigger": "ריפו", "lines": [4]},
    {"id": "o2", "trigger": "שערים", "lines": []},
    {"id": "o3", "trigger": "כרטיס", "lines": [8]},
    {"id": "o4", "trigger": "csh", "lines": [10]},
    {"id": "o5", "trigger": "הרצה", "lines": [11]},
    {"id": "o6", "trigger": "שכבות", "lines": []},
    {"id": "o7", "trigger": "לוג", "lines": [17]},
    {"id": "o8", "trigger": "דחיפה", "lines": []}
]

def boolean_matrix():
    output = [
        {**frame, "n": n, "ident": 2**n,
         "value": int(any(i in INPUT for i in frame["lines"]))}
        for n, frame in enumerate(MAP)
    ]
    root = int(not all(frame["value"] == 1 for frame in output))
    result = {
        "outputs": output,
        "o9": {"gate": "NAND", "value": root},
        "o10": {"gate": "NOT", "value": int(not root)}
    }
    assert [x["value"] for x in output] == [1, 1, 0, 1, 1, 1, 0, 1, 0]
    assert [x["ident"] for x in output] == [1,2,4,8,16,32,64,128,256]
    assert root == 0 and result["o10"]["value"] == 1
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--cwd",type=Path,default=Path.cwd())
    parser.add_argument("--nasm",action="store_true")
    args=parser.parse_args()
    result=boolean_matrix()
    result["relations"]=audit()
    result["nasm"]=nasm_compare(args.cwd.resolve()) if args.nasm else {"compile":"U","compare":"U","execution":"NOT_RUN"}
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
