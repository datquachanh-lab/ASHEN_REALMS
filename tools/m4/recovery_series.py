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
with tempfile.TemporaryDirectory(dir=base,prefix='recovery_') as folder:
    work=Path(folder)
    cp=work/'cp.args'
    cp.write_text('-cp\n"'+work.name+';target/AshenRPG.jar;'+';'.join(deps)+'"\n')
    original=base/'src/test/java/com/ashenrealms/rpg/skills'
    fixture=(original/'BridgeFixture.java').read_text(encoding='utf8')
    needle='new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT)'
    assert fixture.count(needle)==1
    (work/'BridgeFixture.java').write_text(fixture.replace(needle,'RecoverySeries.freshResources()'),encoding='utf8')
    subprocess.run(['javac','-encoding','UTF-8','-proc:none','@'+str(cp),'-d',work,source,source.with_name('RecoveryDriver.java'),source.with_name('RecoverySeries.java'),work/'BridgeFixture.java',original/'KitFixture.java'],cwd=base,check=True)
    import sqlite3
    for name in ('a','b'):
        subprocess.run(['java','-Xmx384m','@'+str(cp),'com.ashenrealms.rpg.skills.RecoverySeries',work/name,review/'terrain-v4'],cwd=base,check=True)
        db=sqlite3.connect((work/(name+'.db')).as_uri()+'?mode=ro&immutable=1',uri=True)
        try:
            assert db.execute('pragma integrity_check').fetchall()==[('ok',)]
            assert db.execute('select count(*) from players join character_generations using(uuid) where generation_id=1').fetchone()==(1680,)
        finally:db.close()
    assert sha(work/'a')==sha(work/'b')
    data=(work/'a').read_text(encoding='utf8')

from statistics import median
rows=list(csv.DictReader(data.splitlines(),delimiter='\t'))
assert len(rows)==8400
old=list(csv.DictReader((review/'combo-waves.tsv').read_text(encoding='utf8').splitlines(),delimiter='\t'))
def key(r):return r['job'],int(r['floor']),int(r['mode']),int(r['seed']),int(r['wave'])
baseline={key(r):r for r in old}
assert len(baseline)==2100
groups=collections.defaultdict(list)
for r in rows:
    job,f,mode,seed,wave=key(r)
    on,pause=int(r['enabled']),int(r['pause'])
    if not on:
        assert float(r['mpGain'])==float(r['staGain'])==0
    if not mode or (not on and (pause==300 or wave==1)):
        assert baseline[key(r)]=={k:r[k] for k in old[0]},(r,baseline[key(r)])
    groups[job,f,mode,pause,on,seed].append(r)
assert len(groups)==1680
times={}
for k,group in groups.items():
    assert [int(r['wave']) for r in group]==[1,2,3,4,5]
    for pool in ('mp','sta'):
        gain=float(group[0][pool+'Gain'])
        cap=float(group[0][pool])
        assert all(float(r[pool+'Gain'])==gain and 0<=float(r[pool])<=cap and 0<=float(r[pool+'End'])<=cap for r in group)
        assert all(float(b[pool])>=float(a[pool+'End']) for a,b in zip(group,group[1:]))
        assert cap+gain-sum(float(r[pool+'Cost']) for r in group)<=float(group[-1][pool+'End'])+.001,(k,pool)
    times[k]=sum(int(r['ticks']) for r in group)/20
lines=['job\tfloor\tmode\tpause_s\toff_s\ton_s\tsaved_s\tmpGainMedian\tstaGainMedian']
for job,f,mode,pause in sorted(set(k[:4] for k in groups)):
    keys=[(job,f,mode,pause,1,i) for i in range(5)]
    on=median(times[k] for k in keys)
    off=median(times[job,f,mode,pause,0,i] for i in range(5))
    gain=[median(float(groups[k][0][p+'Gain']) for k in keys) for p in ('mp','sta')]
    lines.append('\t'.join(map(str,[job,f,mode,pause//20,off,on,round(off-on,2),*gain])))
assert len(lines)==169
for file,value in [('recovery-waves.tsv',data),('recovery-series.tsv','\n'.join(lines)+'\n')]:
    path=review/file
    if sys.argv[1:]==['--write']:path.write_text(value,encoding='utf8',newline='\n')
    assert path.read_text(encoding='utf8')==value
    print(file,sha(path))
