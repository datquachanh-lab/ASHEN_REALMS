import hashlib, json, sqlite3, re, xml.etree.ElementTree as ET
from contextlib import closing
from pathlib import Path
assert __debug__
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
base=Path('.runtime_sandbox/m4_townwalk45')
report={}
for mode,path,count in [('focused','focused-reports',99),('regression','target/surefire-reports',1996)]:
    log=base/(mode+'.log')
    assert '[INFO] BUILD SUCCESS' in log.read_text(errors='replace')
    files=list((base/path).glob('TEST-*.xml'))
    cases=[test for f in files for test in ET.parse(f).iter('testcase')]
    assert len(cases)==count and not any(t.find(tag) is not None for t in cases for tag in ('failure','error','skipped'))
    assert {'commandAndMenuAgreeAcrossAllUnlocksAndOutages','endlessLinksExplicitlyReturnToFloorEvenAfterSeventhSeal','malformedLinksAndInvalidJournalsDoNotPoint'}<={t.get('name') for t in cases if t.get('classname','').endswith('.TowerDirectoryTest')}
    report[mode]=dict(tests=count,xml=len(files),failures=0,errors=0,skipped=0,log=sha(log))
print(report)
for p in [Path('pom.xml'),*(p for p in Path('src').rglob('*') if p.is_file())]:assert sha(p)==sha(base/p)

from collections import Counter
run=base/'summit-direct01'
seed=Path('.runtime_sandbox/m4_endless/chamber3/server/plugins/AshenRPG/ashen_realms.db')
sample=run/'ran-AshenRPG/ashen_realms.db'
assert sha(seed)=='662615924a5150febe4452b93ce5e9b01a27316fb6954cd9ff71ab15f464e069'
assert not sample.samefile(seed)
jar=base/'target/AshenRPG.jar'
assert sha(jar)==sha(run/'ran-AshenRPG.jar')=='19f7e868f1e410e77e4a1f3444b641e53ce961a21fb0e78e24f56c9dbf667cd3'
probe=Path('tools/m5/DirectTowerProbe.java')
assert sha(probe)==sha(run/probe.name)
log=run/'fit.log'
text=log.read_text(encoding='utf-8',errors='replace')
assert 'survey-error' not in text and 'joined the game' not in text and 'All dimensions are saved' in text
assert text.count('survey-ended summit 63 directions')==1
rows=re.findall(r'direct-ok (\w+) steps=(\d+) stop=(-?\d+),(-?\d+) gate=(-?\d+),(-?\d+)',text)
assert len(rows)==8 and len(set(r[0] for r in rows))==8
for name,n,x,z,u,v in rows:
    assert x==u and abs(int(z)-int(v))==3 and abs(int(z))<abs(int(v))
    assert int(n)>=abs(int(x))+abs(int(z))
def state(path):
    assert not list(path.parent.glob(path.name+'-*'))
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        return {name:Counter(db.execute('select * from "'+name.replace('"','""')+'"'))
                for name, in db.execute("select name from sqlite_master where type='table'")}
before=state(seed)
assert len(before)==16 and state(sample)==before
files=[seed,sample,jar,probe,log,run/'ran.jar',Path('tools/m5/summit_hunt.py')]
report.update(scope='Paper journal reads for seven completed profiles and 63 route choices, Adventure link serialization and block checks. No command dispatch, rendered particles or client movement.',
              routes=[dict(route=name,steps=int(n),stop=[int(x),int(z)],gate=[int(u),int(v)]) for name,n,x,z,u,v in rows],
              unchangedTables=len(before),files={p.as_posix():sha(p) for p in files})
with Path('review/m5/summit05/direct-tower.json').open('x',newline='\n') as f:json.dump(report,f,indent=2)
print('Verified eight gate approaches, 16 unchanged tables')
