"""Collect the registered 48 controlled-corruption cases without outcome tuning."""
from pathlib import Path
import argparse,json,time,hashlib
import numpy as np
from PIL import Image
from model import Model,weights,spatial,gaussian

def main(out):
    out.mkdir(exist_ok=True,parents=True);rows=[];w=weights(128)
    sources=json.loads(Path('data/SOURCES.json').read_text())
    for source in sources['images']:
        path=Path('data')/(source['name']+'.png');assert hashlib.sha256(path.read_bytes()).hexdigest()==source['sha256']
        full=np.asarray(Image.open(path).convert('L'),dtype=float)/255
        h,width=full.shape
        for corner,(top,left) in enumerate([(0,0),(0,width-128),(h-128,0),(h-128,width-128)]):
            clean=full[top:top+128,left:left+128].copy()
            blurred=sum(w[k]*spatial(clean,gaussian(k+1)) for k in range(4))
            for density in [0.,.03,.10]:
                for seed in [101,202]:
                    case=f"{source['name']}-{corner}-p{int(density*100):02d}-s{seed}"
                    rng=np.random.default_rng(seed);observed=blurred+.001*rng.normal(size=clean.shape);mask=rng.random(clean.shape)<density;observed[mask]=rng.integers(0,2,size=int(mask.sum()));observed=np.clip(observed,0,1)
                    model=Model(observed);arrays={'clean':clean,'observed':observed};metrics={}
                    for method in ['free','box','cp']:
                        start=time.monotonic();x,hist,saved=model.solve(method);elapsed=time.monotonic()-start
                        assert np.isfinite(x).all() and np.isfinite(hist).all()
                        crop=x[8:-8,8:-8];arrays[method]=x;arrays[method+'_history']=hist
                        for step,img in saved.items():arrays[f'{method}_step{step}']=img
                        mse=float(np.mean((crop-clean)**2));metrics[method]={'mse':mse,'psnr':float(-10*np.log10(mse)),'overshoot_fraction':float(np.mean((crop<0)|(crop>1))),'objective':float(hist[-1]),'seconds':elapsed}
                        if method=='box':assert x.min()>=0 and x.max()<=1
                    crop=np.clip(arrays['free'][8:-8,8:-8],0,1);mse=float(np.mean((crop-clean)**2));metrics['postclip']={'mse':mse,'psnr':float(-10*np.log10(mse)),'overshoot_fraction':0.}
                    assert mse<=metrics['free']['mse']+1e-12
                    np.savez_compressed(out/(case+'.npz'),**arrays)
                    rows.append({'id':case,'source':source['name'],'corner':corner,'crop':[top,left,128,128],'density':density,'seed':seed,'metrics':metrics})
                    (out/'progress.json').write_text(json.dumps({'completed':len(rows),'total':48,'last_case':case})+'\n');print(f'Saved case {len(rows)}/48: {case}',flush=True)
    (out/'records.json').write_text(json.dumps(rows,indent=2)+'\n')
    (out/'COMPLETE.json').write_text(json.dumps({'cases':len(rows),'fits':len(rows)*3,'iterations_per_fit':500,'complete':len(rows)==48})+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=Path('results'));main(p.parse_args().out)
