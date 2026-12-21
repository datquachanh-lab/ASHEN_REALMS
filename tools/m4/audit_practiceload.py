"""Read-only verification of the two stopped practiceload sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_practiceload")
import sys
outer=sys.argv[2:]==['--outer']
assert outer or not sys.argv[2:]
label='practicecold' if outer else 'practiceload'
x,z=(205,71) if outer else (45,52)
play=base/(label if outer else 'play')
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
first=play/'after-first.db'
assert snapshot(db)==before==snapshot(first)
import zipfile,sys
assert len(sys.argv)==2+int(outer) and hashlib.sha256(jar.read_bytes()).hexdigest()==sys.argv[1].lower()
with zipfile.ZipFile(jar) as archive:
    for f in (base/'target/classes').rglob('*.class'):
        assert f.read_bytes()==archive.read(f.relative_to(base/'target/classes').as_posix())
focused=[ET.parse(p).getroot() for p in (base/'focused-xml').glob('TEST-*.xml')]
assert sum(len(s.findall('testcase')) for s in focused)==224
assert not any(s.findall('.//'+t) for s in focused for t in ('failure','error','skipped'))
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[224,1867]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1867
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
assert len(suites)==251
for report in [focused,suites]:
    assert {c.get('name') for s in report for c in s.findall('testcase')} >= {
        'commandAndArchWaitForChunkOnce','leavingDuringLoadAndLateCompletionCannotStealAnotherTicket','practiceCannotConsumeOtherFloorOrUnapprovedQuery','precisePracticeDestinationAndNegativeChunk'}
files=[jar,db,seed,first,*logs,server/f"plugins/{label.capitalize()}Probe.jar",server/"plugins/AshenRPG/config.yml",
       Path(f"review/m4/probe/{label.capitalize()}Probe.java"),Path("review/m4/probe/BossHealthProbe.java"),Path(__file__).relative_to(Path.cwd())]
assert {p.name:p.read_bytes() for p in xml}=={p.name:p.read_bytes() for p in (base/'regression-xml').glob('TEST-*.xml')}
files.extend([server/'owners.txt',Path('tools/m4/run_surge.py')])
assert len(set((server/'owners.txt').read_text().splitlines()))==7
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count(label+'-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and label+'-failed' not in text
    [cold,ms]=re.search(label+'-verified warm='+warm+r' unloaded=(true|false) ms=(\d+)',text).groups()
    assert int(ms)<5000 and text.count(label+'-finished')==1
    assert text.count('schema v4')>=1
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert all('Failed to request yggdrasil public key' in l for l in text.splitlines() if 'ERROR]:' in l)

    runs.append(dict(log=log,unloaded=cold=='true',ms=int(ms),errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
from portal_check import read_chunk,block
terrain=Path.cwd()/server/'floor_01_valthera'
sections=read_chunk(terrain,x>>4,z>>4)
assert [block(sections,x,h,z) for h in [65,66,67]]==['minecraft:grass_block','minecraft:air','minecraft:air']
files.extend([server/'plugins/AshenRPG/combat.yml',server/'floor_01_valthera/region/r.0.0.mca'])
assert all(r['unloaded']==outer for r in runs)
assert f'x: {x}.5, y: 66, z: {z}.5' in (server/'plugins/AshenRPG/combat.yml').read_text()
print(json.dumps(dict(feet=[x,66,z],scope='Paper practice chunk load and marker checks, synthetic admission token. No player, training, authorization or teleport.',

    focused=224,regression=1867,suites=len(suites),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
