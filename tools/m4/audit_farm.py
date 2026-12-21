"""Read-only verification of the V4 farm routes."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_farm_walk")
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
assert sum(len(r.findall('testcase')) for r in reports)==1820
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused3.log',base/'regression.log',Path('review/m4/probe/FarmProbe.java'),play/'server/plugins/FarmProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[4,1820]):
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
              Path('src/test/java/com/ashenrealms/rpg/gui/HuntDirectoryFarmTest.java'),
              Path('src/main/java/com/ashenrealms/rpg/gui/HuntDirectory.java'),
              Path('src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java')])
with zipfile.ZipFile(jar) as z:assert z.read('config/farm_roads_v4.json')==asset.read_bytes()
assert plans==[r['roads'][:-7]+r['roads'][-6:] for r in roads]
assert hashlib.sha256(jar.read_bytes()).hexdigest()=='9607d03467038ba9f369703d1080195adc9eb90e8ef8efb4b436eb80c491d454'
files.extend([base/'package.log',server/'paper-1.21.4.jar',Path('tools/m4/run_surge.py'),
              Path('src/main/java/com/ashenrealms/rpg/gui/GuardianRoad.java'),Path('review/m4/farm-walk.tsv')])
assert 'Tests are skipped' in (base/'package.log').read_text() and 'BUILD SUCCESS' in (base/'package.log').read_text()
for p in (base/'regression-xml').glob('TEST-*.xml'):
    assert p.read_bytes()==(base/'target/surefire-reports'/p.name).read_bytes()
with zipfile.ZipFile(jar) as z:
    for file in (base/'target/classes').rglob('*.class'):
        assert file.read_bytes()==z.read(file.relative_to(base/'target/classes').as_posix())
assert len(reports)==239
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('farm-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'farm-failed' not in text
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    summary=[list(map(int,r)) for r in re.findall(r'farm-route (\d+) (\d+) (\d+) (\d+) (-?\d+) (-?\d+) (\d+)',text)]
    assert len(summary)==252
    assert {tuple(row[:3]) for row in summary}=={(f,s,t) for f in range(1,8) for s in range(7) for t in range(1,7) if s!=t}
    for f,s,t,count,x,z,n in summary:
        assert [x,z]==roads[f-1]['roads'][-7+t][0]
        assert 1<count<2000 and count-1<=n<=8*(count-1)
    if runs:assert runs[0]['summary']==summary
    runs.append(dict(log=log,summary=summary,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Paper directory menu and Trail.advance with proxy locations, synthetic ticks, no player session or terrain traversal',
    columns=['floor','origin_0_city','field','samples','x','z','particles'],
    focused=4,regression=1820,suites=len(reports),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
