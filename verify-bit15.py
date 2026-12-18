import hashlib,json,subprocess,sys
repo=sys.argv[1]
def g(*a):return subprocess.check_output(["git","-C",repo,*a])
ref="refs/heads/sch-k3/http-axis"
cs=g("rev-list","--reverse",ref).decode().splitlines()
prev="0"*64;prefix=b"";parent=""
for i,c in enumerate(cs,1):
    assert g("show","-s","--format=%P",c).decode().strip()==parent
    raw=g("show",c+":events.jsonl")
    assert raw.startswith(prefix)
    tail=raw[len(prefix):]
    assert tail.count(b"\n")==1
    e=json.loads(tail)
    assert e["x"]==i and e["previous_sha256"]==prev
    h=e.pop("sha256")
    assert hashlib.sha256(json.dumps(e,ensure_ascii=False,sort_keys=True,
        separators=(",",":")).encode()).hexdigest()==h
    if e["source"]["type"]=="xor_nand":
        assert e["xor"]["hex"]=="0007"
        assert e["nand_self_xor"]["hex"]=="FFF8"
    prev=h;prefix=raw;parent=c
print(f"COMMITS={len(cs)}; PREFIX=T; SHA256_CHAIN=T; DISPATCH=F")
