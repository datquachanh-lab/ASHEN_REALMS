"""Read-only verification of the two isolated animation runs."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_motion")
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
assert sum(len(r.findall('testcase')) for r in reports)==1800
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/MotionProbe.java'),play/'server/plugins/MotionProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[473,1800]):
    text=file.read_text(errors='replace')
    assert 'BUILD SUCCESS' in text and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in text
import zipfile
manifest=Path('src/main/resources/config/mob_models.sha256')
files.extend([manifest,server/'motion.txt',Path('tools/m4/motion_assets.py'),Path('tools/m4/model_ownership.py')])
with zipfile.ZipFile(jar) as z:
    assert z.read('config/mob_models.sha256')==manifest.read_bytes()
expected={}
changed=loops=fixed=0
for row in manifest.read_text().splitlines():
    floor,name,sha=row.split()
    path=server/'plugins/BetterModel/models'/(name+'.bbmodel')
    old=play/'baseline-models'/path.name
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
    current,original=json.loads(path.read_bytes()),json.loads(old.read_bytes())
    clips=current.pop('animations')
    previous=original.pop('animations')
    assert current==original
    changed+=int(previous!=clips)
    expected[name]=[]
    for c,o in zip(clips,previous,strict=True):
        anim=c.pop('animators')
        prev=o.pop('animators')
        assert c==o and anim
        if not prev:
            assert name=='draconis_storm_serpent'
            fixed+=1
        elif anim!=prev:
            assert c['name']=='idle'
            loops+=1
        expected[name].append(c['name'])
        for bone in anim.values():
            for channel in ('rotation','position'):
                frames=sorted((k for k in bone['keyframes'] if k['channel']==channel),key=lambda f:f['time'])
                if frames and c['loop']=='loop':
                    assert frames[0]['data_points']==frames[-1]['data_points']
assert (len(expected),changed,loops,fixed)==(161,75,74,6)
logs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    p=play/log
    files.append(p)
    text=p.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('motion-verified warm='+warm+' models=161 requests=1463')==1
    assert 'java.sql.SQLException:' not in text
    ids=dict(re.findall(r'motion-host ([0-9a-f-]+) (\w+)',text))
    assert len(ids)==161 and set(ids.values())==set(expected)
    hits={name:[] for name in expected}
    rejected=[]
    for uid,ok,key in re.findall(r'attack-signal ([0-9a-f-]+) accepted=(true|false) clip=(\w+)',text):
        hits[ids[uid]].append(key)
        if ok!='true':rejected.append([ids[uid],key])
    assert hits==expected
    logs.append(dict(log=log,hosts=len(ids),requests=sum(map(len,hits.values())),rejected=rejected,
        errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Explicit tracker cues, no live players or visual acceptance.',focused=473,regression=1800,
    suites=len(reports),tables={k:len(v) for k,v in before.items()},modelsChanged=changed,loops=loops,emptyRepaired=fixed,
    runs=logs,hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
if any(run['rejected'] for run in logs):raise SystemExit(1)
