"""Check Valthera Warhound probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_valthera_hound')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1596,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith('ValtheraWarhoundTest') for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 for k in ['listeners/PaperValthera','listeners/PaperSkillScene','listeners/PaperSkills','world/valthera/ValtheraHost','world/valthera/Warhound','world/valthera/HoundDash','skills/ActiveEffectRegistry','skills/ActiveEffectRegistry$Entry','world/valthera/ValtheraBehaviour','world/valthera/ValtheraBehaviour$Brain','world/valthera/Valthera','listeners/ValtheraAgent','combat/PoiseManager','combat/MobCombatSink','combat/NonPlayerCombatRegistry','skills/CombatSkillBridge','skills/ValtheraEffects']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/WarhoundProbe.java')]
for play in sorted(base.glob('play*')):
 log=(play/'paper.log').read_text(errors='replace')
 assert sha(play/'server/plugins/AshenRPG.jar')==out['jar']
 assert all(t in log for t in ['warhound-finished','disabled cleanly','All dimensions are saved'])
 paths+=[play/'paper.log',play/'server/paper-1.21.4.jar',*sorted((play/'server/plugins').glob('*.jar'))]
 out[play.name]=[l for l in log.splitlines() if '[WarhoundProbe]' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
assert 'warhound-verified=5' in log and 'warhound-failed' not in log
rows=re.findall(r'warhound-lane=(\d+) dx=(\S+) dz=(\S+) height=(\S+) side=(\S+) contact=(\d+) tick=(\d+) complete=(\w+)',log)
assert len(rows)==5 and {int(r[0]) for r in rows}==set(range(5))
for n,x,z,y,b,h,t,c in rows:
 n,x,z,y,b=int(n),float(x),float(z),float(y),float(b)
 assert h=='1' and c==('false' if n==1 else 'true')
 if n in (0,4): assert abs(x-7.5)<.15 and y>.65 and int(t)==(6 if n==0 else 5)
 if n==1: assert 2<x<4.5
 if n==2: assert x>4 and abs(z)<.2 and b>1
 if n==3: assert abs(z+4)<.15 and abs(x)<.15
paths.append(Path('review/m4/probe/BossHealthProbe.java'))
for name,total in [("focused",165),("regression",1596)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/warhound-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
