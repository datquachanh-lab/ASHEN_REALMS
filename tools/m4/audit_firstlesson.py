"""Read-only verification of the two stopped firstlesson sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_firstlesson")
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
first=play/'after-first.db'
owner="67fee5e0-9ae3-3d5c-8cf7-c3b8d29afbe6"
after=snapshot(first)
restart=snapshot(db)
assert before.keys()==after.keys()==restart.keys()
with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as c:
    assert c.execute("pragma table_info(players)").fetchall()[11][1]=="updated_at"
[p1]=[r for r in after['players'] if r[0]==owner]
[p2]=[r for r in restart['players'] if r[0]==owner]
assert p2[:11]==p1[:11] and p2[12:]==p1[12:] and p2[11]>=p1[11]
restart['players'][restart['players'].index(p2)]=p1
assert restart==after
extra={}
for k,rows in after.items():
    new=[r for r in rows if r and r[0]==owner]
    assert [r for r in rows if r and r[0]!=owner]==before[k]
    if new:extra[k]=new
assert set(extra)=={'players','character_generations','player_floors'}
assert extra['character_generations']==[(owner,1)]
assert extra['player_floors']==[(owner,'[1]','[]','["floor_01_tutorial"]','{}')]
[p]=extra['players']
assert p[:10]==(owner,'QAFirstRoad','human','vanguard',1,0,1,0,None,1) and p[-1]=='MALE'
import zipfile,sys
assert len(sys.argv)==2 and hashlib.sha256(jar.read_bytes()).hexdigest()==sys.argv[1].lower()
with zipfile.ZipFile(jar) as z:
    for f in (base/'target/classes').rglob('*.class'):
        assert f.read_bytes()==z.read(f.relative_to(base/'target/classes').as_posix())
focused=[ET.parse(p).getroot() for p in (base/'focused-xml').glob('TEST-*.xml')]
assert sum(len(s.findall('testcase')) for s in focused)==241
assert not any(s.findall('.//'+t) for s in focused for t in ('failure','error','skipped'))
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[241,1869]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1869
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
assert len(suites)==251
for report in [focused,suites]:
    assert {c.get('name') for s in report for c in s.findall('testcase')} >= {
        'beginnerFollowsNorthExitAndFindsFirstHuntingZone','directionsRetireWithLifeWithoutAwardingAnObjective'}
files=[jar,db,seed,first,*logs,server/"plugins/FirstlessonProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/FirstlessonProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),Path(__file__).relative_to(Path.cwd())]
assert {p.name:p.read_bytes() for p in xml}=={p.name:p.read_bytes() for p in (base/'regression-xml').glob('TEST-*.xml')}
files.extend([server/'owners.txt',Path('tools/m4/run_surge.py')])
assert len(set((server/'owners.txt').read_text().splitlines()))==7
book=Path('review/m4/grade-book.json')
files.append(book)
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('firstlesson-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'firstlesson-failed' not in text
    assert text.count('firstlesson-verified warm='+warm+' owner='+owner+' generation=1 tutorial=true class=VANGUARD training=false dawnwatch=true')==1
    assert text.count('firstlesson-road early=denied life1=dodge retired=true life2=0/2,blade,dodge route=98/175,20/-50')==int(warm=='false')
    assert text.count('firstlesson-finished')==1
    assert text.count('schema v4')>=1
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert all('Failed to request yggdrasil public key' in l for l in text.splitlines() if 'ERROR]:' in l)
    runs.append(dict(log=log,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Paper CharacterManager and training transitions with synthetic Life keys. No Player, real hit, dodge, death, chat or teleport.',
    owner=owner,updatedAt=[p1[11],p2[11]],changedTables=sorted(extra),focused=241,regression=1869,suites=len(suites),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
