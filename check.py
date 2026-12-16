"""Independent spatial objective and metric checker; no solver import."""
from pathlib import Path
import json,math,hashlib
import numpy as np
from PIL import Image
r=Path(__file__).parent;out=r/'results'
rows=json.loads((out/'records.json').read_text());complete=json.loads((out/'COMPLETE.json').read_text())
expected={(name,corner,density,seed) for name in ['camera','chelsea'] for corner in range(4) for density in [0.,.03,.1] for seed in [101,202]}
assert len(rows)==48 and {(z['source'],z['corner'],z['density'],z['seed']) for z in rows}==expected
assert complete=={'cases':48,'fits':144,'iterations_per_fit':500,'complete':True}
maxobj=0.;maxmetric=0.
def kernel(sigma):
 v=np.exp(-np.arange(-8,9,dtype=float)**2/(2*sigma*sigma));return v/v.sum()
def replicate(a,v):
 t=np.pad(a,((8,8),(8,8)),mode='edge')
 t=sum(v[i]*t[i:i+a.shape[0],:] for i in range(17))
 return sum(v[i]*t[:,i:i+a.shape[1]] for i in range(17))
def circular(a,v):
 return sum(v[j]*np.roll(sum(v[i]*np.roll(a,i-8,axis=0) for i in range(17)),j-8,axis=1) for j in range(17))
weights=[]
for rr,cc in [(0,1),(0,0),(1,0),(1,1)]:
 a=np.zeros((128,128));a[rr*64:(rr+1)*64,cc*64:(cc+1)*64]=1;weights.append(replicate(a,kernel(8)))
weights=np.array(weights);weights/=weights.sum(axis=0)
for row in rows:
 z=np.load(out/(row['id']+'.npz'));full=np.array(Image.open(r/'data'/(row['source']+'.png')).convert('L'),dtype=float)/255
 top,left,_,_=row['crop'];assert np.array_equal(z['clean'],full[top:top+128,left:left+128])
 for method in ['free','box','cp','postclip']:
  x=np.clip(z['free'],0,1) if method=='postclip' else z[method];crop=x[8:-8,8:-8];mse=float(np.sum((crop-z['clean'])**2)/16384)
  saved=row['metrics'][method]
  for key,value in [('mse',mse),('psnr',-10*math.log10(mse)),('overshoot_fraction',float(np.sum((crop<0)|(crop>1))/16384))]:
   maxmetric=max(maxmetric,abs(value-saved[key]));assert math.isclose(value,saved[key],rel_tol=1e-10,abs_tol=1e-12)
  if method=='box':assert x.min()>=0 and x.max()<=1
  if method!='postclip':
   residual=sum(weights[i]*circular(x,kernel(i+1))[8:-8,8:-8] for i in range(4))-z['observed']
   fidelity=np.minimum(abs(residual),.001)**2/(2*.001)+np.maximum(abs(residual)-.001,0)
   dv=np.roll(x,-1,axis=0)-x;dh=np.roll(x,-1,axis=1)-x
   obj=float(fidelity.sum()+.05*np.hypot(dv,dh).sum());delta=abs(obj-saved['objective']);maxobj=max(maxobj,delta);assert delta<1e-7,(row['id'],method,delta)
   assert z[method+'_history'].shape==(501,) and np.isfinite(z[method+'_history']).all()
  assert np.isfinite(x).all()
 assert row['metrics']['postclip']['mse']<=row['metrics']['free']['mse']+1e-12
print(json.dumps({'pass':True,'cases':48,'fits':144,'maximum_objective_difference':maxobj,'maximum_metric_difference':maxmetric,'scope':'all final arrays, direct spatial objective, source crops, fixed coverage and metrics; not a convergence proof'},indent=2))
