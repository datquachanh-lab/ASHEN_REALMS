"""Reconcile the isolated Eternal Nexus probe after a clean server stop."""
import json, sqlite3, uuid, hashlib
from pathlib import Path
from map_pins import inspect, FLOORS

base = Path(".runtime_sandbox/m4_eternal")
run = base/"play"
server = run/"server"
seed = base.parent/"m4_summit2/gate-input/fixture.db"
saved = server/"plugins/AshenRPG/ashen_realms.db"
actor = (server/"owner.txt").read_text().strip()
lines = (run/"paper.log").read_text(errors="replace").splitlines()
assert any("All dimensions are saved" in s for s in lines)
assert not any("eternal-failed" in s or "Tower map loading stopped" in s for s in lines)
assert any(f"eternal-verified owner={actor} gen=1 level=50 staleEpoch=false staleGen=false reads=2 forbiddenModels=161" in s for s in lines)
inspect(server.resolve(),7,True)
for name in [*FLOORS,"world_eternal_nexus","world_nexus"]:
    uid = uuid.UUID(bytes=(server/name/"uid.dat").read_bytes())
    if name!="world_nexus":
        assert sum(f"Tower map ready {name} {uid}" in s for s in lines)==1
    if name not in FLOORS:
        assert any(f"eternal-landing={name} uuid={uid} void=false gold=true obstructed=false" in s for s in lines)
def snapshot(p):
    assert not list(p.parent.glob(p.name+"-*"))
    with sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True) as c:
        assert c.execute("pragma integrity_check").fetchone()==("ok",)
        assert c.execute("select level,xp from players where uuid=?",(actor,)).fetchone()==(50,0)
        floors,seals=c.execute("select unlocked_floors,obtained_seals from player_floors where uuid=?",(actor,)).fetchone()
        assert json.loads(floors)==list(range(1,8)) and sorted(json.loads(seals))==[f"floor_0{i}_seal" for i in range(1,8)]
        columns=[row[1] for row in c.execute("pragma table_info(players)") if row[1]!="updated_at"]
        return {k:sorted(c.execute("select "+(",".join(columns) if k=="players" else "*")+" from "+k),key=str) for k, in c.execute("select name from sqlite_master where type='table'")}
a,b=snapshot(seed),snapshot(saved)
assert a.keys()==b.keys()
changed=[k for k in a if a[k]!=b[k]]
assert not changed,changed
jar=base/"target/AshenRPG.jar"
assert jar.read_bytes()==(server/"plugins/AshenRPG.jar").read_bytes()
for tag,n in (("focused",262),("regression",1690)):
    raw=(base/(tag+".log")).read_text(errors="replace")
    assert "BUILD SUCCESS" in raw and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in raw
print(json.dumps(dict(scope="No clients. Paper map load, safeLanding, gate settings, model policy and synthetic profile admission only.",
    results=[s for s in lines if "eternal-" in s or "Tower map ready" in s or "Missing data pack" in s or "ERROR]:" in s],
    excluded=["players.updated_at"],changed_tables=changed,unchanged={k:len(a[k]) for k in a if k not in changed},focused=262,regression=1690,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (seed,saved,jar,run/"paper.log",
        server/"plugins/AshenRPG/config.yml",server/"plugins/EternalProbe.jar",Path("review/m4/probe/EternalProbe.java"),
        base/"focused.log",base/"regression.log")}),indent=2))
