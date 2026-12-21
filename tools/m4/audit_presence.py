"""Check Valthera Dawnwatch safety and idle probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_valthera_presence')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1641,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraPresenceTest',)) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 for k in ['world/valthera/ValtheraPresence','world/valthera/Valthera$Hunt','world/valthera/ValtheraLairs','world/valthera/ValtheraLairs$Viewer','world/valthera/Valthera$Lair','world/valthera/ValtheraHost','world/valthera/Valthera$Clearance','world/valthera/FlightCorridor','world/valthera/CrowDive','listeners/ValtheraAgent','listeners/GuardianArena','listeners/GuardianFight','listeners/PaperSkillScene','listeners/PaperSkills','world/valthera/SolarSeal','world/valthera/EclipseLeap','world/valthera/FallenGuardian','world/valthera/GuardianTrial','skills/CombatSkillBridge','skills/ValtheraEffects','combat/MobCombatSink','combat/PoiseManager','combat/NonPlayerCombatRegistry','listeners/PaperValthera','listeners/ValtheraGivers','world/valthera/ValtheraJournal','world/valthera/ValtheraJournal$Page','world/valthera/ValtheraLoot','world/valthera/ValtheraQuests','world/valthera/Valthera','database/DeathDurability']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
play=base/'play'
server=play/'server'
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/PresenceProbe.java'),Path('review/m4/probe/BossHealthProbe.java'),
 server/'paper-1.21.4.jar',*sorted((server/'plugins').glob('*.jar')),server/'floor_01_valthera/level.dat',Path('review/m4/map-paper.json')]
assert sha(server/'plugins/AshenRPG.jar')==out['jar']
for name in ['paper']:
 p=play/(name+'.log')
 paths.append(p)
 log=p.read_text(errors='replace')
 for marker in ['presence-finished','disabled cleanly','All dimensions are saved','schema v4']:
  assert marker in log
 assert 'presence-failed' not in log
 assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
 out[name]=[l for l in log.splitlines() if '[PresenceProbe]' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
 for x,city,deny in [('-25.0','true','true'),('-25.01','false','true'),('-30.0','false','true'),('-30.01','false','false')]:
  assert 'presence-x='+x+' city='+city+' deny='+deny in log
 assert 'presence-alive=1799' in log
 first=int(re.search(r'presence-vacant=(\d+)',log)[1])
 last=int(re.search(r'presence-expired=(\d+) elapsed=1800',log)[1])
 assert last-first==1800
 assert float(re.search(r'presence-return=([-0-9.]+)',log)[1])<-35
 out['vacant']=first
 out['expired']=last
assert len(out['tests'])==4
for name,total in [("focused",210),("regression",1641)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/presence-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
