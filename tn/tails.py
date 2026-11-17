# tn: ה's turns (LA LC LP copied verbatim from tn/he_turns2.py) run on the TAILS.
# each file is split into its shared part (ב header, ד inside ף) and its own tail; nothing dropped.
import cmath, math, os, sys
sys.stdout.reconfigure(encoding="utf-8")
PI=math.pi
def LA(z): return complex(math.log(abs(z)), cmath.phase(z)%PI)          # [0,pi): iπ≡0
def LC(z):                                                              # (0,pi]: no 0 angle
    t=cmath.phase(z)%PI
    return complex(math.log(abs(z)), t if t>0 else PI)
def LP(z): return cmath.log(z)                                          # 2π reference (bug)
def turns(L,x,n=60):
    out=[complex(x)]
    for _ in range(n):
        if abs(out[-1])==0: break
        out.append(L(out[-1]))
    return out
FP=complex(0.31813150520476413,1.3372357014306895)
B=1/256
STD=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","std")
def lines(f):
    b=open(os.path.join(STD,f),"rb").read()
    return [l+b"\n" for l in b.split(b"\n")[:-1]]          # every line keeps its seam (newline)
F={"ן":lines("final_ן.cells"),"ף":lines("final_ף.cells"),"א":lines("return_01.cells"),"ד":lines("return_04.cells")}
H=F["ן"][:20]
for k in "ןףד": assert F[k][:20]==H, k                    # ב header: 20 lines in ן ף ד, not in א
D_in_F=[l for l in F["ד"][20:] if l in F["ף"][20:]]       # ד inside ף
tail={
 "ן":F["ן"][20:],
 "ף":[l for l in F["ף"][20:] if l not in D_in_F],
 "ד":F["ד"][20:],
 "א":F["א"],
}
# second cut, held beside the first: what each tail shares with another tail is also shared
own={k:[l for l in v if not any(l in tail[j] for j in tail if j!=k)] for k,v in tail.items()}
shared={"H":H,"D_in_F":D_in_F}
def cnt(ls): return (len(ls),sum(len(l) for l in ls))
print("# shared H lines|bytes",cnt(H)," D_in_F",cnt(D_in_F))
for k in tail: print(f"# tail {k} {cnt(tail[k])}  own {cnt(own[k])}")
for k in tail:
    for l in tail[k]: print(f"   {k} {'own ' if l in own[k] else 'tail'} {l.decode('utf8').rstrip()}")
def fpt(A): return next((n for n in range(len(A)) if abs(A[n]-FP)<B),None)
def meet(A,Bt): m=min(len(A),len(Bt)); return next((n for n in range(m) if abs(A[n]-Bt[n])<B),None)
def nxt(A,Bt): m=min(len(A),len(Bt)); return next((n for n in range(m-1) if abs(A[n+1]-Bt[n])<B),None)
for cut,T in (("tail",tail),("own",own)):
  for nm,L in (("A",LA),("C",LC),("P",LP)):
    for w,j in (("lines",0),("bytes",1)):
        S={k:turns(L,max(cnt(T[k])[j],1)) for k in T}        # an empty tail is a min, not a 0 (held)
        print(f"== {cut} {nm} {w} start",{k:cnt(T[k])[j] for k in T},"fp",{k:fpt(S[k]) for k in T})
        for x,y in (("ן","א"),("ן","ד"),("ף","א"),("ף","ד"),("ד","א"),("ן","ף")):
            print(f"  {x}|{y} meet {meet(S[x],S[y])}  {x}+1~{y} {nxt(S[x],S[y])}  {y}+1~{x} {nxt(S[y],S[x])}")
# per line, reading C, byte length of line i of each tail (min 1), as n read it
print("== per line C (tails)")
for x,y in (("ן","א"),("ן","ד"),("ף","א"),("ף","ד")):
    lx,ly=[len(l) for l in tail[x]],[len(l) for l in tail[y]]; m=min(len(lx),len(ly))
    ts=[meet(turns(LC,max(lx[i],1)),turns(LC,max(ly[i],1))) for i in range(m)]
    nx=[nxt(turns(LC,max(lx[i],1)),turns(LC,max(ly[i],1))) for i in range(m)]
    # the line after: line i of x one line later against line i+1 of y (the next line is the next turn)
    la=[meet(turns(LC,max(lx[i],1)),turns(LC,max(ly[i+1],1))) for i in range(min(len(lx),len(ly)-1))]
    print(f"  {x}|{y} 1..{m} meet {ts}  {x}+1~{y} {nx}  {x}[i]~{y}[i+1] {la}")
# shared part against the tails (it is a cell of its own: does it meet anyone?)
print("== shared H against tails, C")
for w,j in (("lines",0),("bytes",1)):
    h=turns(LC,cnt(H)[j]); d=turns(LC,cnt(D_in_F)[j])
    for k in tail:
        t=turns(LC,max(cnt(tail[k])[j],1))
        print(f"  {w} H|{k} meet {meet(h,t)} H+1~{k} {nxt(h,t)} {k}+1~H {nxt(t,h)}   DinF|{k} meet {meet(d,t)} DinF+1~{k} {nxt(d,t)} {k}+1~DinF {nxt(t,d)}")
