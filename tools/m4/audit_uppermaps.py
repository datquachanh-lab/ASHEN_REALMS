"""Read-only verification of the two stopped uppermaps directory sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_upper_maps")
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
for p,n in zip(logs,[423,1780]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1780
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
runs=[]
for mode,name in [("false","paper.log"),("true","restart.log")]:
    p=play/name
    logs.append(p)
    text=p.read_text(encoding="utf8")
    assert "All dimensions are saved" in text and "uppermaps-failed" not in text
    assert text.count(f"uppermaps-verified warm={mode} menus=77")==1
    assert text.count("uppermaps-floor ")==7
    assert text.count("uppermaps-match ")==6
    runs.append([s for s in text.splitlines() if "uppermaps-" in s or "ERROR]:" in s or "Missing data pack" in s])
files=[Path("review/m4/probe/GuildFixture.java"),jar,db,seed,*logs,server/"plugins/UppermapsProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/UppermapsProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),server/"paper-1.21.4.jar"]
files.extend([first,Path("tools/m4/check_upper_maps.cjs"),Path("review/m4/MAP_BUILDER.html")])
import subprocess
maps=json.loads(subprocess.check_output(['node','tools/m4/check_upper_maps.cjs']))
assert len({m["world"] for m in maps})==6
for m in maps:
    f=server/'plugins/AshenRPG'/m["file"]
    assert f.read_text(encoding="utf8")==m["layout"]
    points=[str(x)+','+str(z) for x,z in m["points"]]
    assert len(points)==6
    match='uppermaps-match '+m['world']+' ['+', '.join(points)+']'
    for run in runs:assert sum(match in row for row in run)==1
    files.append(f)
print(json.dumps(dict(scope="Six map exports, 36 runtime region lookups and 77 Paper menus per boot. No players, commands, particle rendering or map terrain tested.",
    inputs=len(inputs),focused=423,regression=1780,suites=len(suites),tables_checked=len(before),runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
