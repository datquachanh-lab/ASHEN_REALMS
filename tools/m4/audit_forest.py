"""Check Sylvaris hunt probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_sylvaris_hunts')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1661,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraLayoutTest','TrainingGateTest','ValtheraPortalTest','ValtheraSylvarisTest','ValtheraJournalTest','ValtheraModelOwnershipTest','ValtheraProgressTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 assert z.read('config/mob_models.sha256')==Path('src/main/resources/config/mob_models.sha256').read_bytes()
 for k in ['world/valthera/ValtheraLayout','world/MobModels','world/MobModels$Entry','world/TowerPortal','world/valthera/Sylvaris','world/TowerPortal$Route','world/TowerPortal$Arch','listeners/TrainingGate','listeners/PaperCombat','character/CharacterManager','commands/AshenCommand','world/valthera/Valthera$Waystone','world/HuntingAtlas','world/HuntingAtlas$Floor','world/HuntingAtlas$Zone','world/HuntingAtlas$Territory','world/valthera/Valthera$Hunt','world/valthera/ValtheraLairs','world/valthera/ValtheraLairs$Viewer','world/valthera/Valthera$Lair','world/valthera/ValtheraHost','world/valthera/Valthera$Clearance','world/valthera/FlightCorridor','world/valthera/CrowDive','listeners/ValtheraAgent','listeners/GuardianArena','listeners/GuardianFight','listeners/PaperSkillScene','listeners/PaperSkills','world/valthera/SolarSeal','world/valthera/EclipseLeap','world/valthera/FallenGuardian','world/valthera/GuardianTrial','skills/CombatSkillBridge','skills/ValtheraEffects','combat/MobCombatSink','combat/PoiseManager','combat/NonPlayerCombatRegistry','listeners/PaperValthera','listeners/ValtheraGivers','world/valthera/ValtheraJournal','world/valthera/ValtheraJournal$Page','world/valthera/ValtheraLoot','world/valthera/ValtheraQuests','world/valthera/Valthera','database/DeathDurability']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
play=base/'play'
server=play/'server'
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/ForestProbe.java'),Path('review/m4/probe/BossHealthProbe.java'),
 server/'paper-1.21.4.jar',*sorted((server/'plugins').glob('*.jar')),server/'floor_01_valthera/level.dat',Path('review/m4/map-paper.json')]
assert sha(server/'plugins/AshenRPG.jar')==out['jar']
paths.append(server/'plugins/AshenRPG/config.yml')
for name in ['paper']:
 p=play/(name+'.log')
 paths.append(p)
 log=p.read_text(errors='replace')
 import sqlite3,uuid
 owner=(base.parent/'m4_sylvaris_gate/gate-input/owner.txt').read_text().strip()
 for marker in ['forest-finished','disabled cleanly','All dimensions are saved','schema v4','forest-verified','Verified tower models: 46']:
  assert marker in log,marker
 assert 'forest-failed' not in log
 assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
 out[name]=[l for l in log.splitlines() if '[ForestProbe]' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
 import yaml
 zones=yaml.safe_load(Path('src/main/resources/config/hunting_atlas.yml').read_text(encoding='utf8'))['world_02']['zones']
 rows=re.findall(r'forest-mob=(\d+) id=([a-f0-9-]+) xyz=([^ ]+) species=(\w+) level=(\d+)',log)
 count={int(k):int(v) for k,v in re.findall(r'forest-area=(\d+) count=(\d+)',log)}
 assert count=={n:6 if n<6 else 0 for n in range(12)},count
 assert len({row[1] for row in rows})==len(rows)==36
 for n,z in enumerate(zones):
  group=[r for r in rows if int(r[0])==n]
  assert len(group)==6 and all(r[3] in z['normal']+[z['elite']] for r in group)
 out['counts']={str(k):v for k,v in count.items()}
 out['elites']=sum(zones[int(r[0])]['elite']==r[3] for r in rows)
def snap(p):
 paths.append(p)
 assert not list(p.parent.glob(p.name+'-*'))
 with sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as c:
  assert c.execute('pragma integrity_check').fetchone()==('ok',)
  return {k:sorted(c.execute('select * from '+k),key=str) for k, in c.execute("select name from sqlite_master where type='table'")}
a=snap(base.parent/'m4_sylvaris_gate/gate-input/fixture.db')
b=snap(server/'plugins/AshenRPG/ashen_realms.db')
assert a.keys()==b.keys() and all(a[k]==b[k] for k in a if k not in ('players','material_balances','item_tx_ledger'))
assert set(a['item_tx_ledger'])<set(b['item_tx_ledger'])
tx,=set(b['item_tx_ledger'])-set(a['item_tx_ledger'])
assert tx[1]==owner and tx[8]==1 and tx[5]=='DELIVERED' and tx[0] in log
pay=json.loads(tx[3])
assert pay['kill']['mob']=='sylvaris_antler_alpha' and pay['kill']['owner']==owner and pay['kill']['generation']==1
assert set(pay['materials'])<={'mat_floor_03','mat_floor_04','stone_t2'}
out['synthetic_settlement']=pay
def balances(rows):
 with sqlite3.connect(rows.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as c:
  return dict(c.execute('select material_id,quantity from material_balances where owner_uuid=? and owner_generation_id=1',(owner,)))
wallet=balances(base.parent/'m4_sylvaris_gate/gate-input/fixture.db')
for k,v in pay['materials'].items(): wallet[k]=wallet.get(k,0)+v
assert wallet==balances(server/'plugins/AshenRPG/ashen_realms.db')
x,=[r for r in a['players'] if r[0]==owner]
y,=[r for r in b['players'] if r[0]==owner]
assert y[7]-x[7]==pay['gold'] and y[4]==x[4] and y[5]-x[5]==pay['xp']
assert {'sylvarisSettlementNeedsProofAndSurvivesReplay','allZonesHaveLocalSkillsLevelsAndSharedCap','rewardsNeverLeakOtherFloors'}.issubset(out['tests'])
for name,total in [("focused",233),("regression",1661)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/forest-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
