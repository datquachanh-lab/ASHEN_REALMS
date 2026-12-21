"""Check Valthera Guardian probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_valthera_guardian2')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1611,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraJournalTest','ValtheraGuardianTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 for k in ['listeners/GuardianArena','listeners/GuardianFight','listeners/PaperSkillScene','listeners/PaperSkills','world/valthera/FallenGuardian','world/valthera/GuardianTrial','skills/CombatSkillBridge','skills/ValtheraEffects','combat/MobCombatSink','combat/PoiseManager','combat/NonPlayerCombatRegistry','listeners/PaperValthera','listeners/ValtheraGivers','world/valthera/ValtheraJournal','world/valthera/ValtheraJournal$Page','world/valthera/ValtheraLoot','world/valthera/ValtheraQuests','world/valthera/Valthera','database/DeathDurability']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/GuardianProbe.java')]
for play in sorted(base.glob('play*')):
 log=(play/'paper.log').read_text(errors='replace')
 assert sha(play/'server/plugins/AshenRPG.jar')==out['jar']
 assert all(t in log for t in ['guardian-finished','disabled cleanly','All dimensions are saved'])
 paths+=[play/'paper.log',play/'server/paper-1.21.4.jar',*sorted((play/'server/plugins').glob('*.jar'))]
 out[play.name]=[l for l in log.splitlines() if '[GuardianProbe]' in l or 'attack-signal' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
assert 'guardian-verified=5 adds=2' in log and 'guardian-failed' not in log
rows=re.findall(r'guardian-size=(\d+) hp=(\d+) after=(\d+) body=(\S+) id=(\S+)',log)
assert len(rows)==5 and len(set(r[-1] for r in rows))==5
for index,(n,h,a,b,id) in enumerate(rows):
 assert int(n)==index+1 and int(h)==5320+3458*index and int(a)==int(h)-290
 assert abs(float(b)-1024*int(a)/int(h))<.0001
clips=re.findall(r'attack-signal '+rows[-1][-1]+r' accepted=true clip=(\S+)',log)
assert len(clips)==8 and set(clips)==set('p1_solaris_combo p1_aegis_fortress_slam p1_aegis_counter_thrust p2_solar_heart_awakening p2_sovereign_sun_cyclone p2_radiant_pillars p3_judgment_of_valthera p3_eclipse_breaker_combo'.split())
assert len(out['tests'])==15
paths.append(Path('.runtime_sandbox/m4_valthera_guardian/focused.log'))
paths.append(Path('review/m4/probe/BossHealthProbe.java'))
for name,total in [("focused",180),("regression",1611)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/guardian-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
