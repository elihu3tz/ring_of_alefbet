#!/usr/bin/env python3
import hashlib,json,subprocess,sys,base64
repo=sys.argv[1]
def g(*args):
    return subprocess.check_output(["git","-C",repo,*args])
ref="refs/heads/sch-k3/http-axis"
tip=g("rev-parse",ref).decode().strip()
parent=g("show","-s","--format=%P",tip).decode().strip()
assert parent=="6011c9047a523b62d8e587ae57b632cb437fc7c9"
old=g("show",parent+":events.jsonl")
new=g("show",tip+":events.jsonl")
assert new.startswith(old)
assert int(g("rev-list","--count",ref))==25
prev="0"*64
for i,line in enumerate(new.splitlines(),1):
    e=json.loads(line)
    assert e["x"]==i and e["previous_sha256"]==prev
    h=e.pop("sha256")
    raw=json.dumps(e,ensure_ascii=False,sort_keys=True,
                   separators=(",",":")).encode()
    assert hashlib.sha256(raw).hexdigest()==h
    prev=h
assert e["register"]["status"]=="8093"
assert base64.b85decode(e["register"]["status_base85"])==b"\x80\x93"
print("COMMITS=25; SHA256_CHAIN=25/25; BIT15_403=T")
