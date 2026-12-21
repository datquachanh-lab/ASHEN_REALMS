"""Read-only verification of the two stopped party admission sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_signup")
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
assert sum(len(s.findall('testcase')) for s in focused)==316
assert not any(s.findall('.//'+t) for s in focused for t in ('failure','error','skipped'))
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[316,1831]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1831
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
assert len(suites)==243
for report in [focused,suites]:
    assert sum(len(s.findall('testcase')) for s in report if s.get('name','').endswith('ValtheraGuardianSignupTest'))==5
runs=[]
scales={1:(1,1),2:(1.65,1.15),3:(2.3,1.3),4:(2.95,1.45),5:(3.6,1.6)}
samples=[]
for mode,name in [("false","paper.log"),("true","restart.log")]:
    p=play/name
    logs.append(p)
    text=p.read_text(encoding="utf8")
    assert "All dimensions are saved" in text and "signup-failed" not in text
    assert text.count("signup-verified warm="+mode+" cases=35")==1
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert all('Failed to request yggdrasil public key' in l for l in text.splitlines() if 'ERROR]:' in l)
    start,=re.findall(r'signup-start (\d+)',text)
    clock=re.findall(r'signup-clock (\d+) (\w+) (\w+) (\w+)',text)
    assert [(int(t)-int(start),a,b,c) for t,a,b,c in clock]==[(100,'REMIND','REMIND','WAIT'),(199,'WAIT','WAIT','WAIT'),(200,'VERIFY','INCOMPLETE','VERIFY')]
    rows=re.findall(r"signup-floor=(\d+) size=(\d+) hp=(\d+) hpScale=([.\d]+) damageScale=([.\d]+) adds=(\w+) aoe=(\w+)",text)
    assert len(rows)==35 and len({(f,n) for f,n,*_ in rows})==35
    data={(int(f),int(n)):int(hp) for f,n,hp,*_ in rows}
    for f,n,hp,health,dmg,adds,aoe in rows:
        assert 1<=int(f)<=7 and (float(health),float(dmg))==scales[int(n)]
        assert adds==aoe==str(int(n)>=3).lower()
        assert int(hp)>0 and int(hp)==int(data[int(f),1]*float(health)+.5)
    samples.append(data)
    runs.append([s for s in text.splitlines() if "signup-verified" in s or "signup-clock" in s or "signup-start" in s or "ERROR]:" in s or "Missing data pack" in s])
assert samples[0]==samples[1]
files=[jar,db,seed,first,Path('tools/m4/audit_signup.py'),Path('tools/m4/run_surge.py'),server/'owners.txt',
       *[Path('src/main/java/com/ashenrealms/rpg/listeners/'+f+'.java') for f in ('GuardianArena','GuardianSignup','PaperParty')],*logs,server/"plugins/SignupProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/SignupProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),server/"paper-1.21.4.jar"]
print(json.dumps(dict(scope="Paper tick decisions and separate Guardian key checks, synthetic seats. No client, queue events or combat.",inputs=len(inputs),
    focused=316,regression=1831,suites=len(suites),tables_preserved=len(before),scale=scales,hp={i:[samples[0][i,n] for n in scales] for i in range(1,8)},runs=runs,
    hashes={str(p.as_posix()):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
