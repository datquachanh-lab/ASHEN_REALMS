"""Verify offline artifacts before Paper, then the two stopped Paper sessions."""
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import Counter
from contextlib import closing
import hashlib,json,sqlite3,sys,re,zipfile,yaml
if not __debug__:raise RuntimeError("assertions required")
base=Path('.runtime_sandbox/m4_forgewallet')
play=base/'play'
server=play/'server'
jar=base/'target/AshenRPG.jar'
seed=base.parent/'m4_stonepath/play/after-first.db'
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
assert digest(seed)=='c78ef91971e381e7f3b0b86032699fc6418c652abe1698b5d5935eb3f5beb05d'
files=[seed,jar,base/'package.log',doc/'probe/ForgewalletProbe.java',doc/'probe/BossHealthProbe.java',Path('tools/m4/run_surge.py'),Path('tools/m4/audit_forgewallet.py')]
for run,count in [('focused',252),('regression',1877)]:
    log=base/(run+'.log')
    files.append(log)
    assert 'BUILD SUCCESS' in log.read_text(errors='replace')
    suites=[ET.parse(p).getroot() for p in (base/(run+'-xml')).glob('TEST-*.xml')]
    cases=[t for s in suites for t in s.findall('testcase')]
    assert len(cases)==count and not any(t.find(tag) is not None for t in cases for tag in ['failure','error','skipped'])
    for name in ['forgeBudgetUsesTheSameGenerationAndNeverDebits','noExtraHuntForEnoughStonesEvenWhenShortOfGold']:
        assert sum(t.get('name')==name for t in cases)==1
    if run=='regression':
        assert len(suites)==253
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
logs=[play/'paper.log',play/'restart.log']
db=server/'plugins/AshenRPG/ashen_realms.db'
first=play/'after-first.db'
files.extend([*logs,db,first,server/'plugins/ForgewalletProbe.jar',server/'paper-1.21.4.jar',server/'plugins/AshenRPG/config.yml'])

initial=snapshot(seed)
assert snapshot(first)==snapshot(db)==initial
assert digest(base/'gate-input/fixture.db')==digest(seed)
owner=(server/'owners.txt').read_text().splitlines()[0]
player,=[v for v in initial['players'] if v['uuid']==owner]
assert player['gold']==583 and player['level']==2
stones,=[v for v in initial['material_balances'] if v['owner_uuid']==owner and v['material_id']=='stone_t1']
assert stones['quantity']==2 and stones['owner_generation_id']==1
assert not initial['item_instances']
reports=[]
for log,warm in zip(logs,['false','true']):
    text=log.read_text(encoding='utf8')
    assert 'All dimensions are saved' in text and 'joined the game' not in text
    assert text.count('forgewallet-verified warm='+warm)==1 and 'forgewallet-failed' not in text
    budget=re.findall(r'forgewallet-case (\d+) (\d+) (\d+) (\d+) ([^\r\n]+)',text)
    reads=re.findall(r'forgewallet-read \d+ (\[.*\])',text)
    assert len(reads)==2 and reads[0]==reads[1]
    assert 'Đá T1 2/2' in reads[0] and 'Vàng 583/200' in reads[0] and 'thiếu' not in reads[0]
    assert len(budget)==28
    for n,(floor,qty,gold,count,line) in enumerate(budget):
        floor,qty,gold,count=map(int,(floor,qty,gold,count))
        assert floor==1+n//4
        rule=upgrades[min(floor,6)-1]
        dc=rule['stone-cost']-qty
        dg=rule['gold-cost']-gold
        assert dc==1-n%2 and dg==1-(n//2)%2
        assert count==2*dc and line.count('(thiếu 1)')==dc+dg
        assert f"Đá {rule['stone-tier']} {qty}/{rule['stone-cost']}" in line
        assert f"Vàng {gold}/{rule['gold-cost']}" in line
    reports.append(dict(quotes=budget,reads=reads))
assert reports[0]==reports[1]
result=dict(scope='Paper read-only journal, two reads per session and 28 constructed wallet cases. No client or upgrade.',
    focused=252,regression=1877,suites=len(suites),tables=len(initial),**reports[0],
    sha256={p.as_posix():digest(p) for p in files})
print('verified',len(initial),reports[0]['reads'][0])
(play/'audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
