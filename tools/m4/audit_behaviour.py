"""Validate the no-player M4 behaviour run against the exact sources. Run from project root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib, json,re,yaml,zipfile,xml.etree.ElementTree as ET
base=Path('.runtime_sandbox/m4_valthera_ai')
d=base/'play'
server=d/'server'
log=(d/'paper.log').read_text(errors='replace')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert 'disabled cleanly' in log and 'All dimensions are saved' in log and 'behaviour-probe-finished' in log
assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
files=[Path('pom.xml'),*[p for p in Path('src').rglob('*') if p.is_file()]]
assert all(sha(f)==sha(base/f) for f in files)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1537,failures=0,errors=0,skipped=0)
jar=server/'plugins/AshenRPG.jar'
assert sha(jar)==sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(jar) as z:
 config=yaml.safe_load(z.read('config/valthera_balance.yml'))['species']
 raw=yaml.safe_load(z.read('config/valthera.yml'))['mobs']
 profiles=yaml.safe_load(z.read('config/valthera_behaviour.yml'))['profiles']
 for name,p in profiles.items():
  config[name].update(poise=p['movement']['poise'],speed=p['movement']['walk_speed'])
 for f in ['world/valthera/ValtheraBehaviour','listeners/ValtheraAgent','world/valthera/ValtheraHost','world/valthera/Valthera','listeners/PaperValthera']:
  path='com/ashenrealms/rpg/'+f+'.class'
  assert (base/'target/classes'/path).read_bytes()==z.read(path)
expected={i for i in config if raw[i]['tier'] in ('ELITE','NORMAL')}
assert len(expected)==18
measurements={}
for phase in ['bound','settled','afterSkills','detached','plain']:
 rows=re.findall(r'\[BehaviourProbe\] '+phase+r' (\w+) ([\w-]+) stats=(\[.*?\]) trackers=(\d+)',log)
 assert len(rows)==18 and {x[0] for x in rows}==expected and len(set(x[1] for x in rows))==18
 for name,uid,values,n in rows:
  assert json.loads(values)==[config[name][k] for k in ['hp','hp','damage','def','res','poise','speed']]
  assert int(n)==int(phase in ('bound','settled','afterSkills'))
 measurements[phase]=rows
assert measurements['bound']==measurements['settled']
assert [x[:3] for x in measurements['bound']]==[x[:3] for x in measurements['detached']]
assert not set(x[1] for x in measurements['bound']).intersection(x[1] for x in measurements['plain'])
paths=[base/'regression.log',d/'paper.log',server/'paper-1.21.4.jar',*sorted((server/'plugins').glob('*.jar')),Path('tools/m4/visuals/ValtheraVisuals.java'),Path('review/m4/probe/BehaviourProbe.java')]
result=dict(build=dict(stats=stats,inputs=len(files),xml=len(suite)),measurements=measurements,sha256={str(p):sha(p) for p in paths},events=[l for l in log.splitlines() if 'attack-signal' in l or 'attack-control' in l])
assert measurements['bound']==measurements['afterSkills']
animated=re.findall(r'attack-signal ([\w-]+) accepted=true clip=(\w+)',log)
expected_clips=[(uid,s['clip']) for name,uid,_,_ in measurements['bound'] for s in profiles[name]['skills']]
assert len(expected_clips)==24 and sorted(animated)==sorted(expected_clips+[(measurements['bound'][0][1],'attack')]),animated
assert 'events=1 hp=100.0 after=100.0' in log
result["accepted"]=animated
print(stats,sha(jar),len(result['events']))
result["source_manifest"]=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in files},sort_keys=True).encode()).hexdigest()
report=Path('review/m4/behaviour-paper.json')
if report.exists():
 assert json.loads(report.read_text())==result
else:
 with report.open("x",encoding="utf8") as out: json.dump(result,out,indent=2)
