"""Check Valthera Gain probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_valthera_gate')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1622,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraLootTest','ValtheraJournalTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 for k in ['world/valthera/ValtheraPassage','listeners/GuardianArena','listeners/GuardianFight','listeners/PaperSkillScene','listeners/PaperSkills','character/CharacterManager','character/CharacterManager$EncounterGain','world/valthera/ValtheraLoot$Settlement','world/valthera/EclipseLeap','world/valthera/FallenGuardian','world/valthera/GuardianTrial','skills/CombatSkillBridge','skills/ValtheraEffects','combat/MobCombatSink','combat/PoiseManager','combat/NonPlayerCombatRegistry','listeners/PaperValthera','listeners/ValtheraGivers','world/valthera/ValtheraJournal','world/valthera/ValtheraJournal$Page','world/valthera/ValtheraLoot','world/valthera/ValtheraQuests','world/valthera/Valthera','database/DeathDurability']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/GateProbe.java')]
for play in sorted(base.glob('play*')):
 log=(play/'paper.log').read_text(errors='replace')
 assert sha(play/'server/plugins/AshenRPG.jar')==out['jar']
 assert all(t in log for t in ['passage-finished','disabled cleanly','All dimensions are saved'])
 paths+=[play/'paper.log',play/'server/paper-1.21.4.jar',*sorted((play/'server/plugins').glob('*.jar'))]
 out[play.name]=[l for l in log.splitlines() if '[GateProbe]' in l or '[PassageProbe]' in l or 'attack-signal' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
assert any('upgrade REJECTED_VALIDATION' in line for line in out["play"])
assert 'passage-verified level=8 floor=1' in log and 'passage-failed' not in log
assert len(out['tests'])==17
import sqlite3,math
def read(path):
 assert not Path(str(path)+'-wal').exists()
 paths.append(path)
 c=sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
 assert c.execute("pragma quick_check").fetchone()==('ok',)
 return c
paths.extend([Path("review/m4/probe/PassageProbe.java"),Path("review/m4/probe/GateFixture.java"),base/'gate-input/owner.txt'])
owner=paths[-1].read_text()
a=read(base/'gate-input/fixture.db')
b=read(play/'server/plugins/AshenRPG/ashen_realms.db')
def ledger(c):
 return {r[0]:r for r in c.execute('select * from item_tx_ledger')}
old,new=ledger(a),ledger(b)
assert all(new.get(k)==v for k,v in old.items())
def row(c):
 return c.execute("select level,xp,current_floor,gold,unlocked_floors,obtained_seals from players join player_floors using(uuid) where uuid=?",(owner,)).fetchone()
before,after=row(a),row(b)
assert before[0]<8 and before[2]==1 and before[4:]==('[1]','[]')
assert after[0]==8 and after[2]==1 and after[4:]==('[1,2]','["floor_01_seal"]')
assert 'passage-early=6 owner='+owner in log
for t in ['item_instances','player_floors','players']:
 q='select * from '+t+('' if t=='item_instances' else ' where uuid<>?')
 args=() if t=='item_instances' else (owner,)
 assert sorted(a.execute(q,args))==sorted(b.execute(q,args))
claims=[]
pages={}
for tx,who,action,payload,gen,state,key in b.execute('select tx_id,owner_uuid,action,payload_json,owner_generation_id,state,request_key from item_tx_ledger'):
 if tx in old:continue
 assert who==owner and gen==1 and state=='DELIVERED'
 if action=='VALTHERA_MATERIALS_V1': claims.append(json.loads(payload))
 else:
  assert action=='VALTHERA_QUEST_V1' and key not in pages
  pages[key]=json.loads(payload)
prefix='VALTHERA_QUEST_V1/'+owner+'/1/'
assert set(pages)=={prefix+'guardian',prefix+'step/5'}
step=pages[prefix+'step/5']
assert set(step['proofs'])=={'solar_heart','floor_01_seal'} and step['gold']==750
assert [x['kill'] for x in claims if x['kill']['mob']=='valthera_fallen_guardian']==[pages[prefix+'guardian']['kill']]
assert after[3]==before[3]+sum(x['gold'] for x in claims)+750
assert after[1]+sum(math.floor(100*i**1.65+.5) for i in range(before[0],8))==before[1]+sum(x['xp'] for x in claims)
assert 'gold='+str(after[3])+' encounters='+str(len(claims)) in log
out['evidence']=dict(before=before,after=after,claims=len(claims),pages=pages,originalReceipts=len(old))
a.close()
b.close()
paths.append(Path('review/m4/probe/BossHealthProbe.java'))
for name,total in [("focused",191),("regression",1622)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/gate-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
