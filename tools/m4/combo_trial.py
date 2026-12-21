"""Combat bridge rotations in static packs. No changes to the packaged game."""
from pathlib import Path
import subprocess, hashlib, csv, json, tempfile
if not __debug__:raise RuntimeError("checks required")
root=Path.cwd()
base=root/'.runtime_sandbox/m4_trail_walk'
jar=base/'target/AshenRPG.jar'
review=root/'review/m4'
source=root/'tools/m4/ComboTrial.java'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(jar)=='e0e779629071afaecb4304335be5913280a6617de4dd05cdd1baf283410a6188'
import math,zipfile,collections,sys
with zipfile.ZipFile(jar) as archive:
    for name in ('items','runes','classes','stats','races','skills','recipes','enhancement'):
        file='config/'+name+'.yml'
        assert archive.read(file)==(base/'src/main/resources'/file).read_bytes()==(root/'src/main/resources'/file).read_bytes()
for name in ['BridgeFixture','KitFixture']:
    rel=Path('src/test/java/com/ashenrealms/rpg/skills')/(name+'.java')
    assert sha(base/rel)==sha(root/rel)
args=(base.parent/'m4_supply/fixture.args').read_text()
deps=[d for d in args.split('"')[1].split(';')[3:] if d]
assert all('.m2/' in dep.replace('\\','/') for dep in deps)
with tempfile.TemporaryDirectory(dir=base,prefix='journey_') as folder:
    work=Path(folder)
    cp=work/'cp.args'
    cp.write_text('-cp\n"'+work.name+';target/AshenRPG.jar;'+';'.join(deps)+'"\n')
    subprocess.run(['javac','-encoding','UTF-8','-proc:none','@'+str(cp),'-d',work,source,*[base/'src/test/java/com/ashenrealms/rpg/skills'/(f+'.java') for f in ('BridgeFixture','KitFixture')]],cwd=base,check=True)
    for name in ('a','b'):
        subprocess.run(['java','-Xmx384m','@'+str(cp),'com.ashenrealms.rpg.skills.ComboTrial',work/name,review/'terrain-v4'],cwd=base,check=True)
    assert sha(work/'a')==sha(work/'b') and sha(work/'a.waves')==sha(work/'b.waves')
    waves=(work/'a.waves').read_text(encoding='utf8')
    data=(work/'a').read_text(encoding='utf8')


import re
from statistics import median
groups=collections.defaultdict(list)
allrows={}
for row in csv.DictReader(data.splitlines(),delimiter='\t'):
    for k in ('floor','level','targets','mode','seed','casts','ticks','hp','reports'):row[k]=int(row[k])
    for k in ('mp','mpCost','mpEnd','sta','staCost','staEnd','basic','extra'):row[k]=float(row[k])
    key=tuple(row[k] for k in ('job','floor','rank','targets','mode'))
    slots={int(a):int(b) for a,b in re.findall(r'(\d+)=(\d+)',row['slots'])}
    assert row['casts']==sum(slots.values()) and row['reports']>=row['targets']
    assert row['level']==[8,16,23,30,37,45,50][row['floor']-1]
    assert row['ticks']>0 and row['hp']>0
    assert abs(row['hp']*row['targets']-row['basic']-row['extra'])<.0001
    if row['mode']==0:
        assert set(slots)=={1} and row['extra']==row['mpCost']==row['staCost']==0
    else:
        assert (7 in slots)==(row['mode']==2)
        assert row['mpCost']+row['staCost']>0
    for pool in ('mp','sta'):
        assert 0<=row[pool+'End']<=row[pool]
        assert row[pool+'End']+1e-5>=row[pool]-row[pool+'Cost']
    groups[key].append(row)
    assert (*key,row['seed']) not in allrows
    allrows[*key,row['seed']]=row
assert len(groups)==336 and len(allrows)==1680
summary=['job floor rank targets mob basicSec comboSec ultimateSec comboMP comboSTA ultimateMP ultimateSTA'.replace(' ','\t')]
for (job,f,r,n,m),items in groups.items():
    assert {w['seed'] for w in items}==set(range(5))
    if m:continue
    modes=[groups[job,f,r,n,i] for i in range(3)]
    for column in ['mob','hp','level','mp','sta']:assert len({w[column] for mode in modes for w in mode})==1
    seconds=[median(w['ticks'] for w in mode)/20 for mode in modes]
    costs=[median(w[p] for w in mode) for mode in modes[1:] for p in ('mpCost','staCost')]
    line=[job,f,r,n,items[0]['mob'],*seconds,*costs]
    summary.append('\t'.join(map(str,line)))
    if f==6 and n==3:print(*line)
assert len(summary)==113
print(len(allrows),sum(w['casts'] for w in allrows.values()),sum(w['reports'] for w in allrows.values()),sha(jar))
series={}
for w in csv.DictReader(waves.splitlines(),delimiter='\t'):
    j=w['job']
    f,m,s,k=(int(w[x]) for x in ('floor','mode','seed','wave'))
    key=j,f,m,s,k
    assert key not in series and 1<=k<=5 and w['targets']=='3' and w['rank']=='NORMAL'
    assert abs(float(w['basic'])+float(w['extra'])-3*int(w['hp']))<.0001
    if k==1:
        start=allrows[j,f,'NORMAL',3,m,s]
        assert all(str(v)==w[name] if type(v)!=float else float(w[name])==v for name,v in start.items())
    else:
        prev=series[j,f,m,s,k-1]
        assert prev['mpEnd']==w['mp'] and prev['staEnd']==w['sta']
    if m==0:assert float(w['extra'])==0 and float(w['staCost'])==float(w['mpCost'])==0
    series[key]=w
assert len(series)==2100
stats=['job floor mode seconds50 first50 last50 withSkills outOf25 spentMP50 spentSTA50'.replace(' ','\t')]
for j in sorted({x[0] for x in series}):
    for f in range(1,8):
        for m in range(3):
            seq=[[series[j,f,m,s,k] for k in range(1,6)] for s in range(5)]
            def mid(col,idx=slice(None)):
                return median(sum(float(w[col]) for w in a[idx]) for a in seq)
            active=sum(float(w['mpCost'])+float(w['staCost'])>0 for a in seq for w in a)
            vals=[j,f,m,mid('ticks')/20,mid('ticks',slice(0,1))/20,mid('ticks',slice(4,5))/20,active,25,mid('mpCost'),mid('staCost')]
            stats.append('\t'.join(map(str,vals)))
            if f==6:print(*vals)
assert sys.argv[1:] in ([],['--write'])
for name,body in [('combo-waves.tsv',waves),('combo-series.tsv','\n'.join(stats)+'\n'),('combo-trial.tsv',data),('combo-summary.tsv','\n'.join(summary)+'\n')]:
    dest=review/name
    if '--write' in sys.argv:dest.write_bytes(body.encode())
    else:assert dest.read_bytes()==body.encode()
