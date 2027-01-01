"""Exact symbolic PDE residuals, scoped to previously failed certificate lanes.
No numerical sampling, floating-point approximation, or proof-engine retry.
The original canonical flow families are retained; only parameters are symbolic.
"""
import json
import os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import sympy as S

x,y,t = S.symbols("x y t", real=True)
s,nu = S.symbols("s nu", positive=True)
n = S.symbols("n", integer=True, positive=True)
V = S.symbols("V", real=True)
k = n*S.pi
families = ("UNIFORM","COUETTE","POISEUILLE","SOLID_ROTATION","STAGNATION",
            "TAYLOR_GREEN","DECAYING_SHEAR","TRAVELING_SHEAR","STOKES_LAYER","POTENTIAL_VORTEX")

def field(name,A):
    z=S.S.Zero
    if name=="UNIFORM": return A,z,z
    if name=="COUETTE": return A*y,z,z
    if name=="POISEUILLE": return A*(1-y**2),z,-2*nu*A*x
    if name=="SOLID_ROTATION": return -A*y,A*x,A**2*(x*x+y*y)/2
    if name=="STAGNATION": return A*x,-A*y,-A**2*(x*x+y*y)/2
    if name=="TAYLOR_GREEN":
        b=A*S.exp(-2*nu*k*k*t)
        return b*S.sin(k*x)*S.cos(k*y),-b*S.cos(k*x)*S.sin(k*y),b*b*(S.cos(2*k*x)+S.cos(2*k*y))/4
    if name=="DECAYING_SHEAR": return A*S.sin(k*y)*S.exp(-nu*k*k*t),z,z
    if name=="TRAVELING_SHEAR": return A*S.sin(k*(y-V*t))*S.exp(-nu*k*k*t),V,z
    if name=="STOKES_LAYER":
        beta=S.sqrt(k/(2*nu))
        return A*S.exp(-beta*y)*S.cos(k*t-beta*y),z,z
    if name=="POTENTIAL_VORTEX":
        rr=x*x+y*y
        return -A*y/rr,A*x/rr,-A*A/(2*rr)
    raise ValueError(name)

def exact(expr):
    return S.simplify(S.trigsimp(S.expand(expr)))

def lane(direction):
    cases=[]
    names=families if direction=="forward" else families[::-1]
    for name in names:
        for scale,A in (("exp(s)",S.exp(s)),("log(s)",S.log(s))):
            u,v,p=field(name,A)
            assert not any(e.has(S.Float) for e in (u,v,p))
            div=exact(S.diff(u,x)+S.diff(v,y))
            def momentum(q,d):
                return exact(S.diff(q,t)+u*S.diff(q,x)+v*S.diff(q,y)+S.diff(p,d)-nu*(S.diff(q,x,2)+S.diff(q,y,2)))
            rx,ry=momentum(u,x),momentum(v,y)
            residuals=(div,rx,ry)
            cases.append({"direction":direction,"family":name,"scale":scale,
                          "wave_number":str(k),"domain":"s>1, nu>0, n positive integer; potential vortex excludes origin",
                          "velocity":[str(u),str(v)],"pressure":str(p),
                          "vorticity":str(exact(S.diff(v,x)-S.diff(u,y))),
                          "residuals":{"continuity":str(div),"momentum_x":str(rx),"momentum_y":str(ry)},
                          "result":"T" if all(r==0 for r in residuals) else "U"})
    return cases

def main():
    with ProcessPoolExecutor(max_workers=2) as pool:
        lanes=list(pool.map(lane,("forward","reverse")))
    rows=[item for lane_rows in lanes for item in lane_rows]
    assert len(rows)==len(families)*len(lanes)*2
    report={
        "source_failure_run":"45762120767",
        "source_failure_label":"VORTEX",
        "source_failure_lanes":["Lean 3 forward","Lean 3 reverse"],
        "method":"exact symbolic Navier-Stokes residual identities; SymPy, not Lean",
        "parameter_scales":["exp(s)","log(s)"],
        "wave_number":"n*pi",
        "numeric_sampling":False,
        "domain":"s>1, nu>0, n positive integer",
        "analytic_scale_growth":{
            "exp_derivative":str(S.diff(S.exp(s),s)),
            "log_derivative":str(S.diff(S.log(s),s)),
            "log_over_exp_at_infinity":str(S.limit(S.log(s)/S.exp(s),s,S.oo)),
            "wave_based_Re_exp":str(S.exp(s)/(nu*k)),
            "wave_based_Re_log":str(S.log(s)/(nu*k)),
            "Re_scope":"characteristic scales U=A, L=1/(n*pi); not an observed turbulence threshold"
        },
        "cases":len(rows),"exact_zero_pass":sum(r["result"]=="T" for r in rows),
        "unresolved":sum(r["result"]!="T" for r in rows),
        "source_commit":os.environ.get("GITHUB_SHA"),
        "run_id":os.environ.get("GITHUB_RUN_ID"),
        "scope":"Symbolic pointwise PDE identities for canonical manufactured fields; boundary/initial data and global existence are not verified; order reversal is not time reversal."
    }
    out=Path("results")
    out.mkdir(exist_ok=True)
    (out/"transcendental-vortex.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows),encoding="utf-8")
    (out/"transcendental-vortex-summary.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
