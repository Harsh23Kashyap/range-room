from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image
r=Path(__file__).parent;source=json.loads((r/'results/records.json').read_text());site=json.loads((r/'site/study.json').read_text());assert len(site['cases'])==len(source)==48
for a,b in zip(source,site['cases']):
 assert a['id']==b['id'];z=np.load(r/'results'/(a['id']+'.npz'))
 for method in a['metrics']:
  for k,v in b['metrics'][method].items():assert v==a['metrics'][method][k]
 for method in ['free','box','cp']:assert b['histories'][method]==z[method+'_history'][::5].tolist()
 for method,path in b['images'].items():
  x=z['free'] if method=='postclip' else z[method]
  if method not in ['clean','observed']:x=x[8:-8,8:-8]
  assert np.array_equal(np.asarray(Image.open(r/'site'/path)),np.rint(255*np.clip(x,0,1)).astype(np.uint8))
assert hashlib.sha256((r/'site/study.json').read_bytes()).hexdigest()==(r/'site/study.sha256').read_text().strip()
for p,h in json.loads((r/'PUBLIC_SCIENTIFIC_SEAL.json').read_text()).items():assert hashlib.sha256((r/p).read_bytes()).hexdigest()==h
print('All48sitecases,288fixed-rangeimages,histories,metricsand59scientificsealschecked')
