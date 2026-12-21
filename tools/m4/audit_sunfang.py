"""Check Nexus and Sunfang passage probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_sunfang_gate')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1678,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraLayoutTest','TrainingGateTest','ValtheraPortalTest','ValtheraJournalTest','ValtheraModelOwnershipTest','ValtheraProgressTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 assert z.read('config/mob_models.sha256')==Path('src/main/resources/config/mob_models.sha256').read_bytes()
 for k in ['world/valthera/ValtheraLayout','world/MobModels','world/MobModels$Entry','world/TowerPortal','world/TowerPortal$Route','world/TowerPortal$Arch','listeners/TrainingGate','listeners/PaperCombat','character/CharacterManager','commands/AshenCommand','world/valthera/Valthera$Waystone','world/HuntingAtlas','world/HuntingAtlas$Floor','world/HuntingAtlas$Zone','world/HuntingAtlas$Territory','world/valthera/Valthera$Hunt','world/valthera/ValtheraLairs','world/valthera/ValtheraLairs$Viewer','world/valthera/Valthera$Lair','world/valthera/ValtheraHost','world/valthera/Valthera$Clearance','world/valthera/FlightCorridor','world/valthera/CrowDive','listeners/ValtheraAgent','listeners/GuardianArena','listeners/GuardianFight','listeners/PaperSkillScene','listeners/PaperSkills','world/valthera/SolarSeal','world/valthera/EclipseLeap','world/valthera/FallenGuardian','world/valthera/GuardianTrial','skills/CombatSkillBridge','skills/ValtheraEffects','combat/MobCombatSink','combat/PoiseManager','combat/NonPlayerCombatRegistry','listeners/PaperValthera','listeners/ValtheraGivers','world/valthera/ValtheraJournal','world/valthera/ValtheraJournal$Page','world/valthera/ValtheraLoot','world/valthera/ValtheraQuests','world/valthera/Valthera','database/DeathDurability']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
play=base/'play'
server=play/'server'
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/SunfangProbe.java'),Path('review/m4/probe/BossHealthProbe.java'),
 server/'paper-1.21.4.jar',*sorted((server/'plugins').glob('*.jar')),server/'floor_01_valthera/level.dat',Path('review/m4/map-paper.json')]
assert sha(server/'plugins/AshenRPG.jar')==out['jar']
paths.append(server/'plugins/AshenRPG/config.yml')
for name in ['paper']:
 p=play/(name+'.log')
 paths.append(p)
 log=p.read_text(errors='replace')
 import sqlite3,uuid
 owner=(base/'gate-input/owner.txt').read_text().strip()
 for marker in ['sunfang-finished','disabled cleanly','All dimensions are saved','schema v4',f'sunfang-proof={owner} gen=1 level=23 reads=2']:
  assert marker in log,marker
 assert 'sunfang-failed' not in log
 assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
 out[name]=[l for l in log.splitlines() if '[SunfangProbe]' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
 ids=set()
 for world,y,z in [('world_nexus',100,44),('floor_04_drakgor',66,0)]:
  uid=server/world/'uid.dat'
  paths.append(uid)
  val=str(uuid.UUID(bytes=uid.read_bytes()))
  ids.add(val)
  assert f'sunfang-landing=Arch[world={world}, x=0, y={y}, z={z}] uuid={val}' in log
 assert len(ids)==2
def snap(p):
 paths.append(p)
 assert not list(p.parent.glob(p.name+'-*'))
 with sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as c:
  assert c.execute('pragma integrity_check').fetchone()==('ok',)
  return {k:sorted(c.execute('select * from '+k),key=str) for k, in c.execute("select name from sqlite_master where type='table'")}
a=snap(base/'gate-input/fixture.db')
b=snap(server/'plugins/AshenRPG/ashen_realms.db')
assert a.keys()==b.keys() and all(a[k]==b[k] for k in a if k!='players')
assert len(a['players'])==len(b['players'])
for x,y in zip(a['players'],b['players']):
 assert x==y or (x[0]==owner and x[:11]+x[12:]==y[:11]+y[12:] and y[11]>=x[11])
assert any(r[:3]==(owner,'[1,2,3,4]','["floor_01_seal","floor_02_seal","floor_03_seal"]') for r in b['player_floors'])
out['unchanged_except_player_updated_at']={k:len(v) for k,v in b.items()}
paths.extend([base/'gate-input/owner.txt',base/'fixture.log',Path('review/m4/probe/SunfangFixture.java')])
assert {'floorFlagsAloneCannotPassTheSylvarisGate','floorFlagsCannotReplaceProofs','routesAreDirectionalAndNoArrivalTriggersASecondJump','colossusVictoryStaysInKhazrundAndProjectsOnlyAfterLevel23','sunfangRequiresEveryPriorGateAndReservesAnExit','activeTowerUsesOnlyCanonicalNamesUnlessExplicitlyConfigured','profileFollowsWorldWithoutChangingGameplayOrGrantingAccess'}.issubset(out['tests'])
for name,total in [("focused",250),("regression",1678)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/sunfang-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
