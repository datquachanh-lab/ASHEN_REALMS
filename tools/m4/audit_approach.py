"""Read-only verification of the V4 arena approaches."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_arena_final")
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
assert sum(len(r.findall('testcase')) for r in reports)==1821
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/ApproachProbe.java'),play/'server/plugins/ApproachProbe.jar',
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
    assert text.count('approach-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'approach-failed' not in text
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    summary=[list(map(int,r)) for r in re.findall(r'approach-route (\d+) (\d+) (\d+) (\d+) (-?\d+) (-?\d+) (-?\d+) (\d+)',text)]
    assert len(summary)==196
    assert {tuple(row[:3]) for row in summary}=={(f,s,t) for f in range(1,8) for s in range(7) for t in range(1,5)}
    for f,s,t,count,x,y,z,n in summary:
        assert [x,y,z]==roads[f-1]['links'][t-1]['stand']
        assert 1<count<2000 and count-1<=n<=8*(count-1)
    sightings=re.findall(r'approach-host (\w+) ticks=(\d+) warm=(true|false)',text)
    mobs={link['id'] for r in roads for link in r['links']}
    assert len(sightings)==28 and {m for m,t,w in sightings}==mobs
    assert all(w==warm and 0<int(t)<=12000 for m,t,w in sightings)
    remaining={m:int(t) for m,t,w in sightings}
    if runs:
        assert runs[0]['summary']==summary
        assert all(remaining[m]<=runs[0]['cooldown'][m] for m in mobs)
    runs.append(dict(log=log,summary=summary,cooldown=remaining,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Paper directory menu and Trail.advance with proxy locations, synthetic ticks, real mini bosses in flat worlds with simulated viewers, no player session or terrain traversal',
    columns=['floor','origin_0_city','arena','samples','x','y','z','particles'],
    focused=5,regression=1821,suites=len(reports),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
