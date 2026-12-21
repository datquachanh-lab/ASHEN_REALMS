"""Read-only verification of the two stopped Nexus NPC sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_nexus_desk")
play=base/"play"
server=play/"server"
seed=base.parent/"m4_heritage/gate-input/fixture.db"
db=server/"plugins/AshenRPG/ashen_realms.db"
jar=base/"target/AshenRPG.jar"
assert jar.read_bytes()==(server/"plugins/AshenRPG.jar").read_bytes()
inputs=[p for p in Path("src").rglob("*") if p.is_file()]+[Path("pom.xml")]
assert all(p.read_bytes()==(base/p).read_bytes() for p in inputs)
def snapshot(p):
    assert not list(p.parent.glob(p.name+"-*"))
    with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as c:
        assert c.execute("pragma integrity_check").fetchone()==("ok",)
        return {k:sorted(c.execute('select * from "' + k.replace('"','""') + '"'),key=repr)
                for k, in c.execute("select name from sqlite_master where type='table'")}
before=snapshot(seed)
assert snapshot(db)==before
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[636,1735]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1735
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
expected={"guide":(0,-10),"blacksmith":(22,-8),"faction_envoy":(0,24),"relic_keeper":(0,-30),"portal_master":(0,38)}
entities=set()
runs=[]
for mode,name in [("false","paper.log"),("true","restart.log")]:
    p=play/name
    logs.append(p)
    text=p.read_text(errors="replace")
    assert "All dimensions are saved" in text and "desk-failed" not in text
    assert text.count("desk-verified warm="+mode+" npcs=5 removed=5")==1
    matches=re.findall(r"desk-id=npc_nexus_(\w+) entity=([0-9a-f-]{36}) x=(-?\d+) z=(-?\d+)",text)
    assert len(matches)==5 and {k:(int(x),int(z)) for k,_,x,z in matches}==expected
    entities.update(e for _,e,_,_ in matches)
    runs.append([s for s in text.splitlines() if "desk-" in s or "ERROR]:" in s or "Missing data pack" in s])
assert len(entities)==10
files=[jar,db,seed,*logs,server/"plugins/DeskProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/DeskProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),server/"paper-1.21.4.jar"]
print(json.dumps(dict(scope="Paper NPC creation and removal with synthetic viewer locations. No client clicks.",inputs=len(inputs),
    focused=636,regression=1735,suites=len(suites),tables_preserved=len(before),runs=runs,
    hashes={str(p.as_posix()):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
