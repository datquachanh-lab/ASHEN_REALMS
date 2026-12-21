"""Read-only verification of the two isolated FAN clock runs."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_cadence")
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
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/CadenceProbe.java'),play/'server/plugins/CadenceProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[473,1800]):
    text=file.read_text(errors='replace')
    assert 'BUILD SUCCESS' in text and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in text
import zipfile
manifest=Path('src/main/resources/config/mob_models.sha256')
files.extend([manifest,server/'motion.txt',Path('tools/m4/motion_assets.py'),Path('tools/m4/model_ownership.py')])
with zipfile.ZipFile(jar) as z:
    assert z.read('config/mob_models.sha256')==manifest.read_bytes()
prior=base.parent/'m4_motion/play/server/plugins/BetterModel/models'
changed=[]
ids={'sylvaris_grove_moth','khazdrumm_crystal_bat','sylvaris_canopy_wyvern','khazdrumm_crystal_drake'}
for row in manifest.read_text().splitlines():
    _,key,sha=row.split()
    path=server/'plugins/BetterModel/models'/(key+'.bbmodel')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
    old=prior/path.name
    if old.read_bytes()==path.read_bytes():continue
    changed.append(key)
    model,source=json.loads(path.read_bytes()),json.loads(old.read_bytes())
    clip=next(c for c in model['animations'] if c['name']=='skill_1')
    orig=next(c for c in source['animations'] if c['name']=='skill_1')
    assert clip['length']==1.75 and orig['length']==.95
    for bone in clip['animators'].values():
        keys={k['time']*20:float(k['data_points'][0]['z']) for k in bone['keyframes']}
        assert [abs(keys[t]) for t in (0,14,17,20,35)]==[0,56,62,68,0]
    clip.update(length=orig['length'],animators=orig['animators'])
    assert model==source
assert sorted(changed)==['khazdrumm_crystal_bat','sylvaris_grove_moth']
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    p=play/log
    files.append(p)
    text=p.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('cadence-verified warm='+warm+' sent=12 contacts=12 walls=12 interrupted=4')==1
    assert 'java.sql.SQLException:' not in text
    bindings=dict(re.findall(r'cadence-host (\w+) ([0-9a-f-]+) skill_1 start=',text))
    assert set(bindings)==ids and len(set(bindings.values()))==4
    for uid in bindings.values():assert text.count('attack-signal '+uid+' accepted=true clip=skill_1')==1
    for action,delay in [('release',0),('contact',4)]:
        events=re.findall(r'cadence-'+action+r' (\w+) (\d+) tick=(\d+)',text)
        assert sorted(events)==sorted((key,str(i),str(14+i*3+delay)) for key in ids for i in range(3))
    runs.append(dict(log=log,bindings=bindings,release=[14,17,20],contact=[18,21,24],walls=12,interrupted=4,
        errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Scheduled Brain, explicit visual cues and ValtheraFlight with synthetic boxes, no Player.',
    focused=473,regression=1800,suites=len(reports),tables={k:len(v) for k,v in before.items()},changed=changed,runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
