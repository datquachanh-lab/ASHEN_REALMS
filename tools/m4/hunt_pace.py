"""Deterministic offline reward pacing comparison. No changes to the packaged game."""
from pathlib import Path
import subprocess, hashlib, csv, json, tempfile
if not __debug__:raise RuntimeError("checks required")
root=Path.cwd()
base=root/'.runtime_sandbox/m4_strength'
jar=base/'target/AshenRPG.jar'
review=root/'review/m4'
source=root/'tools/m4/TowerJourney.java'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(jar)=='fdc4a2797c63015f5cb8ba70a6c82ecef86e22e2495395d98039d5350899f75c'
args=(base.parent/'m4_supply/fixture.args').read_text()
deps=[d for d in args.split('"')[1].split(';')[3:] if d]
assert all('.m2/' in dep.replace('\\','/') for dep in deps)
with tempfile.TemporaryDirectory(dir=base,prefix='journey_') as folder:
    work=Path(folder)
    cp=work/'cp.args'
    cp.write_text('-cp\n"'+work.name+';target/AshenRPG.jar;'+';'.join(deps)+'"\n')
    subprocess.run(['javac','-encoding','UTF-8','-proc:none','@'+str(cp),'-d',work,source,source.with_name('ArmorJourney.java'),source.with_name('HuntPace.java')],cwd=base,check=True)
    for name in ('a','b'):
        subprocess.run(['java','-Xmx384m','@'+str(cp),'com.ashenrealms.rpg.world.valthera.HuntPace',work/name,review/'terrain-v4'],cwd=base,check=True)
    assert sha(work/'a')==sha(work/'b')
    data=(work/'a').read_text(encoding='utf8')
rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(data.splitlines(),delimiter='\t')]
assert len(rows)==4200
by={}
for row in rows:
    k=tuple(row[n] for n in ['mode','sample','floor','sec'])
    assert k not in by
    by[k]=row
    n=row['ordinary']+row['elite']
    assert n==row['spawned']-row['left'] and row['count']>=n+1
    assert row['ticks']==row['busy']+row['wait']
    assert row['pulses']==row['ticks']//row['interval']>=row['spawned'] and row['interval']==100
    assert row['ticks']>=row['interval']*n and row['wait']>=row['interval'] and 0<=row['left']<=6
    assert row['waits']==row['stone']+row['cash']+row['base']
    assert row['finished']==4 or row['floor']==6 and row['mode']==1
    if k[0] and k[2]<6:assert all(by[0,*k[1:]][key]==v for key,v in row.items() if key!='mode')
old={(int(r['policy']),int(r['floor'])):r for r in csv.DictReader((review/'armor-journey.tsv').read_text().splitlines(),delimiter='\t')}
out=['strategy seconds floor kills50 kills90 minutes50 minutes90 waiting50 combat50 stoneWait cashWait baseWait armorComplete'.replace(' ','\t')]
for mode in range(2):
    for sec in (3,6,10):
        for f in range(1,9):
            group=[by[mode,i,f,sec] if f<8 else {key:sum(by[mode,i,j,sec][key] for j in range(1,8)) for key in rows[0]} for i in range(100)]
            def q(key,p=50):return sorted(r[key] for r in group)[p-1]
            assert all(q('count',p)==int(old[mode,f]['total'+str(p)]) for p in (50,90))
            line=[mode,sec,f,q('count'),q('count',90),*[round(t/1200,2) for t in (q('ticks'),q('ticks',90),q('wait'),q('busy'))],
                  *(sum(r[key] for r in group) for key in ('stone','cash','base')),
                  sum(r['finished']==4 for r in group) if f<8 else 100]
            out.append('\t'.join(map(str,line)))
            if f>=6:print(*line)
print('SHA-256 LF',hashlib.sha256(data.encode()).hexdigest())
(review/'hunt-pace.tsv').write_bytes(('\n'.join(out)+'\n').encode())
