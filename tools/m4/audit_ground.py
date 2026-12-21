"""Read-only verification of the party XP field boundaries on all seven V4 floors."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_party_ground")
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
assert sum(len(r.findall('testcase')) for r in reports)==1826
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/GroundProbe.java'),play/'server/plugins/GroundProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[311,1826]):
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
assert sum(len(r.findall('testcase')) for r in focused)==311
assert all(not r.findall('.//'+k) for r in focused for k in ('failure','error','skipped'))
files.extend([base/'package.log',server/'paper-1.21.4.jar',Path('tools/m4/run_surge.py'),
              Path('src/main/java/com/ashenrealms/rpg/gui/GuardianRoad.java'),Path('review/m4/arena-roads.json')])
assert 'Tests are skipped' in (base/'package.log').read_text() and 'BUILD SUCCESS' in (base/'package.log').read_text()
for p in (base/'regression-xml').glob('TEST-*.xml'):
    assert p.read_bytes()==(base/'target/surefire-reports'/p.name).read_bytes()
with zipfile.ZipFile(jar) as z:
    for file in (base/'target/classes').rglob('*.class'):
        assert file.read_bytes()==z.read(file.relative_to(base/'target/classes').as_posix())
assert len(reports)==242

files.extend([Path('src/main/java/com/ashenrealms/rpg/world/valthera/HuntShare.java'),
              Path('src/test/java/com/ashenrealms/rpg/world/valthera/HuntShareGroundTest.java'),
              Path('tools/m4/audit_ground.py')])
assert len(list((base/'regression-xml').glob('TEST-*.xml')))==242
for group in [focused,reports]:
    assert sum(len(r.findall('testcase')) for r in group if r.get('name','').endswith('.HuntShareGroundTest'))==3
expected={(str(f),k+str(i+1)) for f in range(1,8) for k,n in [('F',6),('B',4)] for i in range(n)}
runs=[]
import math
for name,active in [('paper.log','false'),('restart.log','true')]:
    path=play/name
    files.append(path)
    log=path.read_text(encoding='utf8',errors='replace')
    assert log.count('All dimensions are saved')==1 and log.count('Verified tower models: 161')==1
    assert log.count('ground-verified active='+active)==1 and 'ground-failed' not in log
    assert 'java.sql.SQLException:' not in log and 'joined the game' not in log and 'Paper 1.21.4-232' in log
    cases=[line.split('ground-case ')[1].split() for line in log.splitlines() if 'ground-case ' in line]
    assert len(cases)==70 and {tuple(row[:2]) for row in cases}==expected
    for f,site,x,z,u,v in cases:
        assert 0<math.hypot(float(x)-float(u),float(z)-float(v))<.01
    if runs:assert cases==runs[0]['cases']
    errors=[line for line in log.splitlines() if 'ERROR]:' in line]
    assert all('Failed to request yggdrasil public key' in line for line in errors)
    runs.append(dict(log=name,active=active=='true',cases=cases,errors=errors))
print(json.dumps(dict(scope='Paper location predicate only, no player, XP settlement or live party.',
    columns=['floor','fieldOrBoss','insideX','insideZ','outsideX','outsideZ'],
    focused=311,regression=1826,suites=len(reports),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
