"""Verify offline artifacts before Paper, then compare obstructed and clear arenas before and after the change."""
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import Counter
from contextlib import closing
import hashlib,json,sqlite3,sys,re,zipfile
if not __debug__:raise RuntimeError("assertions required")
base=Path('.runtime_sandbox/m4_clearance')
play=base/'clearance'
server=play/'server'
jar=base/'target/AshenRPG.jar'
seed=base.parent/'m4_heritage/gate-input/fixture.db'
doc=Path('review/m4')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot(p):
    assert not list(p.parent.glob(p.name+'-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as c:
        assert c.execute("pragma integrity_check").fetchone()==("ok",)
        c.row_factory=sqlite3.Row
        return {k:sorted(map(dict,c.execute('select * from "' + k.replace('"','""') + '"')),key=repr)
                for k, in c.execute("select name from sqlite_master where type='table'")}
inputs=sorted(p for p in Path('src').rglob('*') if p.is_file())+[Path('pom.xml')]
assert all(p.read_bytes()==(base/p).read_bytes() for p in inputs)
assert set(inputs)=={p.relative_to(base) for p in (base/'src').rglob('*') if p.is_file()}|{Path('pom.xml')}
assert digest(seed)=='5567953ba899ee1acfe681fc9472d85c932081b376fd22d9261b8abe816bab2f'
files=[seed,jar,base/'package.log',doc/'probe/ObstructionProbe.java',doc/'probe/BossHealthProbe.java',Path('tools/m4/run_surge.py'),Path('tools/m4/audit_clearance.py')]
previous=base.parent/'m4_trialguard'
assert digest(previous/'target/AshenRPG.jar')=='c963d7f5f8975139f96e799526ce737c6c5c1ba041d0e787ee3fbd3cd1ea3756'
changed=[p for p in inputs if not (previous/p).is_file() or p.read_bytes()!=(previous/p).read_bytes()]
assert sorted(p.name for p in changed)==['GuardianArena.java','GuardianOccupancyTest.java']
assert not any(not p.relative_to(previous).is_file() for p in (previous/'src').rglob('*') if p.is_file())
files.extend(changed)
for run,count in [('focused',274),('regression',1886)]:
    log=base/(run+'.log')
    files.append(log)
    assert 'BUILD SUCCESS' in log.read_text(errors='replace')
    suites=[ET.parse(p).getroot() for p in (base/(run+'-xml')).glob('TEST-*.xml')]
    cases=[t for s in suites for t in s.findall('testcase')]
    assert len(cases)==count and not any(t.find(tag) is not None for t in cases for tag in ['failure','error','skipped'])
    for name in ['bystanderAtSearchEdgeAndVerticalLimits','largeGuardianNeverAppearsOverAPlayerAtCenter','registeredGroupAtNorthRallyLeavesCenterFree']:
        assert sum(t.get('name')==name for t in cases)==1
    if run=='regression':
        assert len(suites)==256
        old=[ET.parse(p).getroot() for p in (previous/'regression-xml').glob('TEST-*.xml')]
        ids=lambda suites:Counter((t.get('classname'),t.get('name')) for s in suites for t in s.findall('testcase'))
        assert ids(old).total()==1883 and not (ids(old)-ids(suites))
        assert {p.name:digest(p) for p in (base/'regression-xml').glob('TEST-*.xml')}=={p.name:digest(p) for p in (base/'target/surefire-reports').glob('TEST-*.xml')}
assert 'BUILD SUCCESS' in (base/'package.log').read_text(errors='replace')
with zipfile.ZipFile(jar) as z:
    for p in (base/'target/classes').rglob('*.class'):
        assert p.read_bytes()==z.read(p.relative_to(base/'target/classes').as_posix())
print('offline verified',digest(jar))
if sys.argv[1:]==['--offline']:sys.exit(0)
assert not sys.argv[1:] and digest(jar)==digest(server/'plugins/AshenRPG.jar')



baseline=previous/'obstruction'
def binaries(root):
    server=root/'server'
    probe=server/'plugins/ObstructionProbe.jar'
    files.extend([probe,server/'paper-1.21.4.jar',server/'plugins/AshenRPG.jar'])
    with zipfile.ZipFile(probe) as z:
        return {k:z.read(k) for k in z.namelist() if k.endswith('.class')}
assert binaries(baseline)==binaries(play)
assert digest(baseline/'server/plugins/AshenRPG.jar')==digest(previous/'target/AshenRPG.jar')
assert digest(baseline/'server/paper-1.21.4.jar')==digest(server/'paper-1.21.4.jar')
def collect(root,tag):
    db=root/'server/plugins/AshenRPG/ashen_realms.db'
    first=root/'after-first.db'
    assert snapshot(db)==snapshot(first)==snapshot(seed)
    files.extend([db,first])
    runs=[]
    for name,warm in [('paper.log','false'),('restart.log','true')]:
        path=root/name
        files.append(path)
        s=path.read_text(encoding='utf8',errors='replace')
        assert s.count(tag+'-verified warm='+warm)==1 and s.count('All dimensions are saved')==1
        assert 'schema v4' in s and 'Paper 1.21.4-232' in s
        assert not any(k in s for k in (tag+'-failed','joined the game','has not responded','java.sql.SQLException:'))
        errors=[line for line in s.splitlines() if 'ERROR]:' in line]
        assert all('Failed to request yggdrasil public key' in line for line in errors)
        rows=re.findall(tag+r'-blocked (\d+) (\d+) (\S+) (\d+)',s)
        sites=re.findall(tag+r'-site (\d+) (\w+) (\w+) (\d+) (\d+) (-?\d+) (-?\d+)',s)
        assert len(rows)==len(sites)==7
        assert [int(r[1]) for r in rows]==[2,4,4,11,7,27,28]
        for i,(r,site) in enumerate(zip(rows,sites),1):
            assert int(site[0])==int(r[0])==i and site[3]==r[1]
            assert int(site[-1])>=0 and int(site[-2])>=0 and int(r[-1])>=0
            assert (r[2]=='none')==(i>=4)
        runs.append(dict(log=name,errors=errors,flanks=sites,relativeXZ=[r[2] for r in rows],micros=[int(r[3]) for r in rows]))
    return runs
old=collect(baseline,'obstruction')
new=collect(play,'clearance')
for a,b in zip(old,new):
    assert a['relativeXZ']==b['relativeXZ'] and a['flanks']==b['flanks']
    print(a['log'],a['micros'],b['micros'])
out=dict(scope='Actual cow at origin in a synthetic arena. Direct site search and real Guardian with two adds after removing the cow. No player login. Single search timings, not tick budgets.',
         focused=274,regression=1886,suites=256,before=old,after=new,tables=len(snapshot(seed)),
         sha256={p.as_posix():digest(p) for p in files})
with (play/'audit.json').open('x',encoding='utf8') as f:json.dump(out,f,ensure_ascii=False,indent=2)
