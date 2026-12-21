"""Read-only verification of the V4 journal routes."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_direction")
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
first=play/'after-first.db'
assert before==after==snapshot(first)
reports=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
assert sum(len(r.findall('testcase')) for r in reports)==1804
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/DirectionProbe.java'),play/'server/plugins/DirectionProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[477,1804]):
    text=file.read_text(errors='replace')
    assert 'BUILD SUCCESS' in text and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in text
import zipfile
manifest=Path('src/main/resources/config/mob_models.sha256')
files.extend([manifest,server/'motion.txt',Path('tools/m4/motion_assets.py'),Path('tools/m4/model_ownership.py')])
with zipfile.ZipFile(jar) as z:
    assert z.read('config/mob_models.sha256')==manifest.read_bytes()
import sys
sys.stdout.reconfigure(encoding='utf8')
files.extend([Path('review/m4/probe/ScrollFixture.java'),Path('src/main/java/com/ashenrealms/rpg/gui/HuntDirectory.java'),
              Path('src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java'),
              Path('src/test/java/com/ashenrealms/rpg/gui/HuntDirectoryQuestTest.java')])
runs=[]
for name,warm in [('paper.log','false'),('restart.log','true')]:
    log=play/name
    files.append(log)
    text=log.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('direction-verified samples=11 denied=2 warm='+warm)==1
    # The probe deliberately requests a stale generation, then a locked floor.
    denied=re.findall(r'java\.sql\.SQLException: ([^\r\n]+)',text)
    assert denied==['Stale or exhausted character generation','Quest directory access denied'],denied
    assert text.count('Async SQLite operation failed')==2 and 'direction-failed' not in text
    journal=re.findall(r'direction-journal (\d+) (\d+) (\[.*?\])',text)
    synthetic=re.findall(r'direction-synthetic (\d+) (\d+) (\[.*?\])',text)
    assert len(journal)==11 and [int(a) for a,b,c in journal if c!='[]']==[1,2]
    assert 'Còn 8 ' in journal[1][2] and 'NPC' in journal[2][2]
    assert len(synthetic)==21
    for i,(floor,step,line) in enumerate(synthetic):
        assert int(floor)==i//3+1 and int(step)==i%3 and ['Bãi ','Tâm sân','NPC'][i%3] in line
    runs.append(dict(log=name,journal=journal,synthetic=synthetic,denied=denied,errors=[l for l in text.splitlines() if 'ERROR]:' in l]))
assert all(runs[0][k]==runs[1][k] for k in ('journal','synthetic'))
print(json.dumps(dict(scope='Journal inspect and V4 questRoute on Paper, simulated positions, no client',
    focused=477,regression=1804,suites=len(reports),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
