"""Deterministic offline reward pacing comparison. No changes to the packaged game."""
from pathlib import Path
import subprocess, hashlib, csv, json, tempfile
if not __debug__:raise RuntimeError("checks required")
root=Path.cwd()
base=root/'.runtime_sandbox/m4_compass'
jar=base/'target/AshenRPG.jar'
review=root/'review/m4'
source=root/'tools/m4/FarmJourney.java'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(jar)=='2ddac7e1c617e94b1b9efa9675dabde8d55c07da95af8a6eb8ace731a55e78df'
args=(base.parent/'m4_supply/fixture.args').read_text()
deps=[d for d in args.split('"')[1].split(';')[3:] if d]
assert all('.m2/' in dep.replace('\\','/') for dep in deps)
with tempfile.TemporaryDirectory(dir=base,prefix='journey_') as folder:
    work=Path(folder)
    cp=work/'cp.args'
    cp.write_text('-cp\n"'+work.name+';target/classes;'+';'.join(deps)+'"\n')
    subprocess.run(['javac','-encoding','UTF-8','-proc:none','@'+str(cp),'-d',work,source],cwd=base,check=True)
    for name in ('a','b'):
        subprocess.run(['java','-Xmx384m','@'+str(cp),'com.ashenrealms.rpg.world.valthera.FarmJourney',work/name,review/'terrain-v4'],cwd=base,check=True)
    assert sha(work/'a')==sha(work/'b')
    data=(work/'a').read_text(encoding='utf8')
rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(data.splitlines(),delimiter='\t')]
assert len(rows)==28 and len({(r['floor'],r['budget']) for r in rows})==28
for r in rows:
    assert 1<=r['floor']<=7 and r['paths']==500 and r['budget'] in (0,40,80,120)
    assert 0<=max(r['shortGold'],r['shortStone'])<=r['shortEither']<=min(500,r['shortGold']+r['shortStone'])
    assert r['xp50']>0 and r['combined90']>=r['combined50']
    for p in ('50','90'):assert r['combined'+p]>=max(r['upgrade'+p],r['xp'+p])
    if r['budget']:assert r['xp90']<=r['budget']*(r['goal']-r['start'])
    if r['floor']==7:assert r['upgrade90']==0
    print(r['floor'],r['budget'],r['xp50'],r['combined50'],r['combined90'],r['shortEither'])
(review/'farm-journey.tsv').write_text(data,encoding='utf8')
