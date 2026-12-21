"""Read-only verification of the two stopped kitprofile sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_kitprofile2")
play=base/"kitprofile"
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
assert sum(len(s.findall('testcase')) for s in focused)==150
assert not any(s.findall('.//'+t) for s in focused for t in ('failure','error','skipped'))
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[150,1851]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1851
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
assert len(suites)==247
for report in [focused,suites]:
    assert {c.get('name') for s in report for c in s.findall('testcase')} >= {
        'profileShowsOnlyAppliedBonusesAndRejectsOldSnapshots','profilePortraitOnlyUsesTheTwoLeftColumnsOfTheUpperInventory'}
files=[jar,db,seed,first,*logs,server/"plugins/KitprofileProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/KitprofileProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),Path(__file__).relative_to(Path.cwd())]
assert {p.name:p.read_bytes() for p in xml}=={p.name:p.read_bytes() for p in (base/'regression-xml').glob('TEST-*.xml')}
files.extend([server/'owners.txt',Path('tools/m4/run_surge.py')])
trial=base.parent/'m4_kitprofile'/'focused.log'
prior=base/'play'/'paper.log'
assert 'Tests run: 150, Failures: 1' in trial.read_text(errors='replace')
assert 'kitprofile-failed java.lang.IllegalStateException: stale' in prior.read_text(errors='replace')
assert (base/'play'/'server'/'plugins'/'AshenRPG.jar').read_bytes()==jar.read_bytes()
files.extend([trial,prior,base/'play'/'server'/'plugins'/'KitprofileProbe.jar'])
assert len(set((server/'owners.txt').read_text().splitlines()))==7
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('kitprofile-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'kitprofile-failed' not in text
    rows=re.findall(r'kitprofile-row (\d+) (\d+) (\d+) (\d+)',text)
    assert rows==[(str(i),str(i if i<7 else 5),str(4 if i else 0),str(min(i,6))) for i in range(8)]
    assert text.count('revision-guard rejected=0 accepted=1')==1
    assert text.count('schema v4')>=1
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert all('Failed to request yggdrasil public key' in l for l in text.splitlines() if 'ERROR]:' in l)
    if runs:assert runs[0]['rows']==rows
    runs.append(dict(log=log,rows=rows,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Paper inventory and item lore, synthetic in-memory equipment and proxy capturing openInventory. No real player, pack, click, custody or login.',
    previous=['First focused fixture damaged a 120 durability helmet by only 100.', 'First Paper probe supplied a generation 1 amulet at unchanged revision. Guard rejected update.'],
    columns=['step','effectivePieces','loreLines','savedSlots'],
    focused=150,regression=1851,suites=len(suites),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
