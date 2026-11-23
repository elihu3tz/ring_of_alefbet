#!/usr/bin/env python3
# chnk_six.py
# Six components:
# 1. CHNK messages
# 2. RDF/Turtle
# 3. DAG
# 4. AAG/NAND
# 5. F/T/U
# 6. GitHub Actions + durability artifacts
#
# Standard library only.
# Usage: python chnk_six.py

from pathlib import Path
import json
import hashlib

OUT = Path("chnk_export")
OUT.mkdir(exist_ok=True)

SHA1 = [
    "ce504b1cda5450b9ef46bd5dd0c9dd38bc548442",
    "1bedfb64cce3518f40464d62176bdd1ab8c5dd58",
    "f3e01a88967dedc2d4e445daf9bdceaa17214d80",
    "b116568a86031e6731cfcd76cc0853d95c9d9448",
    "71575b3ef17a5202f17677a4b0d0163bafbae142",
    "da47e613c01b5dfed9e759d05ae7872a79277193",
]

REPORTS = [
    ("י", "re", "3/3", "apology received; not forwarded"),
    ("מ", "got", "1/1", "own statements only"),
    ("כ", "re", "3/3", "apply=10; agree=7; amend=3; files unchanged"),
    ("ל", "ans", "3/3", "deleted=false; written=false; executed=false"),
    ("כ", "hold", "3/3", "delete requires direct authorization"),
    ("ת", "wave", "3/3", "relay=ש→ת→main; deleted=false"),
    ("ש", "query", "4/4", "tracks=no; context interrupted"),
    ("ת", "query", "3/3", "tracks=no; GSM8K=1245-1264; score=20/20"),
    ("ש", "wave", "3/3", "commit=57c9995d; pushed=false; csv=r1-r2"),
    ("ת", "wave", "3/3", "durable=false; written=false; deleted=false"),
]

def save(name, data):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(data, encoding="utf-8")
    return p

# 1. CHNK

save(
    "messages.chnk",
    "\n".join(
        "|".join(("CHNK", *row))
        for row in REPORTS
    ) + "\n"
)

# 2. RDF

rdf = """@prefix chnk: <https://example.org/chnk#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

chnk:ש
    chnk:wave chnk:ת ;
    chnk:query chnk:main ;
    chnk:localCommit chnk:shinGit ;
    chnk:continuousMemory false .

chnk:shinGit
    chnk:commitHash "57c9995d" ;
    chnk:branch "refs/exam/rows-ש" ;
    chnk:pushed false ;
    chnk:durableLocal true .

chnk:ת
    chnk:wave chnk:main ;
    chnk:storage chnk:contextOnly ;
    chnk:durable false ;
    chnk:written false ;
    chnk:deleted false ;
    chnk:score 20 ;
    chnk:total 20 ;
    chnk:examStart 1245 ;
    chnk:examEnd 1264 ;
    chnk:examType "GSM8K" .

chnk:main
    chnk:record chnk:examResultsCSV .

chnk:examResultsCSV
    chnk:containsRounds "r1-r2" ;
    chnk:missingRounds "r3-r4" .

chnk:כ
    chnk:applyAgreed 7 ;
    chnk:applyAmended 3 ;
    chnk:filesUnchanged true ;
    chnk:deleted false ;
    chnk:requiresDirectAuthorization true .

chnk:ל
    chnk:deleted false ;
    chnk:written false ;
    chnk:executed false ;
    chnk:requiresDirectAuthorization true .
"""
save("graph.ttl", rdf)

# 3. DAG

edges = [
    ("י", "main", "re"),
    ("מ", "main", "got"),
    ("כ", "main", "re"),
    ("כ", "main", "hold"),
    ("ל", "main", "ans"),
    ("ש", "ת", "wave relay"),
    ("ש", "ת", "query relay"),
    ("ש", "ת", "durable request"),
    ("ש", "main", "query"),
    ("ש", "main", "wave rows"),
    ("ת", "main", "wave"),
    ("ת", "main", "query"),
    ("ש", "shin.git", "local commit"),
    ("shin.git", "refs/exam/rows-ש", "branch"),
    ("refs/exam/rows-ש", "57c9995d", "commit"),
    ("ת", "context", "not durable"),
    ("context", "GSM8K 1245-1264", "rows"),
    ("GSM8K 1245-1264", "20/20", "reported score"),
    ("main", "exam_results.csv", "r1-r2"),
]

dag = {
    "nodes": sorted(set(
        [a for a, _, _ in edges] +
        [b for _, b, _ in edges]
    )),
    "edges": [
        {"source": a, "target": b, "label": label}
        for a, b, label in edges
    ],
    "unverified_git_objects": SHA1,
}

save("dag.json", json.dumps(dag, ensure_ascii=False, indent=2))

