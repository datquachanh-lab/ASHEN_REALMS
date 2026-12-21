"""Read-only verification of the measured combo intervals."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_guardlevel")
play=base/"frames"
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
assert sum(len(r.findall('testcase')) for r in reports)==1849
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/FramesProbe.java'),play/'server/plugins/FramesProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[108,1849]):
    text=file.read_text(errors='replace')
    assert 'BUILD SUCCESS' in text and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in text
import zipfile
manifest=Path('src/main/resources/config/mob_models.sha256')
files.extend([manifest,server/'motion.txt',Path('tools/m4/motion_assets.py'),Path('tools/m4/model_ownership.py')])
with zipfile.ZipFile(jar) as z:
    assert z.read('config/mob_models.sha256')==manifest.read_bytes()
from collections import defaultdict
prior=base.parent/'m4_cadence/play/server/plugins/BetterModel/models'
windows=Path('tools/m4/combo_windows.json')
files.extend([windows,Path('tools/m4/ComboClock.java'),server/'pairs.txt'])
pairs=json.loads(windows.read_bytes())
assert pairs==json.loads((base.parent/'m4_cadence/combo/pairs.json').read_bytes())
files.extend([server/'plugins/BetterModel-2.2.0-paper.jar',server/'plugins/ValtheraVisuals.jar',Path('tools/m4/run_surge.py'),Path(__file__).relative_to(Path.cwd())])
assert hashlib.sha256(jar.read_bytes()).hexdigest()=='f81ef7d15143b57d24f4e23c42ac336196e744b34bf740dd50c38d667b4a88d4'
for row in manifest.read_text().splitlines():
    _,key,sha=row.split()
    path=server/'plugins/BetterModel/models'/(key+'.bbmodel')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    p=play/log
    files.append(p)
    text=p.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('frames-verified warm='+warm+' pairs=25')==1
    assert 'java.sql.SQLException:' not in text
    states=defaultdict(dict)
    ids={}
    for label,uid,t,state in re.findall(r'frames-sample (\S+) ([0-9a-f-]+) (\d+) (\S+)',text):
        assert ids.setdefault(label,uid)==uid and int(t) not in states[label]
        states[label][int(t)]=state
    assert set(states)==set(pairs) and len(set(ids.values()))==25
    stats={}
    for label,uid in ids.items():
        delay=pairs[label]['observed']['delay']
        assert sorted(states[label])==[0,4,delay,delay+4]
        assert re.findall('attack-signal '+uid+r' accepted=(\w+) clip=(\w+)',text)==[
            ('true',label.split('/')[1]),('true',pairs[label]['observed']['next'])]
        frames=re.findall('frames-tick '+uid+r' (\d+) (\S+) (true|false) (\d+)',text)
        assert [int(r[0]) for r in frames]==list(range(86))
        a,b=label.split('/')[1],pairs[label]['observed']['next']
        split=delay*2
        assert [r[1] for r in frames]==[a]*split+[b]*(86-split),label
        counts=[int(r[3]) for r in frames]
        assert sum(counts[:split])>0 and sum(counts[split:])>0
        stats[label]=dict(next=b,switchFrame=split,distinct=a!=b,entriesBefore=sum(counts[:split]),entriesAfter=sum(counts[split:]),entriesAtCue=counts[split])
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert text.count('frames-tick ')==2150 and text.count('attack-signal ')==50
    runs.append(dict(log=log,stats=stats,states=states,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Manual RenderPipeline.tick x2 per tick on idle Paper trackers. No client or network send. Repeated clip names cannot prove restart.',focused=108,regression=1849,
    suites=len(reports),tables={k:len(v) for k,v in before.items()},framesPerRun=2150,runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
