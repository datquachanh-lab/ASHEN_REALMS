"""Check Valthera Warbear probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_valthera_bear')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1572,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraWarbearTest',)) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 for k in ['listeners/PaperValthera','listeners/PaperSkillScene','listeners/PaperSkills','world/valthera/ValtheraHost','world/valthera/Warbear','world/valthera/ValtheraRush','listeners/ValtheraAgent','combat/MobCombatSink','combat/NonPlayerCombatRegistry','skills/CombatSkillBridge','skills/ValtheraEffects']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/WarbearProbe.java')]
for play in sorted(base.glob('play*')):
 log=(play/'paper.log').read_text(errors='replace')
 assert sha(play/'server/plugins/AshenRPG.jar')==out['jar']
 assert all(t in log for t in ['warbear-finished','disabled cleanly','All dimensions are saved'])
 paths+=[play/'paper.log',play/'server/paper-1.21.4.jar',*sorted((play/'server/plugins').glob('*.jar'))]
 out[play.name]=[l for l in log.splitlines() if '[WarbearProbe]' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
assert 'warbear-verified=3' in log and 'warbear-failed' not in log
rows=re.findall(r'warbear-lane=(\d+) dx=([.\d]+) wall=(true|false) plates=(\d+) stunned=(true|false) physical=([.\d]+) poise=([.\d]+)',log)
assert [r[0] for r in rows]==['0','1','2']
for n,dx,wall,plates,stun,physical,poise in rows:
 assert float(poise)==250
 assert (abs(float(dx)-9.5)<.1 if n=='0' else 3<float(dx)<4.5)
 assert (wall,int(plates),stun,float(physical))==(('true',2,'true',112.5) if n=='1' else ('false',3,'false',75))
paths.append(Path('review/m4/probe/BossHealthProbe.java'))
for name,total in [("focused",141),("regression",1572)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/warbear-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
