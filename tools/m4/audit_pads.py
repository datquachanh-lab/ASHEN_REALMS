"""Read-only verification of the two isolated gate observations."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_transit")
play=base/"pads"
server=play/"server"
seed=base.parent/"m4_scroll/gate-input/fixture.db"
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
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/PadsProbe.java'),play/'server/plugins/PadsProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[473,1800]):
    text=file.read_text(errors='replace')
    assert 'BUILD SUCCESS' in text and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in text
logs=[]

for name,warm in [('paper.log','false'),('restart.log','true')]:
    p=play/name
    files.append(p)
    text=p.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1
    assert text.count('pads-verified routes=16 columns=153 negative=459 restored=459 allowed=7 denied=28 warm='+warm)==1
    assert 'pads-failed' not in text and 'java.sql.SQLException:' not in text
    logs.extend(line for line in text.splitlines() if 'pads-' in line or 'ERROR]:' in line)
from portal_check import audit
original=json.loads(Path('review/m4/transit-sites.json').read_text())
current=audit(server.resolve(strict=True),7,True)
assert len(current)==len(original)==25
checked=0
for a,b in zip(original,current):
    for k in ('uid','world','feet','site'):assert a[k]==b[k]
    if a['status']=='UNKNOWN':
        assert a['site']=='world_eternal_nexus' and b['status']=='FIX'
    else:
        assert a==b,(a,b)
        checked+=1
assert checked==24
print(json.dumps(dict(scope='Temporary pads and pass checks independently. No Player teleport, movement or client.',
        focused=473,regression=1800,suites=len(reports),tables={k:len(v) for k,v in before.items()},lines=logs,
        sitesCompared=checked,flatChunkCompleted=current[-3],
        hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
