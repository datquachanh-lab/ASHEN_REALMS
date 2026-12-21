"""Check Desert hunt probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_desert')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1681,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraLayoutTest','TrainingGateTest','ValtheraPortalTest','ValtheraDesertTest','ValtheraJournalTest','ValtheraModelOwnershipTest','ValtheraProgressTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
base=base/'playMini'
jar=base/'server/plugins/AshenRPG.jar'
assert sha(jar)==out['jar']
with zipfile.ZipFile(jar) as z:
 for name in ('world_04_hunts.json','frontier_moves.json','tower_mobs.json','items.yml','mob_models.sha256','hunting_atlas.yml'):
  assert z.read('config/'+name)==Path('src/main/resources/config',name).read_bytes()
log=base/'paper.log'
s=log.read_text(errors='replace')
for marker in ("dmini-verified","dmini-finished","All dimensions are saved","disabled cleanly","Verified tower models: 92","schema v4"):
    assert marker in s,marker
assert "dmini-failed" not in s
assert not [line for line in s.splitlines() if " ERROR]" in line and "yggdrasil" not in line]

hosts=re.findall(r'dmini-host=(\w+) uuid=([0-9a-f-]+) level=30 sector=(-\d+)',s)
assert len(hosts)==len({v[1] for v in hosts})==4
assert sorted(int(v[2]) for v in hosts)==[-4,-3,-2,-1]
roster=json.loads(Path('src/main/resources/config/tower_mobs.json').read_bytes())
assert {m for m,_,_ in hosts}=={k for k,v in roster.items() if v['floor']==4 and v['tier']=='MINI_BOSS'}
models={id:digest for line in Path('src/main/resources/config/mob_models.sha256').read_text().splitlines() for n,id,digest in [line.split()] if n=='4'}
paths=[jar,log,Path('review/m4/probe/DesertMiniProbe.java'),base/'server/plugins/DesertMiniProbe.jar',base/'server/plugins/ValtheraVisuals.jar',base/'server/paper-1.21.4.jar',base.parent/'focused.log',base.parent/'regression.log']
assert 'Tests run: 253, Failures: 0, Errors: 0, Skipped: 0' in paths[-2].read_text(errors='replace')
moves=re.findall(r'dmini-move=(\w+) clip=(\w+) ticks=(\d+)',s)
assert len(moves)==20
out['combat']={}
for model,uid,sector in hosts:
    f=base/'server/plugins/BetterModel/models'/(model+'.bbmodel')
    assert models[model]==sha(f)
    clips={a['name']:a['length'] for a in json.loads(f.read_bytes())['animations']}
    attacks={k for k in clips if k not in ['idle','walk','run','stagger','hurt','death']}
    signals=re.findall('attack-signal '+uid+r' accepted=true clip=(\w+)',s)
    assert len(signals)==5 and set(signals)==attacks
    timings={k:int(ticks) for mid,k,ticks in moves if mid==model}
    assert set(timings)==attacks
    for k,ticks in timings.items():
        assert abs(ticks-clips[k]*20)<=0.51,(k,ticks,clips[k])
    out['combat'][model]=dict(uuid=uid,sector=sector,ticks=timings)
out.update(hashes={p.as_posix():sha(p) for p in paths},events=[l for l in s.splitlines() if 'dmini-' in l or 'attack-signal' in l],limitations="Paper flat copy, synthetic positions, clip requests via real visual service. No client, damage or actual kill.")
dest=Path('review/m4/desert-minis-paper.json')
if dest.exists():assert json.loads(dest.read_text(encoding='utf8'))==out
else:dest.write_text(json.dumps(out,indent=2),encoding='utf8')
print(out['stats'],out['jar'],len(hosts),len(moves))
