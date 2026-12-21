"""Check Valthera map probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_valthera_map2')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1627,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraClearanceTest','ValtheraTest','ValtheraCrowTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 for k in ['world/valthera/ValtheraHost','world/valthera/Valthera$Clearance','world/valthera/FlightCorridor','world/valthera/CrowDive','listeners/ValtheraAgent','listeners/GuardianArena','listeners/GuardianFight','listeners/PaperSkillScene','listeners/PaperSkills','world/valthera/SolarSeal','world/valthera/EclipseLeap','world/valthera/FallenGuardian','world/valthera/GuardianTrial','skills/CombatSkillBridge','skills/ValtheraEffects','combat/MobCombatSink','combat/PoiseManager','combat/NonPlayerCombatRegistry','listeners/PaperValthera','listeners/ValtheraGivers','world/valthera/ValtheraJournal','world/valthera/ValtheraJournal$Page','world/valthera/ValtheraLoot','world/valthera/ValtheraQuests','world/valthera/Valthera','database/DeathDurability']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
from survey_routes import measure
paths=[Path("review/m4/probe/MapProbe.java"),Path("review/m4/DAWNWATCH.png"),base/"focused.log",base/"regression.log",
       base.parent/"m4_valthera_map/focused.log",*map(Path,["tools/m4/survey_routes.py","tools/m4/stage_dawnwatch.py","tools/m4/draw_survey.py"])]
for name,version,n,blocks in [('play','survey',64,4688),('play2','survey2',70,4770)]:
 play=base/name
 log=(play/'paper.log').read_text(errors='replace')
 assert sha(play/'server/plugins/AshenRPG.jar')==out['jar']
 assert all(t in log for t in ['survey-verified=8','survey-finished','disabled cleanly','All dimensions are saved'])
 assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
 assert re.findall('Running function ashen_survey:site_([0-9]+)',log)==[f"{i:03d}" for i in range(n)]
 world=play/'server/floor_01_valthera'
 pack=world/'datapacks/survey'
 files=sorted(pack.rglob("*.mcfunction"))
 assert len(files)==n and sum(len(p.read_text().splitlines()) for p in files)==blocks
 assert all(sha(p)==sha(base/version/p.relative_to(pack)) for p in files)
 paths+=[play/'paper.log',play/'server/paper-1.21.4.jar',*sorted((play/'server/plugins').glob('*.jar')),
         *sorted((world/'region').glob('*.mca')),pack/'sources.json',pack/'plan.txt',pack/'lairs.txt']
 routes=measure(play)
 steps={k:len(v)-1 if v else None for label,(_,group) in routes.items() for k,v in group.items() if not label.startswith("road")}
 out[name]=dict(functions=n,commands=blocks,steps=steps,log=[l for l in log.splitlines() if '[MapProbe]' in l or ' ERROR]' in l or 'All dimensions are saved' in l])
 if name=='play':
  assert steps['guardian'] is None
 else:
  assert all(steps.values())
  segments=[routes['city'][1]['south']]+[routes['road'+str(i)][1]['next'] for i in range(6)]+[routes['sanctum'][1]['guardian']]
  assert all(a[-1]==b[0] for a,b in zip(segments,segments[1:]))
  out['route']=[[a[0],a[-1],len(a)-1] for a in segments]
  assert sum(len(a)-1 for a in segments)==695
  out['geometry']=hashlib.sha256(''.join(sha(p) for p in files).encode()).hexdigest()
paths.append(Path('review/m4/probe/BossHealthProbe.java'))
for name,total in [("focused",196),("regression",1627)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/map-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
