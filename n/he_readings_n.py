# n: ה's three readings (LA LC LP, turns) taken from he_turns2.py up to "pairs=" (not edited), applied to n's test
import sys
src = open(sys.argv[1], encoding="utf-8").read()
exec(src[:src.index("pairs=")])
pairs = {"lines ן|א":(24,16),"bytes ן|א":(1921,717),"lines ף|א":(53,16),"bytes ף|א":(3709,717),
"lines ן|ד":(24,29),"bytes ן|ד":(1921,2316),"lines ף|ד":(53,29),"bytes ף|ד":(3709,2316),
"lines ן|ף":(24,53),"bytes ן|ף":(1921,3709)}
for nm,L in [("A",LA),("C",LC),("P",LP)]:
    print("== reading",nm)
    for k,(a,b) in pairs.items():
        A=turns(L,a);Bt=turns(L,b); m=min(len(A),len(Bt))
        same=next((n for n in range(m) if abs(A[n]-Bt[n])<B),None)
        ab=next((n for n in range(m-1) if abs(A[n+1]-Bt[n])<B),None)
        ba=next((n for n in range(m-1) if abs(Bt[n+1]-A[n])<B),None)
        fpa=next((n for n in range(len(A)) if abs(A[n]-FP)<B),None)
        fpb=next((n for n in range(len(Bt)) if abs(Bt[n]-FP)<B),None)
        print(f" {k:10s} meet:{same} a+1~b:{ab} b+1~a:{ba} fp(a):{fpa} fp(b):{fpb}")
