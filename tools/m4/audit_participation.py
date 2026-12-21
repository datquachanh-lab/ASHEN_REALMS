"""Read-only verification of the two stopped party hunt sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_active_share")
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
assert len(set(owners))==len(owners)==5
assert before.keys()==after.keys()
first=play/'after-first.db'
assert snapshot(first)==after
for k in before:
    if k not in ('players','material_balances','item_tx_ledger'):assert before[k]==after[k],k
assert not before['item_tx_ledger'] and not before['material_balances']
rows=after['item_tx_ledger']
assert len(rows)==5 and len(set(r['tx_id'] for r in rows))==5
receipts=[]
from collections import Counter
wallet=Counter()
gold=0
for r in rows:
    assert r['state']=='DELIVERED' and r['owner_generation_id']==1 and r['delivery_attempt'] is None
    assert hashlib.sha256(r['payload_json'].encode()).hexdigest()==r['payload_hash']
    p=json.loads(r['payload_json'])
    k=p['kill']
    assert k['owner']==owners[0] and k['generation']==1 and k['mob']=='valthera_ashen_wolf'
    actor=r['owner_uuid']
    assert r['request_key']==f"{r['action']}/{k['encounter']}/{actor}/1"
    if actor==owners[0]:
        assert r['action']=='VALTHERA_MATERIALS_V1'
        wallet.update(p['materials'])
        gold+=p['gold']
    else:
        assert r['action']=='PARTY_HUNT_XP_V1' and p['recipient']==dict(id=actor,generation=1,level=1)
        assert 'gold' not in p and 'materials' not in p
    receipts.append(dict(owner=actor,tx=r['tx_id'],payload=p,checksum=r['payload_hash']))
assert all(r['owner_uuid']==owners[0] and r['owner_generation_id']==1 for r in after['material_balances'])
assert {r['material_id']:r['quantity'] for r in after['material_balances']}==wallet
for i,owner in enumerate(owners):
    a,=[v for v in before['players'] if v['uuid']==owner]
    b,=[v for v in after['players'] if v['uuid']==owner]
    if i==0:a['gold']+=gold
    a['xp']+=[22,20,8,0,0][i]
    a['updated_at']=b['updated_at']
    assert a==b
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[456,1786]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1786
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
runs=[]
for mode,name in [("false","paper.log"),("true","restart.log")]:
    p=play/name
    logs.append(p)
    text=p.read_text(encoding="utf8")
    assert "All dimensions are saved" in text and "participation-failed" not in text
    assert text.count(f"participation-verified warm={mode} encounters=2 owners=5")==1
    hits=re.findall(r"participation-size=(\d) encounter=([0-9a-f-]+) tx=([0-9a-f-]+) granted=(true|false)",text)
    assert sorted(int(h[0]) for h in hits)==[2,3]
    for size,encounter,tx,granted in hits:
        assert granted!=mode
        group=[r for r in receipts if r['payload']['kill']['encounter']==encounter]
        assert len(group)==int(size)
        assert sum(r['payload']['xp'] for r in group)==25
        for i,owner in enumerate(owners[:int(size)]):
            r,=[r for r in group if r['owner']==owner]
            assert (r['tx'] if not i else r['payload']['source'])==tx
            assert r['payload']['xp']==((12 if i else 13) if size=='2' else (8 if i else 9))
    runs.append([s for s in text.splitlines() if "participation-" in s or "ERROR]:" in s or "Missing data pack" in s])

assert '  active-party-hunt: true' in (server/"plugins/AshenRPG/config.yml").read_text(encoding="utf8")
assert '  active-party-hunt: false' in Path("src/main/resources/config.yml").read_text(encoding="utf8")
files=[Path("review/m4/probe/ShareFixture.java"),jar,db,seed,*logs,server/"plugins/ParticipationProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/ParticipationProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),server/"paper-1.21.4.jar"]
if first.exists():files.append(first)
print(json.dumps(dict(scope="Paper party and reward services with simulated activity on five synthetic characters. No player events, physical combat or client input.",inputs=len(inputs),
    focused=456,regression=1786,suites=len(suites),tables_checked=len(before),receipts=receipts,first_snapshot=first.exists(),runs=runs,
    hashes={str(p.as_posix()):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
