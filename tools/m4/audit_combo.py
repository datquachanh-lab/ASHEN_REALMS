"""Read-only verification of the measured combo intervals."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_combo")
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
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/ComboProbe.java'),play/'server/plugins/ComboProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[473,1800]):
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
changed=set()
samples=0
def pose(track,t):
    for a,b in zip(track,track[1:]):
        if a['time']<=t<=b['time']:
            frac=(t-a['time'])/(b['time']-a['time'])
            return [float(a['data_points'][0][k])*(1-frac)+float(b['data_points'][0][k])*frac for k in 'xyz']
    nearest=track[0] if t<track[0]['time'] else track[-1]
    return [float(nearest['data_points'][0][k]) for k in 'xyz']
for row in manifest.read_text().splitlines():
    _,key,sha=row.split()
    path=server/'plugins/BetterModel/models'/(key+'.bbmodel')
    old=prior/path.name
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
    current,original=json.loads(path.read_bytes()),json.loads(old.read_bytes())
    new,prev=current.pop('animations'),original.pop('animations')
    assert current==original
    for c,o in zip(new,prev,strict=True):
        label=key+'/'+c['name']
        if label in pairs:
            window=pairs[label]['observed']
            assert c['length']*20<=window['delay'] and c['length']*20>window['lastStrike']
        if c==o:continue
        changed.add(label)
        assert pairs[label]['overlap']>0
        assert abs(c.pop('length')*20-window['delay']+1)<1e-6
        assert abs(o.pop('length')*20-pairs[label]['clipTicks'])<1e-6
        new_tracks,old_tracks=c.pop('animators'),o.pop('animators')
        assert c==o and new_tracks.keys()==old_tracks.keys()
        for uid,track in new_tracks.items():
            before=old_tracks[uid]
            frames,prior_frames=track.pop('keyframes'),before.pop('keyframes')
            assert track==before
            chs={k['channel'] for k in frames}
            assert chs=={k['channel'] for k in prior_frames}
            for ch in chs:
                l,r=[sorted((k for k in fs if k['channel']==ch),key=lambda k:k['time']) for fs in [prior_frames,frames]]
                assert all(k['interpolation']=='linear' for k in l+r)
                assert all(a['time']<b['time'] for a,b in zip(r,r[1:]))
                assert r[-1]['time']<window['delay']/20 and pose(l,10)==pose(r,10)
                times={k['time'] for k in l+r if k['time']<=window['lastStrike']/20}
                times.update(i/100 for i in range(5*window['lastStrike']+1))
                for t in times:
                    assert max(abs(a-b) for a,b in zip(pose(l,t),pose(r,t)))<1e-6,(label,ch,t)
                    samples+=1
assert changed=={k for k,v in pairs.items() if v['overlap']} and len(changed)==19
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    p=play/log
    files.append(p)
    text=p.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('combo-verified warm='+warm+' pairs=25')==1
    assert 'java.sql.SQLException:' not in text
    states=defaultdict(dict)
    ids={}
    for label,uid,t,state in re.findall(r'combo-sample (\S+) ([0-9a-f-]+) (\d+) (\S+)',text):
        assert ids.setdefault(label,uid)==uid and int(t) not in states[label]
        states[label][int(t)]=state
    assert set(states)==set(pairs) and len(set(ids.values()))==25
    for label,uid in ids.items():
        delay=pairs[label]['observed']['delay']
        assert sorted(states[label])==[0,4,delay,delay+4]
        assert re.findall('attack-signal '+uid+r' accepted=(\w+) clip=(\w+)',text)==[
            ('true',label.split('/')[1]),('true',pairs[label]['observed']['next'])]
    runs.append(dict(log=log,states=states,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Replay of measured schedule on tracker, no connected player.',focused=473,regression=1800,
    suites=len(reports),tables={k:len(v) for k,v in before.items()},changed=sorted(changed),samples=samples,runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
