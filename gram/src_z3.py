from z3 import *

F = [("PACKFILE",-1),("PLUMBING",0),("HEAD",1),("BUBBLES",1),
 ("OBJECTS",3),("BLOB_1",4),("BLOB_2",4),("IGNORE",4),
 ("HOLE_01",3),("MODEL",8),("OBJECTS",9),("GIT_A",9),("GIT_B",9),
 ("GIT_C",9),("ATTRIBUTES",9),("WRAPUP",9),("WHITESPACE",3),
 ("HOLE_02",3),("MODEL",17),("OBJECTS",18),("BLOB_1",19),
 ("BLOB_2",19),("IGNORE",19),("GIT_A",18),("TREE_A",23),
 ("COMMIT_A1",23),("COMMIT_A2",23),("ORTHOGONALITY",23),
 ("GIT_B",18),("GATE_1",28),("GATE_2",28),("GIT_C",28),
 ("TRANSITION",31),("ATTRIBUTES",18),("ROOT",33),("SRC",33),
 ("WRAPUP",18),("H8",0),("R",37),("Julia",37),("Zig",37),
 ("INNER_PRODUCT",37),("COVARIANCE",37),("SEPARATION",37),
 ("ASSERT",0),("WRAPUP",0)]
N = len(F)
kids = [[j for j,(_,p) in enumerate(F) if p==i] for i in range(N)]

own = IntVector("own",N); st = IntVector("st",N)
en  = IntVector("en",N);  sha = IntVector("sha",N)
s = Solver()

# count
s.add(N == 46)
# span + header + contig
for i in range(N):
    s.add(own[i] >= 0)
    c = kids[i]
    if not c:
        s.add(en[i] == st[i] + own[i] + 1)
    else:
        s.add(st[c[0]] == st[i] + own[i] + 1)
        for a,b in zip(c,c[1:]):
            s.add(st[b] == en[a] + 1)
        s.add(en[i] == en[c[-1]] + 1)
s.add(st[0] == 1, en[0] == 352)

# sum own 260 + 2*frames 92 = 352
s.add(Sum(own) == 260)

# histogram
H = {0:5,1:3,2:8,3:6,4:2,5:1,6:6,7:3,8:4,
     9:1,11:2,13:2,19:1,22:1,23:1}
for v,k in H.items():
    s.add(Sum([If(o==v,1,0) for o in own]) == k)
s.add(And([Or([o==v for v in H]) for o in own]))  # distinct own 15

# mixed 9, own0 5, leaves 32
s.add(Sum([If(own[i]>0,1,0) for i in range(N) if kids[i]]) == 9)
assert sum(1 for c in kids if not c) == 32

# order: git tree entries are sorted by name
unsorted = [Not(And([StringVal(F[a][0]) < StringVal(F[b][0])
            for a,b in zip(c,c[1:])])) for c in kids if len(c)>1]
s.add(Sum([If(u,1,0) for u in unsorted]) == 7)

# distinct sha 45, one pair: WRAPUP(15) == WRAPUP(36)
s.add(sha[15] == sha[36], own[15] == own[36])
s.add(Distinct([sha[i] for i in range(N) if i != 36]))

print(s.check())
m = s.model()
for i,(n,_) in enumerate(F):
    print(n, m[st[i]], m[en[i]], m[own[i]])
