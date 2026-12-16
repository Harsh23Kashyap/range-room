from pathlib import Path
import shutil,json,hashlib
r=Path(__file__).resolve().parents[1]
shutil.rmtree(r/'_site',ignore_errors=True)
shutil.copytree(r/'site',r/'_site')
f={str(p.relative_to(r/'site')):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((r/'site').rglob('*')) if p.is_file()}
m={'files':f}
old=r/'PUBLICATION_MANIFEST.json'
if old.exists():assert json.loads(old.read_text())==m,'Publication manifest differs'
else:old.write_text(json.dumps(m,indent=2)+'\n')
print('Built',len(f),'runtime files')
