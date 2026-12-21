"""Check Valthera mini boss probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_valthera_lair')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1631,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraClearanceTest','ValtheraTest','ValtheraLairsTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 for k in ['world/valthera/ValtheraLairs','world/valthera/ValtheraLairs$Viewer','world/valthera/Valthera$Lair','world/valthera/ValtheraHost','world/valthera/Valthera$Clearance','world/valthera/FlightCorridor','world/valthera/CrowDive','listeners/ValtheraAgent','listeners/GuardianArena','listeners/GuardianFight','listeners/PaperSkillScene','listeners/PaperSkills','world/valthera/SolarSeal','world/valthera/EclipseLeap','world/valthera/FallenGuardian','world/valthera/GuardianTrial','skills/CombatSkillBridge','skills/ValtheraEffects','combat/MobCombatSink','combat/PoiseManager','combat/NonPlayerCombatRegistry','listeners/PaperValthera','listeners/ValtheraGivers','world/valthera/ValtheraJournal','world/valthera/ValtheraJournal$Page','world/valthera/ValtheraLoot','world/valthera/ValtheraQuests','world/valthera/Valthera','database/DeathDurability']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
play=base/'play'
server=play/'server'
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/LairProbe.java'),Path('review/m4/probe/BossHealthProbe.java'),
 server/'paper-1.21.4.jar',*sorted((server/'plugins').glob('*.jar')),server/'floor_01_valthera/level.dat',Path('review/m4/map-paper.json')]
assert sha(server/'plugins/AshenRPG.jar')==out['jar']
for name in ['paper','restart']:
 p=play/(name+'.log')
 paths.append(p)
 log=p.read_text(errors='replace')
 for marker in ['lair-finished','disabled cleanly','All dimensions are saved','schema v4']:
  assert marker in log
 assert 'lair-failed' not in log
 assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
 out[name]=[l for l in log.splitlines() if '[LairProbe]' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
 if name=='paper':
  start=int(re.search(r'lair-verified=4 tick=(\d+)',log)[1])
  mobs=re.findall(r'lair-host=([a-z_]+) id=([a-f0-9-]+) hp=(\d+) xyz=([-0-9,]+)',log)
  assert len(mobs)==len({x[1] for x in mobs})==4
  assert {k:(int(v),p) for k,_,v,p in mobs}=={
   'valthera_armored_warbear':(1750,'-283,72,-320'),
   'valthera_crimson_executioner':(1450,'338,72,-280'),
   'valthera_gilded_warhound':(1300,'-343,70,260'),
   'valthera_wardstone_colossus':(1940,'257,72,320')}
 else:
  assert 'lair-host=' not in log
  assert 0<int(re.search(r'lair-restart=4 locked tick=(\d+)',log)[1])-start<12000
assert len(out['tests'])==12
for name,total in [("focused",200),("regression",1631)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/lair-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
