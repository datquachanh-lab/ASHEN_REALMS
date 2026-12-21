"""Check Tower models probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_tower_roster')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1656,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraLayoutTest','ValtheraBestiaryTest','TrainingGateTest','ValtheraPortalTest','ValtheraModelOwnershipTest','ValtheraProgressTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 assert z.read('config/mob_models.sha256')==Path('src/main/resources/config/mob_models.sha256').read_bytes()
 for k in ['world/valthera/ValtheraLayout','world/MobModels','world/MobModels$Entry','world/TowerBestiary','world/TowerBestiary$Source','world/TowerBestiary$Species','world/TowerPortal','world/TowerPortal$Arch','listeners/TrainingGate','listeners/PaperCombat','character/CharacterManager','commands/AshenCommand','world/valthera/Valthera$Waystone','world/HuntingAtlas','world/HuntingAtlas$Floor','world/HuntingAtlas$Zone','world/HuntingAtlas$Territory','world/valthera/Valthera$Hunt','world/valthera/ValtheraLairs','world/valthera/ValtheraLairs$Viewer','world/valthera/Valthera$Lair','world/valthera/ValtheraHost','world/valthera/Valthera$Clearance','world/valthera/FlightCorridor','world/valthera/CrowDive','listeners/ValtheraAgent','listeners/GuardianArena','listeners/GuardianFight','listeners/PaperSkillScene','listeners/PaperSkills','world/valthera/SolarSeal','world/valthera/EclipseLeap','world/valthera/FallenGuardian','world/valthera/GuardianTrial','skills/CombatSkillBridge','skills/ValtheraEffects','combat/MobCombatSink','combat/PoiseManager','combat/NonPlayerCombatRegistry','listeners/PaperValthera','listeners/ValtheraGivers','world/valthera/ValtheraJournal','world/valthera/ValtheraJournal$Page','world/valthera/ValtheraLoot','world/valthera/ValtheraQuests','world/valthera/Valthera','database/DeathDurability']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
play=base/'play'
server=play/'server'
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/TowerProbe.java'),Path('review/m4/probe/BossHealthProbe.java'),
 server/'paper-1.21.4.jar',*sorted((server/'plugins').glob('*.jar')),server/'floor_01_valthera/level.dat',Path('review/m4/map-paper.json')]
assert sha(server/'plugins/AshenRPG.jar')==out['jar']
paths.append(server/'plugins/AshenRPG/config.yml')
for name in ['paper']:
 p=play/(name+'.log')
 paths.append(p)
 log=p.read_text(errors='replace')
 for marker in ['Verified tower models: 161','tower-verified=161','tower-finished','disabled cleanly','All dimensions are saved','schema v4']:
  assert marker in log,marker
 assert 'tower-failed' not in log
 assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
 out[name]=[l for l in log.splitlines() if '[TowerProbe]' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
 worlds=['floor_01_valthera','floor_02_sylvaris','floor_03_khaz_drumm','floor_04_drakgor','floor_05_noctharis','floor_06_draconis','floor_07_aetherion']
 manifest=[r.split() for r in Path('src/main/resources/config/mob_models.sha256').read_text().splitlines()]
 expected={model:worlds[int(n)-1] for n,model,digest in manifest}
 rows=re.findall(r'tower-host=(\w+) ([a-f0-9-]{36}) (\w+) ([a-f0-9-]{36})',log)
 assert len(rows)==len(set(h for w,u,k,h in rows))==161 and {k:w for w,u,k,h in rows}==expected
 import uuid
 for w in worlds:
  uid=server/w/'uid.dat'
  paths.append(uid)
  assert {u for a,u,k,h in rows if a==w}=={str(uuid.UUID(bytes=uid.read_bytes()))}
 assert len({u for w,u,k,h in rows})==7
 denied=re.findall(r'tower-denied=(\w+) (\w+)',log)
 assert len(denied)==7 and {w for w,k in denied}==set(worlds) and all(expected[k]!=w for w,k in denied)
 bm=server/'plugins/BetterModel'
 for n,k,digest in manifest:assert sha(bm/'models'/(k+'.bbmodel'))==digest,k
 paths.extend([bm/'build.zip',Path('tools/m4/visuals/ValtheraVisuals.java')])
 with zipfile.ZipFile(bm/'build.zip') as z:
  assert z.testzip() is None
  names=set(z.namelist())
  assert len(names)==len(z.namelist())
  idx=z.read('bettermodel_modern/assets/bettermodel/items/bm_models.json').decode()
  json.loads(idx)
  parts={k:0 for k in expected}
  for name in names:
   if '/models/modern_item/' not in name or not name.endswith('.json'):continue
   stem=Path(name).stem
   matches=[k for k in expected if stem.startswith(k+'_')]
   assert len(matches)==1,name
   key=matches[0]
   assert '"bettermodel:modern_item/'+stem+'"' in idx,stem
   refs=set(json.loads(z.read(name))['textures'].values())
   assert refs and all(v.startswith('bettermodel:item/'+key+'_') and 'assets/bettermodel/textures/'+v.split(':')[1]+'.png' in names for v in refs),(name,refs)
   parts[key]+=1
  assert min(parts.values())>0
  out['model_parts']=parts
  print('linked model parts',sum(parts.values()))
 out['worlds']={w:sum(1 for a,u,k,h in rows if a==w) for w in worlds}
 print(out['worlds'])
for name,total in [("focused",228),("regression",1656)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/tower-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
