"""Read-only verification of the two stopped guild sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_vault")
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
keys=[]
for state in [interim,after]:
    assert state.keys()==before.keys()
    for table in before:
        if table not in ("players","material_balances","item_tx_ledger"):assert before[table]==state[table],table
    assert len(state["players"])==len(before["players"])==5
    for i,id in enumerate(owners):
        a,=[v.copy() for v in before['players'] if v['uuid']==id]
        b,=[v.copy() for v in state['players'] if v['uuid']==id]
        assert a.pop('guild_id') is None
        key=b.pop('guild_id')
        if i<3:
            assert re.fullmatch('ar1:'+owners[0]+':1:[a-f0-9-]{36}:Dawn',key)
            keys.append(key)
        else:assert key is None
        assert a.pop('updated_at')<=b.pop('updated_at')
        assert a==b
assert len(set(keys))==1
def balances(state):
    rows=state["material_balances"]
    assert all(r["owner_generation_id"]==1 for r in rows)
    result={(r["owner_uuid"],r["material_id"]):r["quantity"] for r in rows}
    assert len(rows)==len(result)
    return result
assert balances(before)=={(owners[1],"stone_t3"):10}
assert not before["item_tx_ledger"]
assert interim["item_tx_ledger"]==after["item_tx_ledger"] and interim["material_balances"]==after["material_balances"]
reserve="guild/"+keys[0].split(":")[3]+"/stone_t3"
assert balances(after)=={(owners[1],"stone_t3"):1,(owners[2],"stone_t3"):7,(owners[0],reserve):2}
receipts={}
for r in after["item_tx_ledger"]:
    assert r["state"]=="DELIVERED" and r["action"]=="GUILD_RESERVE_V1" and r["delivery_attempt"] is None
    assert r["tx_id"]==r["request_key"] and r["owner_generation_id"]==1
    assert hashlib.sha256(r["payload_json"].encode()).hexdigest()==r["payload_hash"]
    i=owners.index(r["owner_uuid"])
    assert i in (1,2) and i not in receipts
    receipts[i]=r["tx_id"]
    assert json.loads(r["payload_json"])==dict(tx=r["tx_id"],guild=keys[0],founder=owners[0],founderGeneration=1,
        member=owners[i],memberGeneration=1,deposit=i==1,material="stone_t3",quantity=9 if i==1 else 7)
assert len(receipts)==2
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[698,1752]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1752
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
runs=[]
for mode,name in [("false","paper.log"),("true","restart.log")]:
    p=play/name
    logs.append(p)
    text=p.read_text(encoding="utf8")
    assert "All dimensions are saved" in text and "vault-failed" not in text
    assert text.count(f"vault-verified warm={mode} members=3 owners=5")==1
    assert text.count("vault-models allowed=161 denied=181286")==1
    expected="APPLIED" if mode=="false" else "REPLAY"
    assert text.count(f"vault-transfer {expected} pay={receipts[1]} take={receipts[2]} stock=2")==1
    runs.append([s for s in text.splitlines() if "vault-" in s or "ERROR]:" in s or "Missing data pack" in s])
files=[Path("review/m4/probe/VaultFixture.java"),jar,db,seed,*logs,server/"plugins/VaultProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/VaultProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),server/"paper-1.21.4.jar"]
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
print(json.dumps(dict(scope="Paper guild vault and mob ownership, five synthetic characters. No physical combat or client input.",inputs=len(inputs),
    focused=698,regression=1752,suites=len(suites),tables_checked=len(before),guild=keys[0],receipts=receipts,first_snapshot=first.exists(),runs=runs,
    hashes={str(p.as_posix()):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},geometry=models),indent=2))
