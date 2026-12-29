# bit15.py NOTE -- $status and 255-$status as two words of BIT15.md: tag 1, reserved 000, STATUS 4 bits, EXIT 8 bits (the owner, 02:51Z). STATUS = value mod 15, EXIT = value.
# 255 = 17*15, so 254, 255, 256 give STATUS 14, 0, 1: 256 is 0x8100 and 0 is 0x8000, though both have EXIT 0.
# The bit is not stored: the ratio of the two words decides it (02:52Z: "כשההכרעה לפי יחס hex6/hex8=hex7 או יחס הפוך וככה נקבע הביט"):
# first < second = forward (hex6/hex8) = 0 | first > second = reverse (hex8/hex6) = 1. So no turn is counted and pairs can come in any order.
# A $status over 127 would read as its own mirror (255 as a closed pair), so it is not written: 125.
import sys,pathlib,random; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent)); import ways as W
def enc(v): return 0x8000|v%15<<8|v&255
def dec(w):
    if w&0xF000!=0x8000: return None
    s,e=w>>8&15,w&255
    return e if s==e%15 else 256 if (s,e)==(1,0) else None
def write(a,b,n,c):          # a, b: the $status of the two ways; n: 254, 255 or 256; c: the side in this turn
    if max(a,b)>127: return None
    return (enc(n-a),enc(b)) if c else (enc(a),enc(n-b))
def read(p):                 # -> (bit, word); 125 for a word that does not hold
    x,y=map(dec,p)
    if None in(x,y) or x==y: return None,"stops"
    bit=int(x>y); lo,hi=(y,x) if bit else (x,y)
    return bit,"stops" if lo or hi not in(254,255,256) else "closed" if hi==255 else "goes on"
if __name__=="__main__":
    note=pathlib.Path(sys.argv[1]).read_bytes(); bad=0; rows=[]
    def say(k,ok,t): global bad; bad|=not ok; print(f"CHNK|bit15|{k}|{t}|{'==' if ok else '!='}")
    r=[v for v in range(257) if dec(enc(v))==v]; say("words",len(r)==257 and len({enc(v) for v in r})==257,f"{len(r)}/257 values come back")
    for case in("ok","note","gone"):
        d,o,want=W.make(note)
        if case!="ok": W.change(d,o,note,case=="gone")
        a,b=W.status(W.A,d,want),W.status(W.B,d,want)
        for n in(254,255,256):
            for c in(0,1):
                p=write(a,b,n,c); e="stops" if case!="ok" else "closed" if n==255 else "goes on"; rows.append((p,c,e))
                say(case,read(p)==(c,e),f"base={n}|{p[0]:04X} {p[1]:04X}|{'hex8/hex6' if c else 'hex6/hex8'}|bit={read(p)[0]}|{read(p)[1]}")
    q=rows*8; random.Random(1).shuffle(q); k=sum(read(p)==(c,e) for p,c,e in q); say("shuffled",k==len(q),f"{k}/{len(q)} pairs read with no place and no turn")
    z=[p for p,_,e in rows if e=="closed"]; f=[read((p[0]^(1<<i&0xFFFF),p[1]^(1<<i>>16)))[1] for p in z for i in range(32)]; say("one bit changed in a closed pair",f.count("closed")==0,f"{len(f)-f.count('closed')}/{len(f)} are not closed")
    m=sum(write(s,s,255,c) is None or read(write(s,s,255,c))==(c,"stops" if s else "closed") for s in range(256) for c in(0,1)); say("every $status 0..255, both sides",m==512,f"{m}/512, over 127 is not written")
    sys.exit(125 if bad else 0)
