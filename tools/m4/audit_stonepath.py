"""Verify offline artifacts before Paper, then the two stopped Paper sessions."""
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import Counter
from contextlib import closing
import hashlib,json,sqlite3,sys,re,zipfile,yaml
if not __debug__:raise RuntimeError("assertions required")
base=Path('.runtime_sandbox/m4_stonepath')
play=base/'play'
server=play/'server'
jar=base/'target/AshenRPG.jar'
seed=base.parent/'m4_hunt_share/gate-input/fixture.db'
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
assert digest(seed)=='0a39a0ba22583f4de1f7f9fa956dedaa0f445be88c3d4eb497bb1399d0d5e312'
files=[seed,jar,base/'package.log',doc/'probe/StonepathProbe.java',doc/'probe/BossHealthProbe.java',Path('tools/m4/run_surge.py'),Path('tools/m4/audit_stonepath.py')]
for run,count in [('focused',246),('regression',1875)]:
    log=base/(run+'.log')
    files.append(log)
    assert 'BUILD SUCCESS' in log.read_text(errors='replace')
    suites=[ET.parse(p).getroot() for p in (base/(run+'-xml')).glob('TEST-*.xml')]
    cases=[t for s in suites for t in s.findall('testcase')]
    assert len(cases)==count and not any(t.find(tag) is not None for t in cases for tag in ['failure','error','skipped'])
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
files.extend([*logs,db,first,server/'plugins/StonepathProbe.jar',server/'paper-1.21.4.jar',server/'plugins/AshenRPG/config.yml'])
initial=snapshot(seed)
after=snapshot(db)
assert snapshot(first)==after and set(after)==set(initial)
owner=(server/'owners.txt').read_text().splitlines()[0]
assert not initial['item_tx_ledger'] and not initial['material_balances']
assert initial['item_instances']==after['item_instances']==[]
assert [v for v in initial['players'] if v['uuid']!=owner]==[v for v in after['players'] if v['uuid']!=owner]
player,=[v for v in after['players'] if v['uuid']==owner]
old,=[v for v in initial['players'] if v['uuid']==owner]
wallet=Counter(stone_t1=2)
gold=old['gold']+450
kills=0
for r in after['item_tx_ledger']:
    assert r['owner_uuid']==owner and r['owner_generation_id']==1 and r['state']=='DELIVERED'
    assert hashlib.sha256(r['payload_json'].encode()).hexdigest()==r['payload_hash']
    if r['action']!='VALTHERA_MATERIALS_V1':continue
    v=json.loads(r['payload_json'])
    assert v['kill']['mob']=='valthera_ashen_wolf'
    gold+=v['gold']
    wallet.update(v['materials'])
    kills+=1
assert 8<=kills<=160 and player['gold']==gold
assert all(r['owner_uuid']==owner and r['owner_generation_id']==1 for r in after['material_balances'])
assert wallet=={v['material_id']:v['quantity'] for v in after['material_balances']}
runs=[]
for p,warm in zip(logs,['false','true']):
    text=p.read_text(encoding='utf8')
    assert 'All dimensions are saved' in text and 'joined the game' not in text
    assert text.count('stonepath-verified warm='+warm)==1 and 'stonepath-failed' not in text
    lines=re.findall(r'stonepath-case (\d) (\d) (\[.*\])',text)
    assert len(lines)==42
    floors=json.loads((doc/'grade-book.json').read_bytes())['floors']
    for k,(f,i,line) in enumerate(lines):
        assert (int(f),int(i))==(k//6+1,k%6+1)
        tier=min(6,int(f))
        assert f'đá T{tier} để nâng lên T{tier+1}' in line and 'T8' not in line and '% mỗi lần hạ' in line
        selected,x,z=re.search(r'Bãi (\d) · .*?X (-?\d+)  Z (-?\d+)',line).groups()
        zone=floors[int(f)-1]['zones'][int(selected)-1]
        assert [int(x),int(z)] in (zone['center'],zone['gate'])
    actual,=re.findall(r'stonepath-quest (\d+) (\d+) (\[.*\])',text)
    assert int(actual[0])==player['level'] and int(actual[1])==gold and 'đá T1 để nâng lên T2' in actual[2]
    runs.append(dict(synthetic=lines,journal=actual))
assert runs[0]==runs[1]
result=dict(scope='Paper service and guide. One persisted journal from synthetic kills, 42 synthetic positions per boot. No client.',
    focused=246,regression=1875,suites=len(suites),kills=kills,wallet=wallet,**runs[0],
    sha256={p.as_posix():digest(p) for p in files})
print('verified',kills,wallet,runs[0]['journal'])
(play/'audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
