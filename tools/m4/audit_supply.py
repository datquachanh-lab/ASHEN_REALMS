"""Read-only verification of the two stopped supply directory sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_supply")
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
for p,n in zip(logs,[409,1774]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1774
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
runs=[]
for mode,name in [("false","paper.log"),("true","restart.log")]:
    p=play/name
    logs.append(p)
    text=p.read_text(encoding="utf8")
    assert "All dimensions are saved" in text and "supply-failed" not in text
    assert text.count(f"supply-verified warm={mode} gates=14 fusion=12")==1
    assert text.count("supply-floor ")==7
    assert text.count("supply-fusion packed=")==2
    assert text.count("Nâng T6 → T7 cần 8 đá T6.")==2
    runs.append([s for s in text.splitlines() if "supply-" in s or "ERROR]:" in s or "Missing data pack" in s])
files=[Path("review/m4/probe/GuildFixture.java"),jar,db,seed,*logs,server/"plugins/SupplyProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/SupplyProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),server/"paper-1.21.4.jar"]
files.append(first)
import yaml
config=base/'src/main/resources/config'
for filename in ('items','recipes','enhancement'):
    files.append(config/(filename+'.yml'))
def read(name):return yaml.safe_load((config/(name+".yml")).read_text(encoding="utf8"))
mats={m['id']:m['floor'] for m in read("items")["materials"]}
assert len(mats)==14
recipes={}
for r in read("recipes")["recipes"]:
    a,b=[r[k]['id'] for k in ("material-a","material-b")]
    recipes[r["template-id"]]=max(mats[a],mats[b])
assert len(recipes)==18
for role in ("vanguard","arcanist","ranger","warden"):
    assert any(k.startswith("wpn_"+role+"_") and v==1 for k,v in recipes.items())
rules=read("enhancement")["tier-upgrades"]
assert [r["stone-tier"] for r in rules]==["T"+str(t) for t in range(1,7)]
print(json.dumps(dict(scope="Paper inventory item lore with and without foundry icons, synthetic progress. Offline kill rolls and earliest ingredient availability only. No clients, upgrades or purchase.",
    inputs=len(inputs),focused=409,regression=1774,suites=len(suites),tables_checked=len(before),runs=runs,first_floor=recipes,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
