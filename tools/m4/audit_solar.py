"""Check Valthera Solar probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_valthera_solar')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1616,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraSolarTest','ValtheraGuardianTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 for k in ['listeners/GuardianArena','listeners/GuardianFight','listeners/PaperSkillScene','listeners/PaperSkills','world/valthera/SolarSeal','world/valthera/EclipseLeap','world/valthera/FallenGuardian','world/valthera/GuardianTrial','skills/CombatSkillBridge','skills/ValtheraEffects','combat/MobCombatSink','combat/PoiseManager','combat/NonPlayerCombatRegistry','listeners/PaperValthera','listeners/ValtheraGivers','world/valthera/ValtheraJournal','world/valthera/ValtheraJournal$Page','world/valthera/ValtheraLoot','world/valthera/ValtheraQuests','world/valthera/Valthera','database/DeathDurability']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/SolarProbe.java')]
for play in sorted(base.glob('play*')):
 log=(play/'paper.log').read_text(errors='replace')
 assert sha(play/'server/plugins/AshenRPG.jar')==out['jar']
 assert all(t in log for t in ['solar-finished','disabled cleanly','All dimensions are saved'])
 paths+=[play/'paper.log',play/'server/paper-1.21.4.jar',*sorted((play/'server/plugins').glob('*.jar'))]
 out[play.name]=[l for l in log.splitlines() if '[SolarProbe]' in l or 'attack-signal' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
assert 'solar-verified=7' in log and 'solar-failed' not in log
rows=re.findall(r'solar-lane=(\d+) x=(\S+) y=(\S+) peak=(\S+) landed=(\w+) contact=(\w+)',log)
assert len(rows)==7
for index,(n,x,y,peak,landed,contact) in enumerate(rows):
 assert index==int(n) and landed==contact==('true' if index==0 else 'false')
 if index==0: assert abs(float(x)-6.5)<.08 and abs(float(peak)-1.25)<.05 and abs(float(y)-74)<.1
 elif index<5: assert abs(float(x))<.05
 else: assert 0<float(x)<2.5
assert len(out['tests'])==13
paths.append(Path('review/m4/probe/BossHealthProbe.java'))
for name,total in [("focused",185),("regression",1616)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/solar-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
