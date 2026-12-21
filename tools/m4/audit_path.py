"""Read-only verification of the two stopped quest path sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_quest_path")
play=base/"play"
server=play/"server"
seed=base/"gate-input/fixture.db"
db=server/"plugins/AshenRPG/ashen_realms.db"
jar=base/"target/AshenRPG.jar"
assert jar.read_bytes()==(server/"plugins/AshenRPG.jar").read_bytes()
inputs=[p for p in Path("src").rglob("*") if p.is_file()]+[Path("pom.xml")]
assert all(p.read_bytes()==(base/p).read_bytes() for p in inputs)
def snapshot(p):
    assert not list(p.parent.glob(p.name+"-*"))
    with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as c:
        assert c.execute("pragma integrity_check").fetchone()==("ok",)
        c.row_factory=sqlite3.Row
        return {k:sorted(map(dict,c.execute('select * from "' + k.replace('"','""') + '"')),key=repr)
                for k, in c.execute("select name from sqlite_master where type='table'")}
before=snapshot(seed)
after=snapshot(db)
owners=(base/'gate-input/owners.txt').read_text().splitlines()
assert len(set(owners))==len(owners)==2
assert before.keys()==after.keys()
first=play/'after-first.db'
if first.exists():assert snapshot(first)==after
for k in before:
    if k not in ('players','player_floors','item_tx_ledger'):assert before[k]==after[k],k
old={r['tx_id']:r for r in before['item_tx_ledger']}
new={r['tx_id']:r for r in after['item_tx_ledger']}
assert old.items()<=new.items() and len(new)==len(old)+2
receipts=[]
for i,(owner,step,gold) in enumerate(zip(owners,[5,1],[750,150])):
    r,=[new[k] for k in new.keys()-old.keys() if new[k]['owner_uuid']==owner]
    assert r['state']=='DELIVERED' and r['owner_generation_id']==1 and r['delivery_attempt'] is None
    assert r['action']=='VALTHERA_QUEST_V1' and r['request_key']==f'VALTHERA_QUEST_V1/{owner}/1/step/{step}'
    assert hashlib.sha256(r['payload_json'].encode()).hexdigest()==r['payload_hash']
    p=json.loads(r['payload_json'])
    assert p['quest']==f'q_world_01_0{step}' and p['gold']==gold and not p['stones']
    assert sorted(p['proofs'])==([] if i else ['floor_01_seal','solar_heart'])
    receipts.append(dict(owner=owner,tx=r['tx_id'],payload=p,checksum=r['payload_hash']))
    a,=[v for v in before['players'] if v['uuid']==owner]
    b,=[v for v in after['players'] if v['uuid']==owner]
    a['gold']+=gold
    a['updated_at']=b['updated_at']
    if not i:
        floor,=[v for v in before['player_floors'] if v['uuid']==owner]
        assert floor['unlocked_floors']=='[1]' and floor['obtained_seals']=='[]'
        floor.update(unlocked_floors='[1,2]',obtained_seals='["floor_01_seal"]')
for k in ('players','player_floors'):assert sorted(before[k],key=repr)==after[k],k
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[637,1736]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1736
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
runs=[]
for mode,name in [("false","paper.log"),("true","restart.log")]:
    p=play/name
    logs.append(p)
    text=p.read_text(encoding="utf8")
    assert "All dimensions are saved" in text and "path-failed" not in text
    suffix="4 claimed=true" if mode=="false" else "5 claimed=false"
    assert text.count(f"path-verified warm={mode} owner={owners[0]} generation=1 wrong={suffix} second={owners[1]} wallet=7/4,1/2")==1
    runs.append([s for s in text.splitlines() if "path-" in s or "ERROR]:" in s or "Missing data pack" in s])

files=[Path("review/m4/probe/PathFixture.java"),jar,db,seed,*logs,server/"plugins/PathProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/PathProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),server/"paper-1.21.4.jar"]
if first.exists():files.append(first)
print(json.dumps(dict(scope="Paper quest journal, two synthetic owners. No physical clicks or traversal.",inputs=len(inputs),
    focused=637,regression=1736,suites=len(suites),tables_checked=len(before),receipts=receipts,first_snapshot=first.exists(),runs=runs,
    hashes={str(p.as_posix()):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
