"""Verify offline artifacts before Paper, then compare field samples on the stopped course."""
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import Counter
from contextlib import closing
import hashlib,json,sqlite3,sys,re,zipfile,yaml
if not __debug__:raise RuntimeError("assertions required")
base=Path('.runtime_sandbox/m4_activity')
play=base.parent/'m4_bossbook/activity'
server=play/'server'
jar=base/'target/AshenRPG.jar'
seed=base.parent/'m4_bossbook/course/server/plugins/AshenRPG/ashen_realms.db'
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
files=[seed,jar,base/'package.log',doc/'probe/ActivityProbe.java',doc/'probe/BossHealthProbe.java',Path('tools/m4/run_meadow.py'),Path('tools/m4/audit_activity.py')]
previous=base.parent/'m4_forgewallet'
assert digest(previous/'target/AshenRPG.jar')=='d99afb12229528ab65fbf464221ed08f0783f2f69763ac1e0b0219f8def81002'
changed=[p for p in inputs if not (previous/p).is_file() or p.read_bytes()!=(previous/p).read_bytes()]
assert sorted(p.name for p in changed)==['HuntActivityTest.java','HuntDirectory.java','PaperSkills.java','PaperValthera.java']
assert not any(not p.relative_to(previous).is_file() for p in (previous/'src').rglob('*') if p.is_file())
files.extend(changed)
for run,count in [('focused',259),('regression',1880)]:
    log=base/(run+'.log')
    files.append(log)
    assert 'BUILD SUCCESS' in log.read_text(errors='replace')
    suites=[ET.parse(p).getroot() for p in (base/(run+'-xml')).glob('TEST-*.xml')]
    cases=[t for s in suites for t in s.findall('testcase')]
    assert len(cases)==count and not any(t.find(tag) is not None for t in cases for tag in ['failure','error','skipped'])
    for name in ['appliesRealCapsAndRejectsInconsistentSamples','onlyCurrentFieldUsesSnapshotAcrossSevenFloors(Path)','cityAndArenaNeverShowHuntPressure(Path)']:
        assert sum(t.get('name')==name for t in cases)==1
    if run=='regression':
        assert len(suites)==254
        old=[ET.parse(p).getroot() for p in (previous/'regression-xml').glob('TEST-*.xml')]
        ids=lambda suites:Counter((t.get('classname'),t.get('name')) for s in suites for t in s.findall('testcase'))
        assert ids(old).total()==1877 and not (ids(old)-ids(suites))
        assert {p.name:digest(p) for p in (base/'regression-xml').glob('TEST-*.xml')}=={p.name:digest(p) for p in (base/'target/surefire-reports').glob('TEST-*.xml')}
        assert sum(t.get('name')=='stoneHintFollowsLastUpgradeAndActualDropThresholds' for t in cases)==1
assert 'BUILD SUCCESS' in (base/'package.log').read_text(errors='replace')
with zipfile.ZipFile(jar) as z:
    upgrades=yaml.safe_load(z.read('config/enhancement.yml'))['tier-upgrades']
    assert [(r['from'],r['to'],r['stone-tier']) for r in upgrades]==[(f'T{i}',f'T{i+1}',f'T{i}') for i in range(1,7)]
    for p in (base/'target/classes').rglob('*.class'):
        assert p.read_bytes()==z.read(p.relative_to(base/'target/classes').as_posix())
print('offline verified',digest(jar))
if sys.argv[1:]==['--offline']:sys.exit(0)
assert not sys.argv[1:] and digest(jar)==digest(server/'plugins/AshenRPG.jar')

from run_meadow import report
for path,h in report['sha256'].items():
    if '/server/' in path:assert digest(Path(path))==h
log=play/'paper.log'
s=log.read_text(encoding='utf8',errors='replace')
assert s.count('activity-verified')==1 and 'All dimensions are saved' in s and 'schema v4' in s
assert not any(k in s for k in ('activity-failed','joined the game','has not responded','Valthera retiring'))
errors=[line for line in s.splitlines() if 'ERROR]:' in line]
assert all('Failed to request yggdrasil public key' in line for line in errors)
db=server/'plugins/AshenRPG/ashen_realms.db'
after=snapshot(db)
assert after==snapshot(seed)
rows=re.findall(r'activity-view (\d+) (\d+) (\d+) (\d+) ([^\r\n]+)',s)
assert len(rows)==336
for idx,(zone,slot,num,size,message) in enumerate(rows):
    k,j=divmod(idx,8)
    assert int(zone)==k and int(slot)==[10,11,12,14,15,16][k%6]
    assert int(num)==j%7 and int(size)>2
    assert message==('Đã chạm giới hạn quái gần bạn hoặc trong tầng' if j==6 else 'Vành sinh 18–44 khối · Xét mỗi 5 giây ở 20 TPS')
files.extend([db,log,server/'plugins/ActivityProbe.jar',server/'paper-1.21.4.jar',server/'meadow.tsv',
              server/'plugins/AshenRPG/config.yml'])
out=dict(scope='Actual Paper Husk counts, activityAt and inventory lore. Direct calls, synthetic viewers. No login or client.',
         focused=259,regression=1880,suites=254,fields=42,menuSamples=len(rows),slotsChecked=len(rows)*6,
         loreLengths=dict(Counter(int(r[3]) for r in rows)),observations=[r for r in rows[:8]],tables=len(after),
         errors=errors,sha256={p.as_posix():digest(p) for p in files})
print(out['loreLengths'])
with (play/'audit.json').open('x',encoding='utf8') as f:json.dump(out,f,ensure_ascii=False,indent=2)
