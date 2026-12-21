"""Read-only verification of the two stopped Guardian notice sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_notice")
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
assert snapshot(db)==before==snapshot(first)
import zipfile,sys
assert len(sys.argv)==2 and hashlib.sha256(jar.read_bytes()).hexdigest()==sys.argv[1].lower()
with zipfile.ZipFile(jar) as z:
    for f in (base/'target/classes').rglob('*.class'):
        assert f.read_bytes()==z.read(f.relative_to(base/'target/classes').as_posix())
focused=[ET.parse(p).getroot() for p in (base/'focused-xml').glob('TEST-*.xml')]
assert sum(len(s.findall('testcase')) for s in focused)==318
assert not any(s.findall('.//'+t) for s in focused for t in ('failure','error','skipped'))
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[318,1833]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1833
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
assert len(suites)==243
for report in [focused,suites]:
    assert sum(len(s.findall('testcase')) for s in report if s.get('name','').endswith('ValtheraGuardianSignupTest'))==7
files=[jar,db,seed,first,*logs,server/"plugins/NoticeProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/NoticeProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),server/"paper-1.21.4.jar",
       Path("tools/m4/audit_notice.py"),Path("tools/m4/run_surge.py"),
       *[Path("src/main/java/com/ashenrealms/rpg/listeners/"+f+".java") for f in ("GuardianArena","GuardianSignup","PaperParty","PaperValthera")]]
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
    assert text.count('notice-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'notice-failed' not in text
    summary=[list(map(int,r)) for r in re.findall(r'notice-route (\d+) (\d+) (-?\d+) (-?\d+) (-?\d+) (\d+)',text)]
    assert len(summary)==7
    assert summary==json.loads(Path('review/m4/trail-paper.json').read_bytes())['runs'][0]['summary']
    assert re.findall(r'notice-modes (\d+) (\d+)',text)==[(str(k),'6') for k in range(1,8)]
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert all('Failed to request yggdrasil public key' in l for l in text.splitlines() if 'ERROR]:' in l)
    for i,(s,p,r) in enumerate(zip(summary,plans,roads),1):
        assert s[0]==p['floor']==r['floor']==i
        assert p['path']==r['roads'][-7] and p['path'][0]==p['city'][::2]
        assert s[2:5:2]==p['path'][-1] and s[3]==p['arena'][1]
        assert 1<s[1]<2000 and s[1]-1<=s[-1]<=8*(s[1]-1)
    if runs:assert runs[0]['summary']==summary
    runs.append(dict(log=log,summary=summary,notices=42,arrival='free' if warm=='true' else 'fighting',errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Paper star item lore for six constructed states per world and Trail.advance with proxy locations, synthetic ticks, no player session or terrain traversal',
    columns=['floor','samples','x','y','z','particles'],
    focused=318,regression=1833,suites=len(suites),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
