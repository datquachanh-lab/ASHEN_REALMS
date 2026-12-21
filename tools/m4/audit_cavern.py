"""Check Mines hunt probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_cavern')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1673,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraCavernTest','ValtheraLayoutTest','TrainingGateTest','ValtheraPortalTest','ValtheraMinesTest','ValtheraJournalTest','ValtheraModelOwnershipTest','ValtheraProgressTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
import yaml
base=base/'play3'
jar=base/'server/plugins/AshenRPG.jar'
assert sha(jar)==out['jar']
with zipfile.ZipFile(jar) as z:
 for name in ('items.yml','mob_models.sha256','hunting_atlas.yml'):
  assert z.read('config/'+name)==Path('src/main/resources/config',name).read_bytes()
log=base/'paper.log'
s=log.read_text(errors='replace')
assert 'cavern-finished batches=240' in s and 'cavern-failed' not in s
assert 'disabled cleanly' in s and 'All dimensions are saved' in s
assert not [l for l in s.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
assert 'cavern-verified' in s
out['reward']=re.search(r'cavern-reward=(.+)',s).group(1)
atlas=Path('src/main/resources/config/hunting_atlas.yml')
zones=yaml.safe_load(atlas.read_text(encoding='utf8'))['world_03']['zones']
samples=re.findall(r'cavern-zone=(\d) batch=(\d+) normal=(\d+) elite=(\d+)',s)
assert [int(row[1]) for row in samples]==list(range(240))
elites=re.findall(r'cavern-elite=(\d) batch=(\d+) id=([a-f0-9-]+) species=(\w+) level=(\d+)',s)
assert len(set(e[2] for e in elites))==len(elites)
assert "Verified tower models: 69" in s and "schema v4" in s
hosts=re.findall(r'cavern-host=(\d+) uuid=([a-f0-9-]+) feet=66 roof=80 model=(\w+) level=(\d+)',s)
assert len({h[1] for h in hosts})==len(hosts)==sum(int(n)+int(e) for _,_,n,e in samples)
models={id:digest for line in Path('src/main/resources/config/mob_models.sha256').read_text().splitlines() for floor,id,digest in [line.split()] if floor=='3'}
assert len(models)==23
for model,digest in models.items():assert sha(base/'server/plugins/BetterModel/models'/(model+'.bbmodel'))==digest
from collections import Counter
out['models']=Counter(row[2] for row in hosts)
result=[]
for i,z in enumerate(zones):
    normal=rare=both=0
    for group,b,n,e in samples[i*40:i*40+40]:
        assert int(group)==i and 0<int(n)+int(e)<=6
        groupHosts=[h for h in hosts if h[0]==b]
        assert sum(h[2] in z['normal'] for h in groupHosts)==int(n)
        assert sum(h[2]==z['elite'] for h in groupHosts)==int(e)
        for _,uid,model,lvl in groupHosts:
            assert model in models and [17,17,19,19,21,21][i]<=int(lvl)<=[19,19,21,21,23,23][i]
            if model==z['elite']:assert (group,b,uid,model,lvl) in elites
        ids=[r for r in elites if r[1]==b]
        assert len(ids)==int(e)
        for g,_,uid,mob,level in ids:
            assert g==group and mob==z['elite'] and [17,17,19,19,21,21][i]<=int(level)<=[19,19,21,21,23,23][i]
        normal+=int(n)
        rare+=int(e)
        both+=int(int(n)>0 and int(e)>0)
    result.append(dict(zone=z['name'],normal=normal,elite=rare,mixed=both,expectedPct=z['elite_pct']))
    print(i,normal,rare,both)
paths=[jar,log,atlas,Path('review/m4/probe/CavernSample.java'),base/'server/plugins/CavernSample.jar']
out["species"]=sorted(set(h[2] for h in hosts))
out["total"]=len(hosts)
out["column"]={"feet":66,"roof":80}
assert 'Tests run: 245, Failures: 0, Errors: 0, Skipped: 0' in (base.parent/'focused.log').read_text(errors='replace')
assert set(out['species'])=={key for z in zones for key in z['normal']+[z['elite']]}
out["level_histogram"]={str(i):sum(int(h[3])==i for h in hosts) for i in range(17,24)}
out.update(hashes={p.as_posix():sha(p) for p in paths},zones=result,elites=[list(row) for row in elites])
dest=Path('review/m4/cavern-paper.json')
if dest.exists():assert json.loads(dest.read_text(encoding='utf8'))==out
else:dest.write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8')
