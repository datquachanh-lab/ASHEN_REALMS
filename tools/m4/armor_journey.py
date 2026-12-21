"""Deterministic offline reward pacing comparison. No changes to the packaged game."""
from pathlib import Path
import subprocess, hashlib, csv, json, tempfile
if not __debug__:raise RuntimeError("checks required")
root=Path.cwd()
base=root/'.runtime_sandbox/m4_compass'
jar=base/'target/AshenRPG.jar'
review=root/'review/m4'
source=root/'tools/m4/TowerJourney.java'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(jar)=='2ddac7e1c617e94b1b9efa9675dabde8d55c07da95af8a6eb8ace731a55e78df'
args=(base.parent/'m4_supply/fixture.args').read_text()
deps=[d for d in args.split('"')[1].split(';')[3:] if d]
assert all('.m2/' in dep.replace('\\','/') for dep in deps)
with tempfile.TemporaryDirectory(dir=base,prefix='journey_') as folder:
    work=Path(folder)
    cp=work/'cp.args'
    cp.write_text('-cp\n"'+work.name+';target/AshenRPG.jar;'+';'.join(deps)+'"\n')
    subprocess.run(['javac','-encoding','UTF-8','-proc:none','@'+str(cp),'-d',work,source,source.with_name('ArmorJourney.java')],cwd=base,check=True)
    for name in ('a','b'):
        subprocess.run(['java','-Xmx384m','@'+str(cp),'com.ashenrealms.rpg.world.valthera.ArmorJourney',work/name,review/'terrain-v4'],cwd=base,check=True)
    assert sha(work/'a')==sha(work/'b')
    data=(work/'a').read_text(encoding='utf8')
rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(data.splitlines(),delimiter='\t')]
assert len(rows)==2100
by={}
for r in rows:
    key=r['policy'],r['sample'],r['floor']
    m,i,f=key
    assert key not in by and 0<=m<3 and 0<=i<100 and 1<=f<=7
    by[key]=r
    assert r['start']==(1 if f==1 else by[m,i,f-1]['end'])
    assert r['kills']==r['gate']+r['waits']+1
    assert r['waits']==r['baseWait']+r['stoneWait']+r['goldWait']
    assert r['mini']==(r['waits']//41 if m==2 else 0)
    assert r['finished']==4 or (m==1 and f==6)
    if f==7:
        for field in ('attempts','stones'):
            assert sum(by[m,i,j][field] for j in range(1,8))==sum(by[0,i,j][field] for j in range(1,8))
    if m==1 and f<6:assert all(by[0,i,f][k]==v for k,v in r.items() if k!='policy')
lines=['policy floor total50 total90 extra50 extra90 delayed stoneWait goldWait baseWait extraMini tries50 stones50 gold50 finishedAll'.replace(' ','\t')]
for m in range(3):
    for f in range(1,9):
        group=[by[m,i,f] if f<8 else {k:sum(by[m,i,j][k] for j in range(1,8)) for k in rows[0]} for i in range(100)]
        def p(key,idx=49):return sorted(r[key] for r in group)[idx]
        line=[m,f,p('kills'),p('kills',89),p('waits'),p('waits',89),sum(r['waits']>0 for r in group),
              *(sum(r[k] for r in group) for k in ('stoneWait','goldWait','baseWait','mini')),
              p('attempts'),p('stones'),p('spent'),sum(r['finished']==4 for r in group) if f<8 else 100]
        lines.append('\t'.join(map(str,line)))
        print(*line)
print('raw sha256',hashlib.sha256(data.encode()).hexdigest())
(review/'armor-journey.tsv').write_text('\n'.join(lines)+'\n',encoding='utf8')
