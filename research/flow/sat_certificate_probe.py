"""Independent finite SAT check + symbolic probe of the original 3D similarity residual.
SAT is a finite consistency test, not a proof of continuum Navier-Stokes.
"""
import json, sys, os
from pathlib import Path
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from pysat.solvers import Solver
import sympy as S

rows=[json.loads(l,parse_float=Decimal) for l in Path(sys.argv[1]).read_text().splitlines() if l]
assert len(rows)==30
clauses=[]
scale=Decimal(10**6)
for i,row in enumerate(rows):
    d,m,p=3*i+1,3*i+2,3*i+3
    limit=int((row["tolerance"]*scale).to_integral_value(rounding=ROUND_FLOOR))
    div=int((row["max_divergence_residual"]*scale).to_integral_value(rounding=ROUND_CEILING))<limit
    mom=int((row["max_momentum_residual"]*scale).to_integral_value(rounding=ROUND_CEILING))<limit
    clauses.extend([[d if div else -d],[m if mom else -m],[-p,d],[-p,m],[p,-d,-m],[p]])
with Solver(name="g3",bootstrap_with=clauses) as sat:
    normal=sat.solve()
with Solver(name="g3",bootstrap_with=clauses+[[-1]]) as sat:
    negative_control=sat.solve()

# Original SimilarityResidual: d_s W + W/2 + (y·grad)W/2
# - Laplacian W + (W·grad)W + grad q.
x,y,z,s=S.symbols("x y z s",real=True)
a,r=S.symbols("a r",positive=True)
n=S.symbols("n",integer=True,positive=True)
k=n*S.pi
coords=(x,y,z)
candidates=[]
for label,A in (("exp(a)",S.exp(a)),("log(a)",S.log(a))):
    f=A*S.exp(-k*k*(x*x+y*y+z*z))
    W=S.Matrix([-y*f,x*f,0])
    q=S.S.Zero
    div=S.simplify(sum(S.diff(W[i],coords[i]) for i in range(3)))
    res=S.Matrix([S.simplify(S.diff(W[i],s)+W[i]/2+
        sum(c*S.diff(W[i],c) for c in coords)/2-
        sum(S.diff(W[i],c,2) for c in coords)+
        sum(W[j]*S.diff(W[i],coords[j]) for j in range(3))+S.diff(q,coords[i]))
        for i in range(3)])
    witness=S.simplify(res[0].subs({x:r,y:0,z:0}))
    target=-A**2*r*S.exp(-2*k*k*r*r)
    witness_identity=S.simplify(witness-target)==0
    candidates.append({"scale":label,"profile":[str(w) for w in W],"pressure":str(q),
      "domain":"a>1, r>0, n positive integer; time-independent profile",
      "divergence_exact_zero":div==0,"time_periodic_identity":all(S.diff(w,s)==0 for w in W),
      "nonzero_profile_witness":str(W[1].subs({x:r,y:0,z:0})),
      "similarity_residual":[str(e) for e in res],
      "nonzero_residual_witness":str(witness),"witness_identity":witness_identity,
      "exact_profile":"F" if witness_identity else "U",
      "IsCertificate":"U","coercivity":"U","rigorous_defect_bound":"U",
      "scope":"Analytic diagnostic of this candidate only; nonzero defect does not exclude an approximate certificate."})
result={"run_id":os.environ.get("GITHUB_RUN_ID"),
 "source_theorem_commit":"ad53419de079eb8f95f60313473374624a348546",
 "SAT":{"solver":"PySAT Glucose3","cases":len(rows),"variables":90,"clauses":len(clauses),"status":"SAT" if normal else "UNSAT","negative_control":"SAT" if negative_control else "UNSAT","scope":"CNF consistency of finite reported residual bounds; not PDE satisfiability"},
 "analytic_candidate_probes":candidates,"certificate_hypothesis":"U"}
out=Path(sys.argv[2]);out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
print(json.dumps(result,indent=2))
assert normal and not negative_control
