"""Read-only verification of the V4 Guardian routes."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_guardian_road")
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
assert sum(len(r.findall('testcase')) for r in reports)==1819
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/BeaconProbe.java'),play/'server/plugins/BeaconProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[502,1819]):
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
asset=Path('src/main/resources/config/guardian_roads_v4.json')
roads=json.loads(Path('review/m4/arena-roads.json').read_bytes())
plans=json.loads(asset.read_bytes())
assert len(plans)==len(roads)==7
files.extend([asset,Path('review/m4/arena-roads.json'),Path('src/main/java/com/ashenrealms/rpg/gui/GuardianRoad.java'),
              Path('src/test/java/com/ashenrealms/rpg/gui/HuntDirectoryGuardianTest.java'),
              Path('src/main/java/com/ashenrealms/rpg/gui/HuntDirectory.java'),
              Path('src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java')])
with zipfile.ZipFile(jar) as z:assert z.read('config/guardian_roads_v4.json')==asset.read_bytes()
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('beacon-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'beacon-failed' not in text
    summary=[list(map(int,r)) for r in re.findall(r'beacon-route (\d+) (\d+) (-?\d+) (\d+) (-?\d+)',text)]
    hops=[list(map(int,r)) for r in re.findall(r'beacon-hop (\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+)',text)]
    assert len(summary)==7 and len(hops)==sum(s[1] for s in summary)
    for i,(s,p,r) in enumerate(zip(summary,plans,roads),1):
        assert s[0]==p['floor']==r['floor']==i
        assert p['path']==r['roads'][-7] and p['path'][0]==p['city'][::2]
        assert s[2::2]==p['path'][-1] and s[3]==p['arena'][1]
        pts=[h[1:] for h in hops if h[0]==i]
        assert len(pts)==s[1] and pts[0][:2]==p['path'][0] and pts[-1]==p['path'][-1]*2
        assert all(x[2:]==y[:2] for x,y in zip(pts,pts[1:]))
        assert len(set(tuple(x[:2]) for x in pts))==len(pts)
        assert all(x[:2] in p['path'] for x in pts)
    if runs:assert runs[0]['hops']==hops
    runs.append(dict(log=log,summary=summary,hops=hops,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Paper V4 nether star item and proxy Player, bearings only, no travel',
    focused=502,regression=1819,suites=len(reports),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
