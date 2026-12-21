"""Read-only verification of the two stopped guild sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_boundary")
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
assert before==interim==after
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[341,1772]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1772
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
runs=[]
worlds=['floor_01_valthera','floor_02_sylvaris','floor_03_khaz_drumm','floor_04_drakgor','floor_05_noctharis','floor_06_draconis','floor_07_aetherion']
native={(worlds[int(n)-1],mob) for n,mob,_ in (row.split() for row in Path("src/main/resources/config/mob_models.sha256").read_text().splitlines())}
seen=set()
for mode,name in [("false","paper.log"),("true","restart.log")]:
    p=play/name
    logs.append(p)
    text=p.read_text(encoding="utf8")
    assert "All dimensions are saved" in text and "boundary-failed" not in text
    assert text.count(f"boundary-verified warm={mode} models=161 early=966 teleport=966 foreign=966 vanilla=42")==1
    rows=re.findall(r"boundary-host (\w+) (\w+) ([0-9a-f-]{36})",text)
    assert len(rows)==len(native)==161 and {(w,m) for w,m,_ in rows}==native
    ids={uid for _,_,uid in rows}
    assert len(ids)==161 and not seen.intersection(ids)
    seen.update(ids)
    assert "Could not pass event" not in text and "Cannot display" not in text
    runs.append([s for s in text.splitlines() if "boundary-" in s or "ERROR]:" in s or "Missing data pack" in s])
files=[Path("review/m4/probe/GuildFixture.java"),jar,db,seed,*logs,server/"plugins/BoundaryProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/BoundaryProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),server/"paper-1.21.4.jar"]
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
files.extend([manifest,server/'plugins/ValtheraVisuals.jar',server/'plugins/BetterModel-2.2.0-paper.jar'])
if first.exists():files.append(first)
print(json.dumps(dict(scope="Live Paper Husk hosts with BetterModel trackers. Explicit portal events at spawn and real Bukkit teleports before encounter registration. No client, natural portal travel or combat.",inputs=len(inputs),
    focused=341,regression=1772,suites=len(suites),tables_checked=len(before),first_snapshot=first.exists(),runs=runs,
    hashes={str(p.as_posix()):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},geometry=models),indent=2))
