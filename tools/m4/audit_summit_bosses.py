"""Check Summit hunt probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_summit2')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1684,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraLayoutTest','TrainingGateTest','ValtheraPortalTest','ValtheraSummitTest','ValtheraJournalTest','ValtheraModelOwnershipTest','ValtheraProgressTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
base=base/'boss'
jar=base/'server/plugins/AshenRPG.jar'
assert sha(jar)==out['jar']
with zipfile.ZipFile(jar) as z:
 for name in ('world_05_hunts.json','world_06_hunts.json','world_07_hunts.json','frontier_moves.json','items.yml','mob_models.sha256','hunting_atlas.yml'):
  assert z.read('config/'+name)==Path('src/main/resources/config',name).read_bytes()
log=base/'paper.log'
s=log.read_text(errors='replace')
for marker in ("summitboss-verified","summitboss-finished","All dimensions are saved","disabled cleanly","Verified tower models: 161","schema v4"):
    assert marker in s,marker
assert "summitboss-failed" not in s
assert not [line for line in s.splitlines() if " ERROR]" in line and "yggdrasil" not in line]


import yaml
atlas=yaml.safe_load(Path('src/main/resources/config/hunting_atlas.yml').read_text('utf8'))
roster=json.loads(Path('src/main/resources/config/tower_mobs.json').read_text('utf8'))
models={k:h for line in Path('src/main/resources/config/mob_models.sha256').read_text().splitlines() for _,k,h in [line.split()]}
hosts=re.findall(r'summitboss-host=(\w+) uuid=([a-f0-9-]+) level=(\d+) sector=(-\d+)',s)
assert len(hosts)==len(set(h[1] for h in hosts))==len(set(h[0] for h in hosts))==12
def verify(model,uid,guardian):
    path=base/'server/plugins/BetterModel/models'/(model+'.bbmodel')
    assert sha(path)==models[model]
    clips={a['name']:a['length'] for a in json.loads(path.read_bytes())['animations']
           if a['name'] not in ['idle','walk','run','stagger','hurt','death'] and not(guardian and a['name']=='attack')}
    signals=re.findall('attack-signal '+uid+r' accepted=true clip=(\w+)',s)
    key='cast='+str(roster[model]['floor'])+'/' if guardian else 'move='+model+' clip='
    moves=re.findall('summitboss-'+key+r'(\w+) ticks=(\d+)',s)
    assert len(moves)==len(signals)==len(clips)==(8 if guardian else 5)
    assert set(signals)==set(clips)==set(dict(moves))
    assert all(abs(int(t)-clips[k]*20)<=.51 for k,t in moves)
    return dict(uuid=uid,ticks={k:int(t) for k,t in moves})
out['bosses']={}
for n in range(5,8):
    region=atlas['world_0'+str(n)]
    for k in region['lairs']:
        uid,level,sector=next(r[1:] for r in hosts if r[0]==k)
        assert int(level)==roster[k]['maxLevel']==region['levels'][1]
        out['bosses'][k]=verify(k,uid,False)
    boss=region['guardian']
    rows=re.findall(r'summitboss-size='+str(n)+r'/(\d) hp=(\d+) after=(\d+) body=([\d.]+) id=([a-f0-9-]+)',s)
    assert len(rows)==len(set(r[-1] for r in rows))==5
    for i,(size,hp,after,body,uid) in enumerate(rows,1):
        expected=int(roster[boss]['hp']*(1+(i-1)*.65)+.5)
        assert int(size)==i and int(hp)==expected and int(after)==expected-290
        assert abs(float(body)-1024*int(after)/expected)<.001
    add=region['zones'][0]['normal'][0]
    assert f'summitboss-guardian={n} adds=2 model={add}' in s
    out['bosses'][boss]=dict(**verify(boss,rows[-1][-1],True),hp=[int(r[1]) for r in rows],adds=add)
paths=[jar,log,Path('review/m4/probe/SummitBossProbe.java'),base/'server/plugins/SummitBossProbe.jar',base/'server/plugins/ValtheraVisuals.jar',base/'server/paper-1.21.4.jar',base.parent/'focused.log',base.parent/'regression.log']
assert 'Tests run: 256, Failures: 0, Errors: 0, Skipped: 0' in paths[-2].read_text(errors='replace')
out.update(hashes={p.as_posix():sha(p) for p in paths},events=[l for l in s.splitlines() if 'summitboss-' in l or 'attack-signal' in l],limitations="Paper flat copies. Synthetic viewers, five HP configurations per Guardian, direct damage sink, animation requests and summon. No client, live players or kills.")
dest=Path('review/m4/summit-bosses-paper.json')
if dest.exists():assert json.loads(dest.read_text(encoding='utf8'))==out
else:dest.write_text(json.dumps(out,indent=2),encoding='utf8')
print(out['stats'],out['jar'],len(out['bosses']),sum(len(b['ticks']) for b in out['bosses'].values()))
