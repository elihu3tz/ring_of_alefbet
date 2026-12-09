import numpy as np
import json, time, concurrent.futures, os, sys, hashlib
from pathlib import Path

input_path=Path(sys.argv[1])
input_bytes=input_path.read_bytes()
cfg=json.loads(input_bytes)
assert cfg["format"]=="canonical-flow-input/v1"
X,Y=np.meshgrid(np.linspace(*cfg["sample_grid"]["x"]),np.linspace(*cfg["sample_grid"]["y"]))
t=float(cfg["test_time"])
h=float(cfg["finite_difference_step"])
assert h>0
families={
 'UNIFORM':('uniform velocity','prescribed far-field velocity'),
 'COUETTE':('linear shear','parallel plates; moving upper wall'),
 'POISEUILLE':('parabolic channel flow','no-slip at y=±1; fixed pressure gradient'),
 'SOLID_ROTATION':('rigid-body vortex','prescribed tangential boundary velocity'),
 'STAGNATION':('planar extensional flow','prescribed analytic outer boundary'),
 'TAYLOR_GREEN':('decaying periodic vortices','periodic 2π × 2π'),
 'DECAYING_SHEAR':('viscous shear wave','periodic y'),
 'TRAVELING_SHEAR':('advected shear wave','periodic y; constant transverse velocity'),
 'STOKES_LAYER':('oscillating wall boundary layer','u(0,t)=A cos(ωt); far-field decay'),
 'POTENTIAL_VORTEX':('irrotational vortex away from origin','annular domain excluding singular core')}

def f(k,x,y,t,a,nu):
 z=np.zeros_like(x+y); k0=float(cfg['wave_number']); V=float(cfg['transverse_velocity']); omega=float(cfg['oscillation_frequency'])
 if k=='UNIFORM': return z+a,z,z
 if k=='COUETTE': return a*y,z,z
 if k=='POISEUILLE': return a*(1-y*y),z,-2*nu*a*x
 if k=='SOLID_ROTATION': return -a*y,a*x,.5*a*a*(x*x+y*y)
 if k=='STAGNATION': return a*x,-a*y,-.5*a*a*(x*x+y*y)
 if k=='TAYLOR_GREEN':
  b=a*np.exp(-2*nu*t);return b*np.sin(x)*np.cos(y),-b*np.cos(x)*np.sin(y),b*b/4*(np.cos(2*x)+np.cos(2*y))
 if k=='DECAYING_SHEAR': return a*np.sin(k0*y)*np.exp(-nu*k0*k0*t),z,z
 if k=='TRAVELING_SHEAR':return a*np.sin(k0*(y-V*t))*np.exp(-nu*k0*k0*t),z+V,z
 if k=='STOKES_LAYER':
  beta=np.sqrt(omega/(2*nu));return a*np.exp(-beta*y)*np.cos(omega*t-beta*y),z,z
 if k=='POTENTIAL_VORTEX':
  rr=x*x+y*y;return -a*y/rr,a*x/rr,-.5*a*a/rr
 raise ValueError(k)

def run(task):
 i,k,a,nu=task;inputs=lambda x,y,tt: np.stack(f(k,x,y,tt,a,nu)); C=inputs(X,Y,t); xp=inputs(X+h,Y,t);xm=inputs(X-h,Y,t);yp=inputs(X,Y+h,t);ym=inputs(X,Y-h,t);tp=inputs(X,Y,t+h);tm=inputs(X,Y,t-h)
 dx=(xp-xm)/(2*h);dy=(yp-ym)/(2*h);dt=(tp-tm)/(2*h);lap=(xp+xm+yp+ym-4*C)/h**2
 u,v,p=C; divergence=dx[0]+dy[1]; momentum=np.stack([dt[0]+u*dx[0]+v*dy[0]+dx[2]-nu*lap[0],dt[1]+u*dx[1]+v*dy[1]+dy[2]-nu*lap[1]])
 md=float(np.max(np.abs(divergence)));mr=float(np.max(np.abs(momentum)));tol=float(cfg['residual_tolerance'])
 return {'case':i,'family':k,'description':families[k][0],'boundary':families[k][1],'amplitude':a,'nu':nu,'test_time':t,'max_divergence_residual':md,'max_momentum_residual':mr,'tolerance':tol,'result':'T' if max(md,mr)<tol else 'F','method':'analytic field; centered finite difference PDE residual, not time integration'}

tasks=[]
for k in cfg['families']:
 assert k in families
 for param in cfg['parameters']:
  a,nu=float(param['amplitude']),float(param['nu'])
  assert nu>0
  tasks.append((len(tasks)+1,k,a,nu))
assert len(tasks)==30
start=time.monotonic()
results=[run(task) for task in reversed(tasks)]
out=Path('results')
out.mkdir(exist_ok=True)
(out/'canonical-flow-reverse-results.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in results),encoding='utf-8')
summary={'direction':'reverse','execution_order':[x['case'] for x in results],'total':len(results),'pass':sum(x['result']=='T' for x in results),'fail':sum(x['result']=='F' for x in results),'elapsed_seconds':round(time.monotonic()-start,4),'max_residual':max(max(x['max_divergence_residual'],x['max_momentum_residual']) for x in results),'source_commit':os.environ.get('GITHUB_SHA'),'room_input_commit':os.environ.get('ROOM_INPUT_COMMIT'),'room_input_sha256':hashlib.sha256(input_bytes).hexdigest(),'run_id':os.environ.get('GITHUB_RUN_ID'),'numpy_version':np.__version__,'method':'canonical analytic 2D incompressible flow residual tests'}
(out/'canonical-flow-reverse-summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,indent=2))
