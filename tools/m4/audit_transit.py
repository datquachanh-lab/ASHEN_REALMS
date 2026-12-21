"""Read-only verification of the two isolated gate observations."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_transit")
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
        c.row_factory=sqlite3.Row
        return {k:sorted(map(dict,c.execute('select * from "' + k.replace('"','""') + '"')),key=repr)
                for k, in c.execute("select name from sqlite_master where type='table'")}
before=snapshot(seed)
after=snapshot(db)
first=play/'after-first.db'
assert before==after==snapshot(first)
reports=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
assert sum(len(r.findall('testcase')) for r in reports)==1800
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/TransitProbe.java'),play/'server/plugins/TransitProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[473,1800]):
    text=file.read_text(errors='replace')
    assert 'BUILD SUCCESS' in text and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in text
logs=[]
checks=[]
for name,warm in [('paper.log','false'),('restart.log','true')]:
    p=play/name
    files.append(p)
    text=p.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1
    matches=re.findall(r'transit-route=(\w+) from=(\w+) to=(\w+) origin=([\w,-]+) dest=([\w,-]+)',text)
    assert len(matches)==len(set(r[0] for r in matches))==len(set(r[3] for r in matches))==16
    assert len({r[4] for r in matches})==9 and not {r[3] for r in matches}&{r[4] for r in matches}
    ready=sum(a==b=="READY" for _,a,b,_,_ in matches)
    assert text.count(f'transit-verified routes=16 sites=25 ready={ready} warm='+warm)==1 and 'transit-failed' not in text
    assert 'java.sql.SQLException:' not in text
    checks.append(matches)
    logs.extend(line for line in text.splitlines() if 'transit-' in line or 'ERROR]:' in line or 'java.sql.SQLException:' in line)
assert checks[0]==checks[1]
print(json.dumps(dict(scope='Synthetic gate tickets, actual existing Paper chunks and center blocks. No player crossing or client.',
        focused=473,regression=1800,suites=len(reports),tables={k:len(v) for k,v in before.items()},lines=logs,
        hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
