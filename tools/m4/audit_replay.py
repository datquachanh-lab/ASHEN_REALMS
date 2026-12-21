"""Read-only verification of the measured combo intervals."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_guardlevel")
play=base/"replay"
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
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/ReplayProbe.java'),play/'server/plugins/ReplayProbe.jar',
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
    assert text.count('replay-verified warm='+warm+' pairs=33')==1
    assert 'java.sql.SQLException:' not in text
    states=defaultdict(dict)
    ids={}
    for label,uid,t,state in re.findall(r'replay-sample (\S+) ([0-9a-f-]+) (\d+) (\S+)',text):
        assert ids.setdefault(label,uid)==uid and int(t) not in states[label]
        states[label][int(t)]=state
    names={k.split('/')[0] for k,v in pairs.items() if k.endswith('/attack') and v['observed']['next']=='attack'}
    assert len(names)==11 and set(states)=={k+'/'+str(i) for k in names for i in range(1,4)} and len(set(ids.values()))==33
    stats={}
    for name in sorted(names):
        streams=[]
        for i in range(1,4):
            label=name+'/'+str(i)
            uid=ids[label]
            assert sorted(states[label])==[0,4,20,24]
            assert re.findall('attack-signal '+uid+r' accepted=(\w+) clip=(\w+)',text)==[('true','attack')]*(2 if i==3 else 1)
            frames=re.findall('replay-tick '+uid+r' (\d+) (\S+) (true|false) (\d+)',text)
            assert [int(r[0]) for r in frames]==list(range(132))
            streams.append([(state,int(n)) for _,state,_,n in frames])
        early,late,both=streams
        assert early[:40]==both[:40] and early[0][0]=='attack' and late[40][0]==both[40][0]=='attack'
        def end(s):
            return max(i for i,p in enumerate(s) if p[1]>0)
        stats[name]=dict(lastNonempty=list(map(end,streams)),
            longerThanSingle=end(both)>end(early),alignsWithLate=end(both)==end(late),
            frameDifferencesFromEarly=sum(a!=b for a,b in zip(early[40:],both[40:])),
            frameDifferencesFromLate=sum(a!=b for a,b in zip(late[40:],both[40:])))
    assert all(v['lastNonempty']==[39,79,79] and v['frameDifferencesFromLate']==0 and v['frameDifferencesFromEarly']>0 for v in stats.values())
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert text.count('replay-tick ')==4356 and text.count('attack-signal ')==44
    runs.append(dict(log=log,stats=stats,states=states,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Manual RenderPipeline.tick x2 per tick on idle Paper trackers. No client or network send. Early vs late vs repeated cue. Compared clip names and bundle sizes, not poses.',focused=108,regression=1849,
    suites=len(reports),tables={k:len(v) for k,v in before.items()},framesPerRun=4356,runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
