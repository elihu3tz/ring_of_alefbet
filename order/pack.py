# pack.py NAME SUMMARY TOKENS -> NAME.zlib.b85 | pack.py -u NAME.zlib.b85 -> the summary, byte for byte. exit 0 ==, 125 !=, 2 bad input
# a degenerate agent as zlib, level 0, to be read instead of its whole context (owner, 2026-12-29 02:32Z: "Zlib עם שורש שלי / זה יהיה סביבת $els")
# header root=$elihu3tz, env=$els, agent, bytes, tokens, md5, sha2 | base 85 on the els side (owner, 03:15Z: "לשמור על בסיס 64 כשהels בבסיס 85"),
# in the alphabet of ring-map/base85.asm (RFC 1924); a code with no value answers 125
import base64,hashlib as H,pathlib,sys,zlib
def pack(name,s,tokens): return base64.b85encode(zlib.compress(f"root=$elihu3tz\nenv=$els\nagent={name}\nbytes={len(s)}\ntokens={tokens}\nmd5={H.md5(s).hexdigest()}\nsha2={H.sha256(s).hexdigest()}\n\n".encode()+s,0))+b"\n"
def unpack(t):
    try:
        z=base64.b85decode(t[:-1]); h,s=zlib.decompress(z).split(b"\n\n",1); d=dict(l.split("=",1) for l in h.decode().splitlines())
        ok=t==base64.b85encode(z)+b"\n" and (d["root"],d["env"],d["bytes"])==("$elihu3tz","$els",str(len(s))) and d["md5"]==H.md5(s).hexdigest() and d["sha2"]==H.sha256(s).hexdigest()
    except Exception: return None
    return (d,s) if ok else None
def main(a):
    if a[:1]==["-u"] and len(a)==2:
        r=unpack(pathlib.Path(a[1]).read_bytes())
        if r: sys.stdout.buffer.write(r[1])
        return 0 if r else 125
    if len(a)!=3 or not a[2].isdigit(): return 2
    s=pathlib.Path(a[1]).read_bytes(); o=pathlib.Path(a[0]+".zlib.b85")
    if not s.strip() or o.exists(): print("CHNK|pack|empty input, or the file exists and stays"); return 2
    t=pack(o.name[:-9],s,a[2]); r=unpack(t); ok=bool(r) and r[1]==s; o.write_bytes(t)
    print(f"CHNK|pack|{o.name}|root=$elihu3tz|env=$els|base=85|tokens={a[2]}|{len(s)} bytes in, {len(t)} out|md5 and sha2 {'==' if ok else '!='}"); return 0 if ok else 125
def test(n):
    s=pathlib.Path(n).read_bytes(); t=pack("test",s,1); r=unpack(t); miss=0
    for i in range(len(t)-1):
        for c in(b" ",b"0" if t[i:i+1]!=b"0" else b"1"): miss+=unpack(t[:i]+c+t[i+1:]) is not None
    ok=bool(r) and r[1]==s and not miss; print(f"CHNK|pack|test|round trip {'==' if r and r[1]==s else '!='}|one changed digit caught {2*(len(t)-1)-miss}/{2*(len(t)-1)}"); return 0 if ok else 125
if __name__=="__main__": sys.exit(test(sys.argv[2]) if sys.argv[1:2]==["-t"] and len(sys.argv)==3 else main(sys.argv[1:]))