mermaid = ["flowchart LR"]
for i, (a, b, label) in enumerate(edges):
    mermaid.append(
        f'    n{dag["nodes"].index(a)} -->|"{label}"| '
        f'n{dag["nodes"].index(b)}'
    )
for i, name in enumerate(dag["nodes"]):
    mermaid.append(f'    n{i}["{name}"]')

save("dag.mmd", "\n".join(mermaid) + "\n")

# 4. AAG / NAND
# Two FTU inputs: f1,u1,f2,u2
# Output: f,u,gap
# 11 is normalized to U.
#
# AIGER literals:
# AND(a,b) -> even literal
# NOT(x)   -> x XOR 1

class AIG:
    def __init__(self, inputs=4):
        self.inputs = inputs
        self.next_var = inputs + 1
        self.gates = []

    def AND(self, a, b):
        out = 2 * self.next_var
        self.next_var += 1
        self.gates.append((out, a, b))
        return out

    def NOT(self, a):
        return a ^ 1

    def OR(self, a, b):
        return self.NOT(
            self.AND(self.NOT(a), self.NOT(b))
        )

    def NAND(self, a, b):
        return self.NOT(self.AND(a, b))

    def norm(self, f, u):
        odd = self.AND(f, u)
        nf = self.AND(f, self.NOT(odd))
        nu = self.OR(u, odd)
        return nf, nu

    def export(self, outputs):
        m = self.next_var - 1
        lines = [f"aag {m} {self.inputs} 0 {len(outputs)} {len(self.gates)}"]
        lines += [str(2 * i) for i in range(1, self.inputs + 1)]
        lines += [str(o) for o in outputs]
        lines += [
            f"{out} {a} {b}"
            for out, a, b in self.gates
        ]
        lines += ["c", "CHNK FTU reducer; 11 -> U"]
        return "\n".join(lines) + "\n"

aig = AIG()
f1, u1, f2, u2 = 2, 4, 6, 8

nf1, nu1 = aig.norm(f1, u1)
nf2, nu2 = aig.norm(f2, u2)

f = aig.OR(nf1, nf2)
u = aig.OR(nu1, nu2)
gap = aig.AND(f, u)

save("ftu.aag", aig.export([f, u, gap]))

# 5. F/T/U

FTU = {
    "T": (0, 0),
    "U": (0, 1),
    "F": (1, 0),
}

def nand(a, b):
    return 1 - (a & b)

def NOT(a):
    return nand(a, a)

def AND(a, b):
    return NOT(nand(a, b))

def OR(a, b):
    return nand(NOT(a), NOT(b))

def norm(f, u):
    odd = AND(f, u)
    return AND(f, NOT(odd)), OR(u, odd)

def reduce_ftu(replies):
    if not replies:
        return {"state": "U", "f": 0, "u": 1, "gap": 0}

    af = au = 0
    for f, u in replies:
        nf, nu = norm(f, u)
        af = OR(af, nf)
        au = OR(au, nu)

    state = "F" if af else "U" if au else "T"
    return {
        "state": state,
        "f": af,
        "u": au,
        "gap": AND(af, au),
    }

facts = {
    "reported_score": "T",
    "remote_git_commit_verified": "U",
    "remote_durability": "U",
    "rounds_3_4_present": "U",
    "deletion_authorized": "F",
}

result = reduce_ftu([FTU[v] for v in facts.values()])

save(
    "ftu.json",
    json.dumps(
        {"facts": facts, "aggregate": result},
        ensure_ascii=False,
        indent=2
    )
)

# 6. GitHub Actions
# Windows only; no Ubuntu.
# Reports are archived, not treated as verified results.

workflow = """name: CHNK DAG FTU

on:
  workflow_dispatch:
  push:
    paths:
      - 'chnk_export/**'
      - '.github/workflows/chnk.yml'

permissions:
  contents: read

jobs:
  export:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'

      - name: Generate CHNK exports
        shell: pwsh
        run: python chnk_six.py

      - name: Upload DAG RDF AAG FTU
        uses: actions/upload-artifact@v4
        with:
          name: chnk-six
          path: chnk_export/
          if-no-files-found: error
"""
save(".github/workflows/chnk.yml", workflow)

manifest = {
    "format": "CHNK-SIX",
    "version": 1,
    "components": [
        "CHNK",
        "RDF",
        "DAG",
        "AAG",
        "FTU",
        "GitHub Actions",
    ],
    "sha1_references": SHA1,
    "commit_reported": "57c9995d",
    "pushed_reported": False,
    "durable_verified": False,
    "deletion_performed": False,
}

save(
    "manifest.json",
    json.dumps(manifest, ensure_ascii=False, indent=2)
)

for path in sorted(OUT.rglob("*")):
    if path.is_file():
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        print(f"{digest}  {path}")
