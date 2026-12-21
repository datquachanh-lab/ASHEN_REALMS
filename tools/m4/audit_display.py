"""Read-only verification of the two stopped guild sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_display2")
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
interim=snapshot(first)
assert not before["auction_listings"] and not after["auction_listings"]
lot,=interim["auction_listings"]
assert lot["seller_uuid"]==owners[1] and lot["price"]==120 and lot["item_instance_id"]=="material/1/stone_t3/3"
assert lot["listing_id"].startswith("lot1/") and lot["created_at"]==123
lot_id=lot["listing_id"][5:]
def balances(state):
    rows=state["material_balances"]
    assert all(r["owner_generation_id"]==1 and r["material_id"]=="stone_t3" for r in rows)
    result={r["owner_uuid"]:r["quantity"] for r in rows}
    assert len(rows)==len(result)
    return result
assert balances(before)=={owners[1]:10}
assert balances(interim)=={owners[1]:7}
assert balances(after)=={owners[1]:7,owners[2]:3}
for state in (interim,after):
    assert state.keys()==before.keys()
    for table in before:
        if table not in ("material_balances","item_tx_ledger","players","auction_listings"):assert before[table]==state[table],table
    assert len(state['players'])==len(before['players'])==5
    for i,id in enumerate(owners):
        a,=[r.copy() for r in before['players'] if r['uuid']==id]
        b,=[r.copy() for r in state['players'] if r['uuid']==id]
        assert a.pop("gold")==[0,0,150,150,0][i]
        assert b.pop("gold")==([0,0,150,150,0] if state is interim else [0,120,30,150,0])[i]
        assert a.pop("updated_at")<=b.pop("updated_at") and a==b
assert not before['item_tx_ledger']
opening,=interim["item_tx_ledger"]
assert opening["action"]=="AH_OPEN_V1" and opening in after["item_tx_ledger"]
receipts={}
assert len(after["item_tx_ledger"])==3
payload=dict(id=lot_id,seller=owners[1],generation=1,asset="stone_t3",count=3,price=120,created=123)
for r in after["item_tx_ledger"]:
    action=r["action"]
    assert action in ("AH_OPEN_V1","AH_SELL_V1","AH_BUY_V1") and action not in receipts
    assert r["owner_uuid"]==owners[2 if action=="AH_BUY_V1" else 1]
    assert r["state"]=="DELIVERED" and r["delivery_attempt"] is None and r["owner_generation_id"]==1
    assert hashlib.sha256(r["payload_json"].encode()).hexdigest()==r["payload_hash"]
    receipts[action]=r["tx_id"]
    assert r["request_key"]==lot["listing_id"]
    assert json.loads(r["payload_json"])==(payload if action=="AH_OPEN_V1" else dict(lot=payload,buyer=owners[2],generation=1))
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[710,1764]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1764
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
runs=[]
for mode,name in [("false","paper.log"),("true","restart.log")]:
    p=play/name
    logs.append(p)
    text=p.read_text(encoding="utf8")
    assert "All dimensions are saved" in text and "display-failed" not in text
    assert text.count(f"display-verified warm={mode} owners=5 lot={lot_id}")==1
    assert text.count("display-models allowed=161 denied=181286")==1
    assert text.count("display-desk-id=")==7
    for name,x,z in [("auctioneer",-22,-8),("guild_registrar",-18,18)]:
        assert re.search(rf"display-desk-id=npc_nexus_{name} entity=[a-f0-9-]+ x={x} z={z}",text)
    assert text.count("display-snapshots floors=7 retired=7 synthetic=true")==1
    runs.append([s for s in text.splitlines() if "display-" in s or "ERROR]:" in s or "Missing data pack" in s])
files=[Path("review/m4/probe/DisplayFixture.java"),jar,db,seed,*logs,server/"plugins/DisplayProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/DisplayProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),server/"paper-1.21.4.jar"]
manifest=Path("src/main/resources/config/mob_models.sha256")
models={}
shapes=set()
for line in manifest.read_text().splitlines():
    floor,id,digest=line.split()
    data=(server/"plugins/BetterModel/models"/(id+".bbmodel")).read_bytes()
    assert hashlib.sha256(data).hexdigest()==digest
    cubes=json.loads(data)["elements"]
    assert cubes and all(c["type"]=="cube" for c in cubes)
    signature=sorted([[float(n) for key in ("from","to","origin","rotation")
                      for n in c.get(key,[0,0,0])] for c in cubes])
    shape=hashlib.sha256(json.dumps(signature,separators=(",",":")).encode()).hexdigest()
    assert shape not in shapes,id
    shapes.add(shape)
    models.setdefault(floor,{})[id]=shape
assert len(shapes)==161 and all(len(models[str(i)])==23 for i in range(1,8))
files.append(manifest)
if first.exists():files.append(first)
print(json.dumps(dict(scope="Paper display snapshots using synthetic handles, auction and mob ownership, five synthetic characters. No physical combat or client input.",inputs=len(inputs),
    focused=710,regression=1764,suites=len(suites),tables_checked=len(before),receipts=receipts,first_snapshot=first.exists(),runs=runs,
    hashes={str(p.as_posix()):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},geometry=models),indent=2))
