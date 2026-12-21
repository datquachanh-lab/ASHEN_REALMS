"""Check Valthera dialogue routing probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_valthera_talk2')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1633,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraDialogueTest',)) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 for k in ['world/valthera/ValtheraLairs','world/valthera/ValtheraLairs$Viewer','world/valthera/Valthera$Lair','world/valthera/ValtheraHost','world/valthera/Valthera$Clearance','world/valthera/FlightCorridor','world/valthera/CrowDive','listeners/ValtheraAgent','listeners/GuardianArena','listeners/GuardianFight','listeners/PaperSkillScene','listeners/PaperSkills','world/valthera/SolarSeal','world/valthera/EclipseLeap','world/valthera/FallenGuardian','world/valthera/GuardianTrial','skills/CombatSkillBridge','skills/ValtheraEffects','combat/MobCombatSink','combat/PoiseManager','combat/NonPlayerCombatRegistry','listeners/PaperValthera','listeners/ValtheraGivers','world/valthera/ValtheraJournal','world/valthera/ValtheraJournal$Page','world/valthera/ValtheraLoot','world/valthera/ValtheraQuests','world/valthera/Valthera','database/DeathDurability']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
play=base/'play'
server=play/'server'
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/TalkProbe.java'),Path('review/m4/probe/BossHealthProbe.java'),
 server/'paper-1.21.4.jar',*sorted((server/'plugins').glob('*.jar')),server/'floor_01_valthera/level.dat',Path('review/m4/map-paper.json')]
assert sha(server/'plugins/AshenRPG.jar')==out['jar']
for name in ['paper']:
 p=play/(name+'.log')
 paths.append(p)
 log=p.read_text(errors='replace')
 for marker in ['talk-finished','disabled cleanly','All dimensions are saved','schema v4']:
  assert marker in log
 assert 'talk-failed' not in log
 assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
 out[name]=[l for l in log.splitlines() if '[TalkProbe]' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
 assert 'talk-events=18 admissions=3 retired=3' in log
 npc=re.findall(r'talk-npc=npc_world_01_([a-z]+) id=([a-f0-9-]+)',log)
 assert len(npc)==len(set(v for _,v in npc))==3
 assert {k for k,_ in npc}=={'quest','gatekeeper','blacksmith'}
assert len(out['tests'])==2
from survey_routes import Tile
world=server/'floor_01_valthera'
tile=Tile(world,45,70,116)
route=tile.route((95,66,175),{'hunt':(-10,66,10)})['hunt']
assert route and len(route)==271
out['walk']={'steps':len(route)-1,'sample':route[::15]}
paths.extend([Path('tools/m4/survey_routes.py'),*sorted((world/'region').glob('*.mca'))])
for name,total in [("focused",202),("regression",1633)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/talk-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
