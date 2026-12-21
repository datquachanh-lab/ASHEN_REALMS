"""Check Sylvaris hunt probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_model_portal')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1661,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraLayoutTest','TrainingGateTest','ValtheraPortalTest','ValtheraSylvarisTest','ValtheraJournalTest','ValtheraModelOwnershipTest','ValtheraProgressTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
base=base/'play'
jar=base/'server/plugins/AshenRPG.jar'
assert sha(jar)==out['jar']
with zipfile.ZipFile(jar) as z:
 for name in ('items.yml','mob_models.sha256','hunting_atlas.yml'):
  assert z.read('config/'+name)==Path('src/main/resources/config',name).read_bytes()
log=base/'paper.log'
s=log.read_text(errors='replace')
for marker in ("mportal-verified","mportal-finished","All dimensions are saved","disabled cleanly","Verified tower models: 46","schema v4"):
    assert marker in s,marker
assert "mportal-failed" not in s
assert not [line for line in s.splitlines() if " ERROR]" in line and "yggdrasil" not in line]
events=re.findall(r'mportal-check=(\w+) model=(\w+) id=([a-f0-9-]+) portalCancelled=true localAllowed=true vanillaAllowed=true moved=false',s)
assert [e[0] for e in events]==['floor_01_valthera','floor_02_sylvaris']
assert len({e[2] for e in events})==2
models={id:(int(n),digest) for line in Path('src/main/resources/config/mob_models.sha256').read_text().splitlines() for n,id,digest in [line.split()]}
for index,(world,model,uid) in enumerate(events,1):
    assert models[model]==(index,sha(base/'server/plugins/BetterModel/models'/(model+'.bbmodel')))
paths=[jar,log,Path('review/m4/probe/ModelPortalProbe.java'),base/'server/plugins/ModelPortalProbe.jar',base/'server/plugins/ValtheraVisuals.jar',base/'server/paper-1.21.4.jar',base.parent/'focused.log',base.parent/'regression.log']
assert "Tests run: 233, Failures: 0, Errors: 0, Skipped: 0" in paths[-2].read_text(errors='replace')
out.update(hashes={p.as_posix():sha(p) for p in paths},events=[l for l in s.splitlines() if 'mportal-' in l],limitations="Portal events dispatched by probe. Teleport requests via Bukkit. No client, no natural portal crossing.")
dest=Path('review/m4/model-portal-paper.json')
if dest.exists():assert json.loads(dest.read_text(encoding='utf8'))==out
else:dest.write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8')
print(out["jar"],out["events"])
