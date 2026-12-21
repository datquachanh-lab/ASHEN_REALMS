"""Read-only verification of the two stopped party hunt sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_party_ground")
play=base/"contest"
server=play/"server"
seed=base.parent/'m4_hunt_share/gate-input/fixture.db'
assert hashlib.sha256(seed.read_bytes()).hexdigest()=='0a39a0ba22583f4de1f7f9fa956dedaa0f445be88c3d4eb497bb1399d0d5e312'
db=server/"plugins/AshenRPG/ashen_realms.db"
jar=base/"target/AshenRPG.jar"
assert hashlib.sha256(jar.read_bytes()).hexdigest()=='8e9a5c6d603ec2548880097d08ebaf184d1f1a0e90689e04606da356f8b1ddb5'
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
owners=(seed.parent/'owners.txt').read_text().splitlines()
assert len(set(owners))==len(owners)==5
assert before.keys()==after.keys()
first=play/'after-first.db'
assert snapshot(first)==after
for k in before:
    if k not in ('players','material_balances','item_tx_ledger'):assert before[k]==after[k],k
assert not before['item_tx_ledger'] and not before['material_balances']
rows=after['item_tx_ledger']
assert len(rows)==6 and len(set(r['tx_id'] for r in rows))==6
receipts=[]
from collections import Counter
wallet=Counter()
gold=Counter()
xp=Counter()
events=server/'contest-events.txt'
facts=[line.split() for line in events.read_text().splitlines()]
assert len(facts)==2 and [f[1] for f in facts]==owners[:2] and len(set(f[0] for f in facts))==2
for r in rows:
    assert r['state']=='DELIVERED' and r['owner_generation_id']==1 and r['delivery_attempt'] is None
    assert hashlib.sha256(r['payload_json'].encode()).hexdigest()==r['payload_hash']
    p=json.loads(r['payload_json'])
    k=p['kill']
    assert [k['encounter'],k['owner'],str(k['level'])] in facts and k['playerLevel']==1 and k['generation']==1 and k['mob']=='valthera_ashen_wolf'
    actor=r['owner_uuid']
    assert r['request_key']==f"{r['action']}/{k['encounter']}/{actor}/1"
    xp[actor]+=p['xp']
    if actor==k['owner']:
        assert p['xp']==9
        assert r['action']=='VALTHERA_MATERIALS_V1'
        for key,value in p['materials'].items():wallet[actor,key]+=value
        gold[actor]+=p['gold']
    else:
        assert r['action']=='PARTY_HUNT_XP_V1' and p['recipient']==dict(id=actor,generation=1,level=1)
        assert p['xp']==8 and 'gold' not in p and 'materials' not in p
    receipts.append(dict(owner=actor,tx=r['tx_id'],payload=p,checksum=r['payload_hash']))
assert all(r['owner_uuid'] in owners[:2] and r['owner_generation_id']==1 for r in after['material_balances'])
assert {(r['owner_uuid'],r['material_id']):r['quantity'] for r in after['material_balances']}==wallet
for i,owner in enumerate(owners):
    a,=[v for v in before['players'] if v['uuid']==owner]
    b,=[v for v in after['players'] if v['uuid']==owner]
    a['gold']+=gold[owner]
    a['xp']+=xp[owner]
    a['updated_at']=b['updated_at']
    assert a==b
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[311,1826]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1826
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
runs=[]
for mode,name in [("false","paper.log"),("true","restart.log")]:
    p=play/name
    logs.append(p)
    text=p.read_text(encoding="utf8")
    assert 'joined the game' not in text
    assert 'Paper 1.21.4-232' in text and 'java.sql.SQLException:' not in text
    assert all('Failed to request yggdrasil public key' in l for l in text.splitlines() if 'ERROR]:' in l)
    assert "All dimensions are saved" in text and "contest-failed" not in text
    assert text.count(f'contest-verified warm={mode}')==1 and 'contest-failed' not in text
    deaths=re.findall(r'contest-death ([0-9a-f-]+) (\d+) (\d+) (\d+)',text)
    if mode=='false':
        assert [d[0] for d in deaths]==[f[0] for f in facts] and len(set(d[1] for d in deaths))==1
        assert all(d[2:]==('0','0') for d in deaths)
    else:assert not deaths
    hits=re.findall(r'contest-result ([0-9a-f-]+) ([0-9a-f-]+) (true|false) (true|false)',text)
    assert [h[0] for h in hits]==[f[0] for f in facts]
    for enc,tx,left,right in hits:
        group=[r for r in receipts if r['payload']['kill']['encounter']==enc]
        assert len(group)==3 and sum(r['payload']['xp'] for r in group)==25
        owner=group[0]['payload']['kill']['owner']
        assert all(r['payload']['kill']==group[0]['payload']['kill'] for r in group)
        if mode=='false':
            assert left!=right
            assert {r['owner'] for r in group}=={owner,owners[2],owners[3 if left=='true' else 4]}
        else:assert left==right=='false'
        assert all((r['tx'] if r['owner']==owner else r['payload']['source'])==tx for r in group)
    runs.append([s for s in text.splitlines() if "contest-" in s or "ERROR]:" in s or "Missing data pack" in s])

assert (server/'owners.txt').read_bytes()==(seed.parent/'owners.txt').read_bytes()
assert len(suites)==242 and len(before)==16
files=[events,Path("tools/m4/audit_contest.py"),Path("tools/m4/run_surge.py"),server/'owners.txt',Path("review/m4/probe/ShareFixture.java"),jar,db,seed,*logs,server/"plugins/ContestProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/ContestProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),server/"paper-1.21.4.jar"]
if first.exists():files.append(first)
print(json.dumps(dict(scope="Paper real mob deaths via setHealth, actual death windows and concurrent settlement requests with synthetic sources and rosters. No real party, admission, combat or client input.",inputs=len(inputs),
    focused=311,regression=1826,suites=len(suites),tables_checked=len(before),receipts=receipts,first_snapshot=first.exists(),runs=runs,
    hashes={str(p.as_posix()):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
