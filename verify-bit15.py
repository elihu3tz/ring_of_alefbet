#!/usr/bin/env python3
import hashlib,json,subprocess,sys
repo=sys.argv[1]
def g(*a):return subprocess.check_output(["git","-C",repo,*a])
ref="refs/heads/sch-k3/http-axis"
cs=g("rev-list","--reverse",ref).decode().splitlines()
assert len(cs)==27
prev="0"*64
prefix=b""
for i,c in enumerate(cs,1):
    data=g("show",c+":events.jsonl")
    assert data.startswith(prefix)
    tail=data[len(prefix):]
    assert tail.count(b"\n")==1
    e=json.loads(tail)
    assert e["x"]==i and e["previous_sha256"]==prev
    h=e.pop("sha256")
    raw=json.dumps(e,ensure_ascii=False,sort_keys=True,
                   separators=(",",":")).encode()
    assert hashlib.sha256(raw).hexdigest()==h
    prev=h;prefix=data
assert e["register"]["status"]=="8093"
assert e["register"]["status_base85"]=="fRg"
print("COMMITS=27; PREFIX=27/27; SHA256_CHAIN=27/27; WRITE=F")
