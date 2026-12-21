"""Check Mines hunt probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_behemoth')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1683,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraLayoutTest','TrainingGateTest','ValtheraPortalTest','ValtheraFrontierTest','ValtheraJournalTest','ValtheraModelOwnershipTest','ValtheraProgressTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
base=base/'play'
jar=base/'server/plugins/AshenRPG.jar'
assert sha(jar)==out['jar']
with zipfile.ZipFile(jar) as z:
 for name in ('world_04_hunts.json','frontier_moves.json','tower_mobs.json','items.yml','mob_models.sha256','hunting_atlas.yml'):
  assert z.read('config/'+name)==Path('src/main/resources/config',name).read_bytes()
log=base/'paper.log'
s=log.read_text(errors='replace')
for marker in ("behemoth-verified","behemoth-finished","All dimensions are saved","disabled cleanly","Verified tower models: 92","schema v4"):
    assert marker in s,marker
assert "behemoth-failed" not in s
assert not [line for line in s.splitlines() if " ERROR]" in line and "yggdrasil" not in line]


assert "behemoth-verified=5 adds=2" in s
paths=[jar,log,Path('review/m4/probe/BehemothProbe.java'),base/'server/plugins/BehemothProbe.jar',base/'server/plugins/ValtheraVisuals.jar',base/'server/paper-1.21.4.jar',base.parent/'focused.log',base.parent/'regression.log']
assert 'Tests run: 255, Failures: 0, Errors: 0, Skipped: 0' in paths[-2].read_text(errors='replace')
rows=re.findall(r'behemoth-size=(\d) hp=(\d+) after=(\d+) body=([\d.]+) id=([0-9a-f-]+)',s)
assert len({r[-1] for r in rows})==len(rows)==5
for i,(size,hp,after,body,uid) in enumerate(rows,1):
    expected=int(20976*(1+(i-1)*.65)+.5)
    assert int(size)==i and int(hp)==expected and int(after)==expected-290
    assert abs(float(body)-1024*int(after)/expected)<.001,(body,expected)
model='drakgor_primal_behemoth'
asset=base/'server/plugins/BetterModel/models'/(model+'.bbmodel')
assert '4 '+model+' '+sha(asset) in Path('src/main/resources/config/mob_models.sha256').read_text().splitlines()
paths.append(asset)
clips={a['name']:a['length'] for a in json.loads(asset.read_bytes())['animations'] if a['name'].startswith(('p1_','p2_','p3_'))}
timings={k:int(v) for k,v in re.findall(r'behemoth-cast=(\w+) ticks=(\d+)',s)}
assert set(timings)==set(clips) and len(clips)==8
assert all(abs(clips[k]*20-timings[k])<.51 for k in timings)
signals=re.findall('attack-signal '+rows[-1][-1]+r' accepted=true clip=(\w+)',s)
assert len(signals)==8 and set(signals)==set(clips)
ticks={k:int(t) for k,t in re.findall(r'behemoth-cast=(\w+) ticks=(\d+)',s)}
assert set(ticks)==set(clips) and all(abs(ticks[k]-clips[k]*20)<=.51 for k in ticks)
out.update(hashes={p.as_posix():sha(p) for p in paths},events=[l for l in s.splitlines() if 'behemoth-' in l or 'attack-signal' in l],limitations="Paper flat copy. Five HP scaling configurations, direct damage sink, animation requests and summon. No client, player admission or actual kill.")
dest=Path('review/m4/behemoth-paper.json')
if dest.exists():assert json.loads(dest.read_text(encoding='utf8'))==out
else:dest.write_text(json.dumps(out,indent=2),encoding='utf8')
print(out['stats'],out['jar'],len(rows),len(clips))
