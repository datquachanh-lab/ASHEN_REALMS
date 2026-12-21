"""Read-only verification of the two stopped party hunt sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_bossbook")
play=base/"dividend"
server=play/"server"
seed=base.parent/"m4_hunt_share/gate-input/fixture.db"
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
owners=(base.parent/'m4_hunt_share/gate-input/owners.txt').read_text().splitlines()
assert len(set(owners))==len(owners)==5
assert before.keys()==after.keys()
first=play/'after-first.db'
assert snapshot(first)==after
for k in before:
    if k not in ('players','material_balances','item_tx_ledger'):assert before[k]==after[k],k
assert not before['item_tx_ledger'] and not before['material_balances']
rows=after['item_tx_ledger']
assert len(rows)==14 and len(set(r['tx_id'] for r in rows))==14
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
    a['xp']+=[34,31,19,11,5][i]
    a['updated_at']=b['updated_at']
    assert a==b

from uuid import UUID
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(jar)=='7ce97eddc33e537ad09808e0e6405e16869b3beb7adc105684b4ca7834f7edb1'
assert digest(seed)=='0a39a0ba22583f4de1f7f9fa956dedaa0f445be88c3d4eb497bb1399d0d5e312'
results=[]
logs=[play/'paper.log',play/'restart.log']
for path in logs:
    s=path.read_text(errors='replace')
    assert 'All dimensions are saved' in s and s.count('dividend-verified')==1 and 'joined the game' not in s
    assert 'dividend-failed' not in s and 'has not responded' not in s
for n in range(2,6):
    key='qa/m4/dividend/'+str(n)
    encounter=str(UUID(bytes=hashlib.md5(key.encode()).digest(),version=3))
    awards=[v for v in receipts if v['payload']['kill']['encounter']==encounter]
    assert len(awards)==n and {v['owner'] for v in awards}==set(owners[:n])
    primary,=[v for v in awards if v['owner']==owners[0]]
    assert 10<=primary['payload']['gold']<=15
    for path,flag in zip(logs,['true','false']):
        assert path.read_text(errors='replace').count(f"dividend-size={n} encounter={encounter} tx={primary['tx']} granted={flag}")==1
    for v in awards:
        payload=v['payload']
        assert payload['kill']==dict(encounter=encounter,owner=owners[0],generation=1,mob='valthera_ashen_wolf',level=1,playerLevel=1)
        if v is primary:assert payload['xp']==25-(n-1)*(25//n)
        else:assert payload['xp']==25//n and payload['source']==primary['tx']
    assert sum(v['payload']['xp'] for v in awards)==25
    results.append(dict(size=n,encounter=encounter,awards=awards))
files=[seed,first,db,jar,server/'plugins/DividendProbe.jar',server/'owners.txt',server/'paper-1.21.4.jar',
       Path('review/m4/probe/DividendProbe.java'),Path('tools/m4/run_meadow.py'),Path('tools/m4/audit_dividend.py'),*logs]
out=dict(scope='Direct Paper service settlement on synthetic Valthera level 1 owners, no player sessions. Same encounter replayed as party and solo, then again after restart.',
         totalXP=100,receipts=len(receipts),gold=gold,wallet=wallet,results=results,sha256={p.as_posix():digest(p) for p in files})
print(len(receipts),gold,wallet)
(play/'audit.json').write_text(json.dumps(out,indent=2),encoding='utf8')
