"""Offline comparison of all fixture rows and the ordered votes after Paper shutdown."""
import hashlib,json,re,sqlite3,uuid
from pathlib import Path
from contextlib import closing

base=Path(".runtime_sandbox/m4_council")
server=base/"play/server"
seed=base/"gate-input/fixture.db"
saved=server/"plugins/AshenRPG/ashen_realms.db"
owners=(server/"owners.txt").read_text().splitlines()
assert len(owners)==len(set(owners))==4
log=(base/"play/paper.log").read_text(errors="replace").splitlines()
assert any("All dimensions are saved" in line for line in log)
assert any("council-verified" in line for line in log)
assert not any("council-failed" in line or "Tower map loading stopped" in line for line in log)
assert sum("council-result=" in line for line in log)==16
def read(p):
    assert not list(p.parent.glob(p.name+"-*"))
    with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as c:
        assert c.execute("pragma integrity_check").fetchone()==("ok",)
        for owner in owners:
            floors,seals=c.execute("select unlocked_floors,obtained_seals from player_floors where uuid=?",(owner,)).fetchone()
            assert json.loads(floors)==list(range(1,8)) and sorted(json.loads(seals))==[f"floor_0{i}_seal" for i in range(1,8)]
        return {k:sorted(c.execute("select * from "+k),key=str) for k, in c.execute("select name from sqlite_master where type='table'")}
a,b=read(seed),read(saved)
assert a.keys()==b.keys() and all(a[k]==b[k] for k in a if k!="item_tx_ledger")
old=set(a["item_tx_ledger"])
new=set(b["item_tx_ledger"])
assert old<new and len(new-old)==16
with closing(sqlite3.connect(saved.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as c:
    c.row_factory=sqlite3.Row
    rows=c.execute("select * from item_tx_ledger where action like 'ETERNAL_%'").fetchall()
assert len(rows)==16
endings=["ETERNAL_SEAL","SHATTERED_REBIRTH","DIVINE_ASCENSION","MORTAL_FREEDOM"]
factions=["DAWN_COVENANT","VERDANT_CIRCLE","ASHEN_CHOIR","ARCANE_CONCLAVE"]
seasons=["sandbox-council","sandbox-1","sandbox-2","sandbox-3"]
records={}
for row in rows:
    i=owners.index(row["owner_uuid"])
    assert row["owner_generation_id"]==1 and row["state"]=="DELIVERED" and row["delivery_attempt"] is None
    key=row["request_key"]
    assert row["tx_id"]==str(uuid.UUID(bytes=hashlib.md5(key.encode()).digest(),version=3))
    assert hashlib.sha256(row["payload_json"].encode()).hexdigest()==row["payload_hash"]
    payload=json.loads(row["payload_json"])
    assert key not in records
    records[key]=payload
    if row["action"]=="ETERNAL_FACTION_V1":
        assert key=="ETERNAL_FACTION_V1/"+owners[i]+"/1" and payload==factions[i]
    else:
        cycle=payload["cycle"]["id"]
        j=seasons.index(cycle)
        assert i<3 and payload["cycle"]["quorum"]==2 and payload["position"]==i+1
        assert payload["owner"]==owners[i] and payload["generation"]==1 and payload["choice"]==endings[(j+i%2)%4]
        assert row["action"]=="ETERNAL_VOTE_V1/"+cycle and key==row["action"]+"/"+owners[i]
for j,cycle in enumerate(seasons):
    for i in range(4):
        suffix="added="+str(i<3).lower()+" winner="+("null" if i<2 else endings[j])
        assert sum(f"council-result={cycle} player={i} {suffix} " in line for line in log)==1
for tag,n in (("focused",265),("regression",1693)):
    raw=(base/(tag+".log")).read_text(errors="replace")
    assert "BUILD SUCCESS" in raw and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in raw
jar=base/"target/AshenRPG.jar"
assert jar.read_bytes()==(server/"plugins/AshenRPG.jar").read_bytes()
print(json.dumps(dict(scope="Synthetic profiles on Paper. Journal calls, no client input or live seasonal buffs.",
    results=[s for s in log if "council-result=" in s or "Missing data pack" in s or "ERROR]:" in s],
    old_receipts=len(old),added=records,focused=265,regression=1693,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (seed,saved,jar,base/"play/paper.log",
        server/"plugins/AshenRPG/config.yml",server/"plugins/CouncilProbe.jar",Path("review/m4/probe/CouncilProbe.java"),
        Path("review/m4/probe/CouncilFixture.java"),base/"focused.log",base/"regression.log")}),indent=2))
