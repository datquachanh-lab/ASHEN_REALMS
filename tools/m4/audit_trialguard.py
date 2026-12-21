"""Verify offline artifacts before Paper, then check trial membership and hostile contact on two stopped boots."""
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import Counter
from contextlib import closing
import hashlib,json,sqlite3,sys,re,zipfile
if not __debug__:raise RuntimeError("assertions required")
base=Path('.runtime_sandbox/m4_trialguard')
play=base/'play'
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
files=[seed,jar,base/'package.log',doc/'probe/TrialguardProbe.java',doc/'probe/BossHealthProbe.java',Path('tools/m4/run_surge.py'),Path('tools/m4/audit_trialguard.py')]
previous=base.parent/'m4_activity'
assert digest(previous/'target/AshenRPG.jar')=='08e4e6fdc155474867ad80c03641d90e06a276da43370b3849ae24b28b97cdf6'
changed=[p for p in inputs if not (previous/p).is_file() or p.read_bytes()!=(previous/p).read_bytes()]
assert sorted(p.name for p in changed)==['CombatHits.java','GuardianIsolationTest.java','PaperCombat.java']
assert not any(not p.relative_to(previous).is_file() for p in (previous/'src').rglob('*') if p.is_file())
files.extend(changed)
for run,count in [('focused',271),('regression',1883)]:
    log=base/(run+'.log')
    files.append(log)
    assert 'BUILD SUCCESS' in log.read_text(errors='replace')
    suites=[ET.parse(p).getroot() for p in (base/(run+'-xml')).glob('TEST-*.xml')]
    cases=[t for s in suites for t in s.findall('testcase')]
    assert len(cases)==count and not any(t.find(tag) is not None for t in cases for tag in ['failure','error','skipped'])
    for name in ['outsiderAndParticipantCannotHitEitherWayEvenInDuel','skillCandidateEligibilityFollowsCurrentMembership','bossDamageAndPriorRulesRemainIntact']:
        assert sum(t.get('name')==name for t in cases)==1
    if run=='regression':
        assert len(suites)==255
        old=[ET.parse(p).getroot() for p in (previous/'regression-xml').glob('TEST-*.xml')]
        ids=lambda suites:Counter((t.get('classname'),t.get('name')) for s in suites for t in s.findall('testcase'))
        assert ids(old).total()==1880 and not (ids(old)-ids(suites))
        assert {p.name:digest(p) for p in (base/'regression-xml').glob('TEST-*.xml')}=={p.name:digest(p) for p in (base/'target/surefire-reports').glob('TEST-*.xml')}
assert 'BUILD SUCCESS' in (base/'package.log').read_text(errors='replace')
with zipfile.ZipFile(jar) as z:
    for p in (base/'target/classes').rglob('*.class'):
        assert p.read_bytes()==z.read(p.relative_to(base/'target/classes').as_posix())
print('offline verified',digest(jar))
if sys.argv[1:]==['--offline']:sys.exit(0)
assert not sys.argv[1:] and digest(jar)==digest(server/'plugins/AshenRPG.jar')


db=server/'plugins/AshenRPG/ashen_realms.db'
first=play/'after-first.db'
assert snapshot(db)==snapshot(first)==snapshot(seed)
files.extend([db,first,server/'plugins/TrialguardProbe.jar',server/'paper-1.21.4.jar',server/'owners.txt'])
runs=[]
for name,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/name
    files.append(path)
    s=path.read_text(encoding='utf8',errors='replace')
    assert s.count('trialguard-verified warm='+warm)==1 and s.count('All dimensions are saved')==1
    assert 'schema v4' in s and 'Paper 1.21.4-232' in s
    assert not any(k in s for k in ('trialguard-failed','joined the game','has not responded','java.sql.SQLException:'))
    errors=[line for line in s.splitlines() if 'ERROR]:' in line]
    assert all('Failed to request yggdrasil public key' in line for line in errors)
    rows=[list(map(int,row)) for row in re.findall(r'trialguard-case (\d+) (\d+) (\d+)',s)]
    assert rows==[[f,size,8*size-2] for f in range(1,8) for size in range(1,6)]
    runs.append(dict(log=name,cases=len(rows),contacts=sum(r[-1] for r in rows),errors=errors))
out=dict(scope='Real Paper services, SQLite key checks, synthetic trial membership passed to policy and skill candidate. No player login, attack events or PvP client.',
         focused=271,regression=1883,suites=255,runs=runs,tables=len(snapshot(db)),
         sha256={p.as_posix():digest(p) for p in files})
print(runs)
with (play/'audit.json').open('x',encoding='utf8') as f:json.dump(out,f,ensure_ascii=False,indent=2)
