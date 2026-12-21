"""Check Valthera mixed hunting area probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_valthera_layout')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1647,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraLayoutTest','ValtheraDialogueTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 for k in ['world/valthera/ValtheraLayout','world/HuntingAtlas','world/HuntingAtlas$Floor','world/HuntingAtlas$Zone','world/HuntingAtlas$Territory','world/valthera/Valthera$Hunt','world/valthera/ValtheraLairs','world/valthera/ValtheraLairs$Viewer','world/valthera/Valthera$Lair','world/valthera/ValtheraHost','world/valthera/Valthera$Clearance','world/valthera/FlightCorridor','world/valthera/CrowDive','listeners/ValtheraAgent','listeners/GuardianArena','listeners/GuardianFight','listeners/PaperSkillScene','listeners/PaperSkills','world/valthera/SolarSeal','world/valthera/EclipseLeap','world/valthera/FallenGuardian','world/valthera/GuardianTrial','skills/CombatSkillBridge','skills/ValtheraEffects','combat/MobCombatSink','combat/PoiseManager','combat/NonPlayerCombatRegistry','listeners/PaperValthera','listeners/ValtheraGivers','world/valthera/ValtheraJournal','world/valthera/ValtheraJournal$Page','world/valthera/ValtheraLoot','world/valthera/ValtheraQuests','world/valthera/Valthera','database/DeathDurability']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
play=base/'play'
server=play/'server'
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/LayoutProbe.java'),Path('review/m4/probe/BossHealthProbe.java'),
 server/'paper-1.21.4.jar',*sorted((server/'plugins').glob('*.jar')),server/'floor_01_valthera/level.dat',Path('review/m4/map-paper.json')]
assert sha(server/'plugins/AshenRPG.jar')==out['jar']
example=Path("review/m4/probe/layout-example.yml")
actual=server/'plugins/AshenRPG/valthera-layout.yml'
assert actual.read_bytes()==example.read_bytes()
paths.extend([example,actual])
for name in ['paper']:
 p=play/(name+'.log')
 paths.append(p)
 log=p.read_text(errors='replace')
 for marker in ['layout-override=', 'layout-finished','disabled cleanly','All dimensions are saved','schema v4']:
  assert marker in log
 assert 'layout-failed' not in log
 assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
 out[name]=[l for l in log.splitlines() if '[LayoutProbe]' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
 assert 'layout-verified=6+4' in log
 counts={int(k):int(v) for k,v in re.findall(r'layout-area=([0-6]) count=(\d+)',log)}
 assert counts.pop(6)==0
 assert counts.keys()==set(range(6)) and all(1<=v<=6 for v in counts.values())
 import yaml
 cfg=yaml.safe_load(Path('src/main/resources/config/hunting_atlas.yml').read_text(encoding='utf8'))['world_01']
 rows=re.findall(r'layout-mob=(\d) id=([0-9a-f-]+) xyz=([^ ]+) species=([a-z_]+) level=(\d+)',log)
 bosses=re.findall(r'layout-boss=([a-z_]+) id=([0-9a-f-]+) radius=(\d+) shape=([a-z]+)',log)
 assert len(bosses)==4 and len(rows)==sum(counts.values())
 assert len(set(x[1] for x in rows+bosses))==len(rows)+4
 for k,qty in counts.items():
  z=cfg['zones'][k]
  group=[r for r in rows if int(r[0])==k]
  assert len(group)==qty and all(r[3] in z['normal']+[z['elite']] for r in group)
 assert {mob:dict(radius=int(rad),shape=shape) for mob,_,rad,shape in bosses}==cfg['territories']
 out['counts']={str(k):v for k,v in counts.items()}
 out['elites']=sum(r[3]==cfg['zones'][int(r[0])]['elite'] for r in rows)
 print(counts,out['elites'])
assert len(out['tests'])==6
for name,total in [("focused",216),("regression",1647)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/layout-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
