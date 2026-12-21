"""Read-only verification of the two stopped giverpad sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_sealroute")
play=base/"giverpad"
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
assert sum(len(s.findall('testcase')) for s in focused)==202
assert not any(s.findall('.//'+t) for s in focused for t in ('failure','error','skipped'))
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[202,1860]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1860
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
assert len(suites)==249
for report in [focused,suites]:
    assert {c.get('name') for s in report for c in s.findall('testcase')} >= {
        'sevenWalksAvoidReturnAndStopPointingBackAfterPassingGold','noClaimAdviceForMissingProofOpenPassageOrLevelGap','keyRequiresBothObjectivesOnEveryFloor'}
files=[jar,db,seed,first,*logs,server/"plugins/GiverpadProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/GiverpadProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),Path(__file__).relative_to(Path.cwd())]
assert {p.name:p.read_bytes() for p in xml}=={p.name:p.read_bytes() for p in (base/'regression-xml').glob('TEST-*.xml')}
files.extend([server/'owners.txt',Path('tools/m4/run_surge.py')])
assert len(set((server/'owners.txt').read_text().splitlines()))==7
book=Path('review/m4/grade-book.json')
files.append(book)
expected={(d['world'],n['id']):n['pos'] for d in json.loads(book.read_bytes())['floors'] for n in d['npc']
          if n['role'] in ('BLACKSMITH','MAIN_QUEST_GIVER','BOSS_GATEKEEPER')}
baseline=Path('review/m4/giverwalk-paper.json')
files.append(baseline)
prior=json.loads(baseline.read_bytes())
absent={(w,n) for w,n,p in prior['runs'][0]['rows'] if p=='ABSENT'}
assert len(absent)==15
from portal_check import read_chunk,block
for w,n in absent:
    x,y,z=expected[w,n]
    a,b=[read_chunk(Path.cwd()/folder/w,x//16,z//16) for folder in [base/'giverwalk/server',server]]
    assert all(block(a,x,h,z)==block(b,x,h,z) for h in range(y-1,y+2))
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('giverpad-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'giverpad-failed' not in text
    rows=re.findall(r'giverpad-row (\w+) (\w+) (-?\d+,-?\d+,-?\d+) \[([A-Z, ]+)\]',text)
    assert len(rows)==15 and {r[:2] for r in rows}==absent
    for world,npc,point,materials in rows:
        x,y,z=expected[world,npc]
        assert list(map(int,point.split(',')))==[x,y,z]
        region=read_chunk(Path.cwd()/server/world,x//16,z//16)
        assert materials.split(', ')==[block(region,x,h,z).split(':')[1].upper() for h in range(y-1,y+2)]
    assert text.count('giverpad-finished')==1
    assert text.count('schema v4')>=1
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert all('Failed to request yggdrasil public key' in l for l in text.splitlines() if 'ERROR]:' in l)
    if runs:assert runs[0]['rows']==rows
    runs.append(dict(log=log,rows=rows,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Paper synthetic viewer, temporary stone support plus two air blocks then restoration. No player or click, no full path.',
    columns=['world','npc','feet','original'],
    focused=202,regression=1860,suites=len(suites),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
