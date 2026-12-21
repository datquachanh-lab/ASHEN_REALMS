"""Check Summit hunt probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_rally')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1685,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraLayoutTest','TrainingGateTest','ValtheraPortalTest','ValtheraFrontierTest','ValtheraJournalTest','ValtheraModelOwnershipTest','ValtheraProgressTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
base=base/'play'
jar=base/'server/plugins/AshenRPG.jar'
assert sha(jar)==out['jar']
with zipfile.ZipFile(jar) as z:
 for name in ('world_05_hunts.json','world_06_hunts.json','world_07_hunts.json','frontier_moves.json','items.yml','mob_models.sha256','hunting_atlas.yml'):
  assert z.read('config/'+name)==Path('src/main/resources/config',name).read_bytes()
log=base/'paper.log'
s=log.read_text(errors='replace')
for marker in ("rally-verified","rally-finished","All dimensions are saved","disabled cleanly","Verified tower models: 161","schema v4"):
    assert marker in s,marker
assert "rally-failed" not in s
assert not [line for line in s.splitlines() if " ERROR]" in line and "yggdrasil" not in line]



import yaml
assert 'stagingAreaNeverOverlapsGuardianOrSummons' in out['tests']
roster=json.loads(Path('src/main/resources/config/tower_mobs.json').read_text('utf8'))
atlas=yaml.safe_load(Path('src/main/resources/config/hunting_atlas.yml').read_text('utf8'))
rows=re.findall(r'rally-site=(\w+) z=(\d+) radius=(\d+) group=5 boss=(\w+) uuid=([a-f0-9-]+)',s)
assert len(rows)==len(set(row[-1] for row in rows))==4
for n,(world,z,r,boss,uid) in enumerate(rows,4):
    f=atlas[f'world_0{n}']
    assert world=='floor_0'+str(n)+'_'+boss.split('_')[0] and f['guardian']==boss
    assert int(r)==roster[boss]['width']//2 and int(z)==f['arena'][2]-7-int(r)
paths=[jar,log,Path('review/m4/probe/RallyProbe.java'),base/'server/plugins/RallyProbe.jar',base/'server/paper-1.21.4.jar',base.parent/'focused.log',base.parent/'regression.log']
assert 'Tests run: 257, Failures: 0, Errors: 0, Skipped: 0' in paths[-2].read_text(errors='replace')
out.update(hashes={p.as_posix():sha(p) for p in paths},sites=rows,scope='Five passive Husks, center rejection for F6/7, north clearance and Guardian spawn on F4–7. No client or player interaction.')
dest=Path('review/m4/rally-paper.json')
if dest.exists():assert json.loads(dest.read_text(encoding='utf8'))==out
else:dest.write_text(json.dumps(out,indent=2),encoding='utf8')
print(out['stats'],out['jar'],len(rows))
