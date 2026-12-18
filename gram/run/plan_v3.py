# SPDX-License-Identifier: Apache-2.0
# Deterministic runner for meta/inputs/gram-logic.jsonl (Elihu's plan). Run: python3 -I run/plan.py
# Reads only the plan file and git objects. Where the plan gives no rule: F with the flow number. U only where the plan itself says U.
# v3: the runner never writes T; where the plan says "then", it writes the plan's own word.
# Elihu: "כל מה שלא הגדרתי יהיה F כי סוכן לא יודע להגדיר T וגם לא לומד"
# Plumbing only; refs are created only if absent; nothing is deleted or overwritten.
import json, os, subprocess, sys, time, math, functools
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GD = W + "/.git"; Z = "0" * 40
ENV = dict(os.environ, GIT_DIR=GD, GIT_WORK_TREE=W, GIT_AUTHOR_NAME="elihu3tz", GIT_AUTHOR_EMAIL="elihu3tz@gmail.com",
           GIT_COMMITTER_NAME="elihu3tz", GIT_COMMITTER_EMAIL="elihu3tz@gmail.com")
os.chdir("/tmp")
def git(*a, inp=None):
    r = subprocess.run(["git", "-c", "safe.directory=*", *a], input=inp, capture_output=True, env=ENV)
    return r.returncode, r.stdout
def out(*a, inp=None):
    rc, o = git(*a, inp=inp); return o.decode().strip() if rc == 0 else None
def utc(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
PLAN = [json.loads(l) for l in open(W + "/meta/inputs/gram-logic.jsonl", encoding="utf-8") if l.strip()]
FLOWS = {f["n"]: f for f in PLAN if f["kind"] == "flow"}
ENC = next(f for f in PLAN if f["kind"] == "enc")
REC = []
def rec(item, n, val, why): REC.append({"item": item, "flow": n, "value": val, "why": why})
def stage(d):
    d.update(utc=utc(), seconds_left=1797533100 - int(time.time()))
    open(W + "/logs/stages.jsonl", "a", encoding="utf-8").write(json.dumps(d, ensure_ascii=False) + "\n")
stage({"stage": "plan.py", "status": "planned", "what": "run gram-logic.jsonl flows in order on every annotated object"})
# missing flow numbers
for n in range(0, max(FLOWS) + 1):
    if n not in FLOWS: rec("*", n, "F", "flow not in plan (not defined by Elihu = F)")
# flow 0
f0 = FLOWS[0]; grant = out("rev-parse", "-q", "--verify", "refs/grant/01")
if not grant: rec("*", 0, "U", f0["else"]); go = False
else: rec("*", 0, f0["then"], "plan flow 0 then"); go = True
# items: every object annotated in any refs/notes/*
items = []
for nref in (out("for-each-ref", "--format=%(refname)", "refs/notes") or "").splitlines():
    for line in (out("ls-tree", nref) or "").splitlines():
        meta, name = line.split("\t"); items.append((nref, name, meta.split()[2]))
for nref, obj, noteblob in (items if go else []):
    it = f"{nref}:{obj[:8]}"
    # flow 1: note on commit -> request
    if out("cat-file", "-t", obj) != "commit": rec(it, 1, "U", FLOWS[1]["else"] + " (annotated object is not a commit)"); continue
    rec(it, 1, FLOWS[1]["then"], "plan flow 1 then")
    # flow 2: key = hash(commit:path); path must be given by the note
    note = out("cat-file", "-p", noteblob) or ""
    path = next((l.split(":", 1)[1].strip() for l in note.splitlines() if l.startswith("path:")), None)
    if not path: rec(it, 2, "F", "path for hash(commit:path) not given in the note (not defined by Elihu = F)"); continue
    key = out("rev-parse", f"{obj}:{path}")
    if not key: rec(it, 2, "F", "no object at commit:path (not defined by Elihu = F)"); continue
    if out("rev-parse", "-q", "--verify", f"refs/keep/{key}"): rec(it, 2, "F", FLOWS[2]["then"]); continue
    rec(it, 2, "keep", "plan flow 2 do"); rec(it, 3, FLOWS[3]["state"], "plan flow 3 state")
stage({"stage": "plan.py", "status": "done", "what": f"{len(items)} annotated objects, {len(REC)} records"})
body = json.dumps({"plan_blob": out("hash-object", W + "/meta/inputs/gram-logic.jsonl"), "utc": utc(), "records": REC}, ensure_ascii=False, indent=1)
b = out("hash-object", "-w", "--stdin", inp=body.encode())
ref = "refs/run/plan_v3/" + utc().replace(":", "")
created = git("update-ref", ref, b, Z)[0] == 0 if not out("rev-parse", "-q", "--verify", ref) else False
print(body); print(f"RUN-RECORD {ref}={b} created={created}")
