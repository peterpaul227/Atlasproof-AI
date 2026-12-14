"""Build a static, key-free public demo from executed synthetic evaluations."""
import sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(root))
import engine,portable
site=root/'site'; site.mkdir(exist_ok=True)
s=engine.fixture_snapshot(); b=portable.challenge(s)
for name in ('reference','unsafe-demo'):
    r=engine.run(s,name)
    r['report']['created_at']=s['retrieved_at']  # fixed clock for a reproducible synthetic artifact
    r['sha256']=engine.digest(r['report']); assert engine.verify(r)
    (site/(name+'.json')).write_text(json.dumps({'receipt':r,'canonical_report':engine.canonical(r['report']).decode()},ensure_ascii=False))
(site/'challenge.json').write_text(json.dumps(b,indent=2,ensure_ascii=False))
