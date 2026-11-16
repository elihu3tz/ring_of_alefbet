import cmath, math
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
pairs={"1459=1739":(1459,1739),"9A=9B":(154,155),"8A=8B":(138,139),"15|85":(15,85),
"utf8 90|80":(144,128),"lines F|A":(53,16),"bytes F|A":(3709,717),"lines F|K":(53,43),
"bytes F|K":(3709,2233),"lines D|A":(29,16),"bytes D|A":(2316,717),"lines F|TS":(53,54),"bytes F|TS":(3709,3766),
"logit 1|0":(1,1)}
for nm,L in [("A",LA),("C",LC),("P",LP)]:
    print("== reading",nm, "fixed:", turns(L,2+1j,300)[-1])
    for k,(a,b) in pairs.items():
        A=turns(L,a);Bt=turns(L,b); m=min(len(A),len(Bt))
        same=next((n for n in range(m) if abs(A[n]-Bt[n])<B),None)
        ab=next((n for n in range(m-1) if abs(A[n+1]-Bt[n])<B),None)
        fpa=next((n for n in range(len(A)) if abs(A[n]-FP)<B),None)
        fpb=next((n for n in range(len(Bt)) if abs(Bt[n]-FP)<B),None)
        print(f" {k:11s} meet:{same} a+1~b:{ab} fp(a):{fpa} fp(b):{fpb} a1..4:",
              " ".join(f"{z.real:.3f}{z.imag:+.3f}i" for z in A[1:5]),"| b1..4:"," ".join(f"{z.real:.3f}{z.imag:+.3f}i" for z in Bt[1:5]))
