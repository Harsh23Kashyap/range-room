from pathlib import Path
import json
import numpy as np
r=Path(__file__).parent;a=json.loads((r/'results/records.json').read_text());b=json.loads((r/'repeat/records.json').read_text());assert len(a)==len(b)==48
maximum=0.;leaves=0
for x,y in zip(a,b):
 for k in ['id','source','corner','crop','density','seed']:assert x[k]==y[k]
 for m in x['metrics']:
  for key,value in x['metrics'][m].items():
   if key=='seconds':continue
   assert abs(value-y['metrics'][m][key])<=1e-10
 p=np.load(r/'results'/(x['id']+'.npz'));q=np.load(r/'repeat'/(x['id']+'.npz'));assert set(p.files).issubset(q.files)
 for name in p.files:
  assert p[name].shape==q[name].shape and np.isfinite(q[name]).all()
  error=float(np.max(abs(p[name]-q[name])));maximum=max(maximum,error);leaves+=p[name].size
  assert error<=1e-10,(x['id'],name,error)
proof={'pass':True,'cases':48,'saved_final_array_and_history_values':leaves,'maximum_absolute_difference':maximum,'tolerance':1e-10,'metadata_exact':True,'timings_excluded':True}
(r/'CLOUD_REPRODUCTION.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
