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
    subprocess.run(['javac','-encoding','UTF-8','-proc:none','@'+str(cp),'-d',work,source],cwd=base,check=True)
    for name in ('a','b'):
        subprocess.run(['java','-Xmx384m','@'+str(cp),'com.ashenrealms.rpg.world.valthera.TowerJourney',work/name,review/'terrain-v4'],cwd=base,check=True)
    assert sha(work/'a')==sha(work/'b')
    data=(work/'a').read_text(encoding='utf8')
rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(data.splitlines(),delimiter='\t')]
assert len(rows)==11200
by={}
for r in rows:
    key=r['budget'],r['mode'],r['sample'],r['floor']
    b,m,i,f=key
    assert key not in by and b in (0,80) and 0<=m<4 and 0<=i<200 and 1<=f<=7
    by[key]=r
    prev=by.get((b,m,i,f-1))
    assert (r['opening'],r['start'])==((0,1) if f==1 else (prev['gold'],prev['end']))
    assert r['goal']<=r['end']<=50 and r['tier']==min(7,f+1)
    assert r['kills']==max(r['levelAt'],r['keyAt'])+1 and r['forgeAt']<=r['keyAt']
    assert (r['attempts']==0)==(f==7)
    assert m or not r['fused']
    assert m>=2 or not r['extraMini']
    assert by[b,0,i,f]['attempts']==r['attempts']
lines=['budget\tmode\tfloor\tkills50\tkills90\tforge50\tlevel50\tlateForge\tlateKey\tfusedTotal\textraMiniTotal']
for b in (0,80):
    for m in range(4):
        totals=sorted(sum(by[b,m,i,f]['kills'] for f in range(1,8)) for i in range(200))
        print('tower',b,m,totals[99],totals[179])
        for f in range(1,8):
            group=[by[b,m,i,f] for i in range(200)]
            def p(key,idx=99):return sorted(r[key] for r in group)[idx]
            line=[b,m,f,p('kills'),p('kills',179),p('forgeAt'),p('levelAt'),sum(r['forgeAt']>r['levelAt'] for r in group),
                  sum(r['keyAt']>r['levelAt'] for r in group),sum(r['fused'] for r in group),sum(r['extraMini'] for r in group)]
            lines.append('\t'.join(map(str,line)))
            print(*line)
print('raw sha256',hashlib.sha256(data.encode()).hexdigest())
(review/'tower-journey.tsv').write_text('\n'.join(lines)+'\n',encoding='utf8')
