"""Read-only verification of the natural game-time mini boss expiry."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_arena_final")
play=base/"expiry"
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
assert sum(len(r.findall('testcase')) for r in reports)==1821
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/ExpiryProbe.java'),play/'server/plugins/ExpiryProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[5,1821]):
    text=file.read_text(errors='replace')
    assert 'BUILD SUCCESS' in text and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in text
import zipfile
manifest=Path('src/main/resources/config/mob_models.sha256')
files.extend([manifest,server/'motion.txt',Path('tools/m4/motion_assets.py'),Path('tools/m4/model_ownership.py')])
with zipfile.ZipFile(jar) as z:
    assert z.read('config/mob_models.sha256')==manifest.read_bytes()
files.extend([Path('src/main/java/com/ashenrealms/rpg/listeners/PaperValthera.java'),
              Path('src/test/java/com/ashenrealms/rpg/gui/HuntDirectoryQuestTest.java'),
              Path('src/main/resources/config/terrain_v4.json')])
for name in ('gui/HuntDirectory','listeners/PaperSkills','world/valthera/ValtheraLairs'):
    files.append(Path('src/main/java/com/ashenrealms/rpg/'+name+'.java'))
for p in files:
    if p.parts[0]=='src':assert p.read_bytes()==(base/p).read_bytes()
asset=Path('src/main/resources/config/farm_roads_v4.json')
roads=json.loads(Path('review/m4/arena-roads.json').read_bytes())
plans=json.loads(asset.read_bytes())
assert len(plans)==len(roads)==7
files.extend([asset,Path('review/m4/arena-roads.json'),Path('src/main/java/com/ashenrealms/rpg/gui/FarmRoad.java'),
              Path('src/test/java/com/ashenrealms/rpg/gui/HuntDirectoryArenaTrailTest.java'),
              Path('src/main/java/com/ashenrealms/rpg/gui/HuntDirectory.java'),
              Path('src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java')])
with zipfile.ZipFile(jar) as z:assert z.read('config/farm_roads_v4.json')==asset.read_bytes()
assert plans==[r['roads'][:-7]+r['roads'][-6:] for r in roads]
import sys
assert len(sys.argv)==2 and hashlib.sha256(jar.read_bytes()).hexdigest()==sys.argv[1].lower()
branches=Path('src/main/resources/config/arena_roads_v4.json')
files.append(branches)
with zipfile.ZipFile(jar) as z:assert z.read('config/arena_roads_v4.json')==branches.read_bytes()
assert json.loads(branches.read_bytes())==[dict(floor=r['floor'],**link) for r in roads for link in r['links']]
focused=[ET.parse(p).getroot() for p in (base/'focused-xml').glob('TEST-*.xml')]
assert len(focused)==5 and sum(len(r.findall('testcase')) for r in focused)==5
assert all(not r.findall('.//'+k) for r in focused for k in ('failure','error','skipped'))
files.extend([base/'package.log',server/'paper-1.21.4.jar',Path('tools/m4/run_surge.py'),
              Path('src/main/java/com/ashenrealms/rpg/gui/GuardianRoad.java'),Path('review/m4/arena-roads.json')])
assert 'Tests are skipped' in (base/'package.log').read_text() and 'BUILD SUCCESS' in (base/'package.log').read_text()
for p in (base/'regression-xml').glob('TEST-*.xml'):
    assert p.read_bytes()==(base/'target/surefire-reports'/p.name).read_bytes()
with zipfile.ZipFile(jar) as z:
    for file in (base/'target/classes').rglob('*.class'):
        assert file.read_bytes()==z.read(file.relative_to(base/'target/classes').as_posix())
assert len(reports)==240
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('expiry-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'expiry-failed' not in text
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    starts=re.findall(r'expiry-start (\w+) (\d+) (\d+) (null|[0-9a-f-]{36})',text)
    edges=re.findall(r'expiry-edge (\w+) (\d+) (\d+) (null|[0-9a-f-]{36})',text)
    mobs=[site['id'] for r in roads for site in r['links']]
    assert len(starts)==28 and {x[0] for x in starts}==set(mobs)
    report={mob:dict(start=int(now),remaining=int(t),uuid=None if uid=='null' else uid) for mob,now,t,uid in starts}
    if warm=='false':
        assert len(edges)==70
        unique=set()
        for index,mob in enumerate(mobs):
            entry=report[mob]
            assert entry['remaining']==0 and entry['uuid'] and entry['uuid'] not in unique
            unique.add(entry['uuid'])
            points=[(int(elapsed),int(t),uid) for m,elapsed,t,uid in edges if m==mob]
            assert points[0]==(11999,1,'null')
            if index%2==1:assert points[1]==(12000,0,'null')
            assert len(points)==2+index%2 and points[-1][:2]==(12000+index%2,0)
            assert points[-1][2]!='null' and points[-1][2] not in unique
            unique.add(points[-1][2])
            entry['samples']=points
        assert len(unique)==56
        assert list(map(int,re.findall(r'expiry-progress (\d+)',text)))==list(range(0,12001,1200))
    else:
        assert not edges
        for mob,entry in report.items():
            prior=runs[0]['sites'][mob]
            elapsed=entry['start']-prior['start']-prior['samples'][-1][0]
            assert entry['uuid']==None and 0<elapsed<12000
            assert entry['remaining']==12000-elapsed
    runs.append(dict(log=log,sites=report,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Paper real game time, temporary flat pads, synthetic viewers, explicit spawnLairs and retire, no kills or clients',
    columns=['elapsedGameTicks','ticksBeforeAttempt','newHostUUID'],
    tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
