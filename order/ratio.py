# ratio.py NOTE -- shares 1/6 gitnote(sha1), 2/3 gitkeep(sha3), 1/3 gitblob(md5) (the owner, 02:41Z); full sum 7/6, the rest over 1 is kept
import sys,hashlib as H,itertools as I
from fractions import Fraction as F
w=dict(gitnote=F(1,6),gitkeep=F(2,3),gitblob=F(1,3)); ob=lambda b:b"blob %d\0"%len(b)+b
h=dict(gitnote=lambda b:H.sha1(ob(b)).hexdigest(),gitkeep=lambda b:H.sha3_256(b).hexdigest(),gitblob=lambda b:H.md5(b).hexdigest())
n=open(sys.argv[1],"rb").read(); k=f"gitnote_sha1={h['gitnote'](n)}\ngitnote_sha3={H.sha3_256(n).hexdigest()}\n".encode(); b=f"gitnote_md5={H.md5(n).hexdigest()}\ngitkeep_md5={H.md5(k).hexdigest()}\n".encode()
good=dict(gitnote=n,gitkeep=k,gitblob=b); rec={x:h[x](v) for x,v in good.items()}; full=sum(w.values()); seen={}
print("CHNK|ratio|sum",full,"|rest over 1",full-1,"|ratios",w['gitblob']/w['gitnote'],w['gitkeep']/w['gitblob'])
for bad in I.chain.from_iterable(I.combinations(w,r) for r in range(4)):
    cur={x:(b"x"+v[1:] if x in bad else v) for x,v in good.items()}
    s=sum((w[x] for x in w if h[x](cur[x])==rec[x]),F(0)); anti=sum((w[x] for x in w if h[x](cur[x])!=rec[x]),F(0))
    assert s not in seen; seen[s]=bad; print(f"CHNK|ratio|changed={'+'.join(bad) or 'none'}|A={s}|B={anti}|A+B={s+anti}|{'exit=0' if s==full else 'exit=125'}")
e=[F(1,6),F(1,3),F(1,2)]; q=[sum(e[i] for i in c) for r in range(4) for c in I.combinations(range(3),r)]
print("CHNK|ratio|distinct",len(seen),"of 8|shares that sum to 1 (1/6,1/3,1/2): distinct",len(set(q)),"of 8")
sys.exit(0 if len(seen)==8 else 125)
