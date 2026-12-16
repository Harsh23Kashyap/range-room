"""Project saved numerical evidence to fixed-range PNGs and a browser manifest."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
root=Path(__file__).parent;site=root/'site';assets=site/'images';assets.mkdir(exist_ok=True)
rows=json.loads((root/'results/records.json').read_text());analysis=json.loads((root/'analysis.json').read_text());s=analysis['all'];relative=100*s['mean_mse_postclip_minus_box']/s['mean_mse']['postclip']
summary={'headline':f'{relative:.3f}% lower MSE. A small effect.','short':f'In-solver boxing wins {s["box_wins"]} of 48 cases and loses {s["box_losses"]}. Two photographs; no claim of a useful general gain.','long':f'The frozen 48-case comparison gives mean MSE(post-clipped free DR) minus MSE(box-constrained DR) = {s["mean_mse_postclip_minus_box"]:.12g}. This is {relative:.6f}% of mean post-clipped MSE. In-solver boxing wins 41 cases and loses 7 at a 1e-12 tie tolerance. With only two source photographs and finite 500-iteration solves, this does not establish a useful or general image-quality advantage. Source parameters, crop grid, noise and iteration budget were not tuned after outcomes.'}
projected=[]
for row in rows:
 z=np.load(root/'results'/(row['id']+'.npz'));images={}
 for method in ['clean','observed','free','box','cp','postclip']:
  x=z['free'] if method=='postclip' else z[method]
  if method not in ['clean','observed']:x=x[8:-8,8:-8]
  name=row['id']+'-'+method+'.png';Image.fromarray(np.rint(255*np.clip(x,0,1)).astype(np.uint8)).save(assets/name)
  images[method]='images/'+name
 p={k:v for k,v in row.items() if k!='metrics'};p['metrics']={m:{k:v for k,v in d.items() if k!='seconds'} for m,d in row['metrics'].items()};p['images']=images;p['histories']={m:z[m+'_history'][::5].tolist() for m in ['free','box','cp']};projected.append(p)
value={'summary':summary,'analysis':analysis,'cases':projected,'display_range':[0,1],'source_credits':'camera: Lav Varshney CC0; Chelsea: Stefan van der Walt CC0'}
body=(json.dumps(value,separators=(',',':'))+'\n').encode();(site/'study.json').write_bytes(body);(site/'study.sha256').write_text(hashlib.sha256(body).hexdigest()+'\n')
print(json.dumps(summary,indent=2))
