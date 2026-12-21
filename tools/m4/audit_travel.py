"""Check Valthera flight and rush probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_valthera_travel')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1565,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraFlightTest','ValtheraEffectsTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 for k in ['combat/CombatHits','skills/ValtheraEffects','listeners/ValtheraAgent','world/valthera/ValtheraFlight','world/valthera/ValtheraRush']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/TravelProbe.java')]
for play in sorted(base.glob('play*')):
 log=(play/'paper.log').read_text(errors='replace')
 assert sha(play/'server/plugins/AshenRPG.jar')==out['jar']
 assert all(t in log for t in ['travel-probe-finished','disabled cleanly','All dimensions are saved'])
 paths+=[play/'paper.log',play/'server/paper-1.21.4.jar',*sorted((play/'server/plugins').glob('*.jar'))]
 out[play.name]=[l for l in log.splitlines() if '[TravelProbe]' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
lanes=re.findall(r'lane=(\w+) wall=(true|false) reach=([\d.]+) contacts=(\[.*?\]) pass=(true|false) x=(\[.*?\])',log)
assert len(lanes)==8 and len({r[0] for r in lanes if r[1]=='false'})==7
for name,wall,reach,contacts,passed,x in lanes:
 samples=json.loads(x)
 assert passed=='true' and len(samples)==12
 if wall=='true':
  assert not json.loads(contacts) and max(samples)<2.5
 else:
  assert len(json.loads(contacts))==1 and abs(samples[-1]-float(reach))<.25
assert 'bolt wall=false contacts=1 steps=4' in log and 'bolt wall=true contacts=0 steps=2 stopX=5.0' in log
assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/travel-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
