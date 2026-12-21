"""V4 solo primary attack pace. No changes to the packaged game."""
from pathlib import Path
import subprocess, hashlib, csv, json, tempfile
if not __debug__:raise RuntimeError("checks required")
root=Path.cwd()
base=root/'.runtime_sandbox/m4_trail_walk'
jar=base/'target/AshenRPG.jar'
review=root/'review/m4'
source=root/'tools/m4/EntryRisk.java'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(jar)=='e0e779629071afaecb4304335be5913280a6617de4dd05cdd1baf283410a6188'
import math,zipfile,collections,sys
with zipfile.ZipFile(jar) as archive:
    monsters=json.loads(archive.read('config/tower_mobs.json'))
    areas={str(r['zone']):r for r in json.loads(archive.read('config/terrain_v4.json')) if r['floor']==7}
    for name in ('items','runes','classes','stats','races','skills','recipes','enhancement'):
        file='config/'+name+'.yml'
        assert archive.read(file)==(base/'src/main/resources'/file).read_bytes()==(root/'src/main/resources'/file).read_bytes()
args=(base.parent/'m4_supply/fixture.args').read_text()
deps=[d for d in args.split('"')[1].split(';')[3:] if d]
assert all('.m2/' in dep.replace('\\','/') for dep in deps)
with tempfile.TemporaryDirectory(dir=base,prefix='journey_') as folder:
    work=Path(folder)
    cp=work/'cp.args'
    cp.write_text('-cp\n"'+work.name+';target/AshenRPG.jar;'+';'.join(deps)+'"\n')
    subprocess.run(['javac','-encoding','UTF-8','-proc:none','@'+str(cp),'-d',work,source,*[source.with_name(f+'.java') for f in ('ClassJourney','TowerJourney','ArmorJourney','HuntPace')]],cwd=base,check=True)
    for name in ('a','b'):
        subprocess.run(['java','-Xmx384m','@'+str(cp),'com.ashenrealms.rpg.world.valthera.ClassJourney',work/name,review/'terrain-v4'],cwd=base,check=True)
    assert sha(work/'a')==sha(work/'b')
    data=(work/'a').read_text(encoding='utf8')


jobs=['VANGUARD','ARCANIST','RANGER','WARDEN']
rows=list(csv.DictReader(data.splitlines(),delimiter='\t'))
runs={}
for raw in rows:
    job=raw.pop('job')
    row={k:int(v) for k,v in raw.items()}
    m,i,f=[row[k] for k in ('policy','sample','floor')]
    key=job,m,i,f
    assert key not in runs
    assert row['ticks']==row['busy']+row['wait']
    assert row['busy']==row['normalTicks']+row['eliteTicks']
    assert row['guardians']==1 and row['minis']==(2 if f==7 else 1)
    assert row['count']==row['ordinary']+row['elite']+row['minis']+row['guardians']
    assert 0<=row['crit']<=row['swings'] and row['swings']>=row['count']-2
    assert row['armor']==4 or (m==1 and f==6 and 0<=row['armor']<4)
    assert f==1 or row['unarmed']==0
    assert row['start']==(runs[job,m,i,f-1]['end'] if f>1 else 1)
    assert row['end']>=[8,16,23,30,37,45,50][f-1]
    if m==1 and f<=5:assert row==dict(runs[job,0,i,f],policy=1)
    runs[key]=row
assert len(runs)==5600
old={(int(r['policy']),int(r['floor'])):r for r in csv.DictReader((review/'armor-journey.tsv').read_text().splitlines(),delimiter='\t')}
out=['job mode floor kills50 kills90 minutes50 minutes90 busy50 wait50 normalSeconds50 eliteSeconds50 armorComplete'.replace(' ','\t')]
for job in jobs:
    for mode in [0,1]:
        for f in range(1,9):
            g=[runs[job,mode,i,f] if f<8 else {k:sum(runs[job,mode,i,j][k] for j in range(1,8)) for k in row} for i in range(100)]
            def q(k,p=50):return sorted(r[k] for r in g)[p-1]
            if job=='VANGUARD':
                for p in [50,90]:
                    assert q('count',p)==int(old[mode,f]['total'+str(p)])
                    assert q('armorWait',p)==int(old[mode,f]['extra'+str(p)])
            def seconds(t,k):
                samples=sorted(r[t]/r[k]/20 for r in g if r[k])
                return round(samples[(len(samples)-1)//2],2)
            line=[job,mode,f,q('count'),q('count',90),*[round(x/1200,2) for x in [q('ticks'),q('ticks',90),q('busy'),q('wait')]],
                seconds('normalTicks','ordinary'),seconds('eliteTicks','elite'),sum(r['armor']==4 for r in g) if f<8 else 100]
            if f==8 or (mode==1 and f>=5):print(*line)
            out.append('\t'.join(map(str,line)))
print('encounters',sum(r['ordinary']+r['elite'] for r in runs.values()),'swings',sum(r['swings'] for r in runs.values()))
assert sys.argv[1:] in ([],['--write'])
for dest,body in [('class-journey.tsv','\n'.join(out)+'\n'),('class-samples.tsv',data)]:
    if '--write' in sys.argv:(review/dest).write_bytes(body.encode())
    else:assert (review/dest).read_bytes()==body.encode()
