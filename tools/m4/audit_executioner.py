"""Check Valthera Executioner probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_valthera_executioner3')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1579,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraExecutionerTest',)) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 for k in ['listeners/PaperValthera','listeners/PaperSkillScene','listeners/PaperSkills','world/valthera/ValtheraHost','world/valthera/Executioner','world/valthera/ValtheraBehaviour','world/valthera/ValtheraBehaviour$Brain','world/valthera/Valthera','listeners/ValtheraAgent','combat/MobCombatSink','combat/NonPlayerCombatRegistry','skills/CombatSkillBridge','skills/ValtheraEffects']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/ExecutionerProbe.java')]
for play in sorted(base.glob('play*')):
 log=(play/'paper.log').read_text(errors='replace')
 assert sha(play/'server/plugins/AshenRPG.jar')==out['jar']
 assert all(t in log for t in ['executioner-finished','disabled cleanly','All dimensions are saved'])
 paths+=[play/'paper.log',play/'server/paper-1.21.4.jar',*sorted((play/'server/plugins').glob('*.jar'))]
 out[play.name]=[l for l in log.splitlines() if '[ExecutionerProbe]' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
assert 'executioner-verified=747' in log and 'executioner-failed' not in log
rows=re.findall(r'executioner-lane=(\d+) tick=(\d+) active=(true|false) exposed=(true|false) poise=([.\d]+)',log)
assert len(rows)==24 and {(int(n),int(t)) for n,t,*_ in rows}=={(n,t) for n in range(3) for t in (8,9,30,31,32,55,248,249)}
for n,t,a,e,p in rows:
 n,t=int(n),int(t)
 assert float(p)==(210 if n==0 else 220)
 assert (a=="true")== (n!=0 and 9<=t<(31 if n==1 else 249))
 assert (e=="true")== ((n==0 and 8<=t<32) or (n==1 and 31<=t<55))
paths.append(Path('review/m4/probe/BossHealthProbe.java'))
for name,total in [("focused",148),("regression",1579)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/executioner-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
