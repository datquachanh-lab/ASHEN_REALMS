"""Check fixed-size mixed encounter samples on the same sandbox candidate."""
from pathlib import Path
from hashlib import sha256
import re,json,yaml
if not __debug__:raise RuntimeError('Assertions required')
def sha(p):return sha256(p.read_bytes()).hexdigest()
base=Path('.runtime_sandbox/m4_valthera_mixed/sample')
manifest=Path("review/m4/mixed-paper.json")
jar=base/'server/plugins/AshenRPG.jar'
assert sha(jar)==json.loads(manifest.read_text())['jar']
log=base/'paper.log'
s=log.read_text(errors='replace')
assert 'sample-finished batches=240' in s and 'sample-failed' not in s
assert 'disabled cleanly' in s and 'All dimensions are saved' in s
assert not [l for l in s.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
atlas=Path('src/main/resources/config/hunting_atlas.yml')
zones=yaml.safe_load(atlas.read_text(encoding='utf8'))['world_01']['zones']
samples=re.findall(r'sample-zone=(\d) batch=(\d+) normal=(\d+) elite=(\d+)',s)
assert [int(row[1]) for row in samples]==list(range(240))
elites=re.findall(r'sample-elite=(\d) batch=(\d+) id=([a-f0-9-]+) species=(\w+) level=(\d+)',s)
assert len(set(e[2] for e in elites))==len(elites)
result=[]
for i,z in enumerate(zones):
    normal=rare=both=0
    for group,b,n,e in samples[i*40:i*40+40]:
        assert int(group)==i and 0<int(n)+int(e)<=6
        ids=[r for r in elites if r[1]==b]
        assert len(ids)==int(e)
        for g,_,uid,mob,level in ids:
            assert g==group and mob==z['elite'] and [3,3,3,3,5,5][i]<=int(level)<=[3,3,6,6,8,8][i]
        normal+=int(n)
        rare+=int(e)
        both+=int(int(n)>0 and int(e)>0)
    result.append(dict(zone=z['name'],normal=normal,elite=rare,mixed=both,expectedPct=z['elite_pct']))
    print(i,normal,rare,both)
paths=[manifest,jar,log,atlas,Path('review/m4/probe/SampleProbe.java'),base/'server/plugins/SampleProbe.jar']
out=dict(hashes={p.as_posix():sha(p) for p in paths},zones=result,elites=[list(row) for row in elites])
dest=Path('review/m4/sample-paper.json')
if dest.exists():assert json.loads(dest.read_text(encoding='utf8'))==out
else:dest.write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8')
