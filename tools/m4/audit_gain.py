"""Check Valthera Gain probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_valthera_gain')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1619,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraLootTest','ValtheraJournalTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 for k in ['listeners/GuardianArena','listeners/GuardianFight','listeners/PaperSkillScene','listeners/PaperSkills','character/CharacterManager','character/CharacterManager$EncounterGain','world/valthera/ValtheraLoot$Settlement','world/valthera/EclipseLeap','world/valthera/FallenGuardian','world/valthera/GuardianTrial','skills/CombatSkillBridge','skills/ValtheraEffects','combat/MobCombatSink','combat/PoiseManager','combat/NonPlayerCombatRegistry','listeners/PaperValthera','listeners/ValtheraGivers','world/valthera/ValtheraJournal','world/valthera/ValtheraJournal$Page','world/valthera/ValtheraLoot','world/valthera/ValtheraQuests','world/valthera/Valthera','database/DeathDurability']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/GainProbe.java')]
for play in sorted(base.glob('play*')):
 log=(play/'paper.log').read_text(errors='replace')
 assert sha(play/'server/plugins/AshenRPG.jar')==out['jar']
 assert all(t in log for t in ['gain-finished','disabled cleanly','All dimensions are saved'])
 paths+=[play/'paper.log',play/'server/paper-1.21.4.jar',*sorted((play/'server/plugins').glob('*.jar'))]
 out[play.name]=[l for l in log.splitlines() if '[GainProbe]' in l or 'attack-signal' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
assert 'gain-verified=23' in log and 'gain-failed' not in log
assert len(out['tests'])==14
import sqlite3, math
db=play/'server/plugins/AshenRPG/ashen_realms.db'
assert not Path(str(db)+'-wal').exists()
paths.append(db)
c=sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
assert c.execute("pragma quick_check").fetchone()==('ok',)
assert c.execute("select count(*) from players").fetchone()==(23,)
assert c.execute("select count(*) from item_tx_ledger").fetchone()==(23,)
out['rewards']={}
for tx,owner,payload in c.execute("select tx_id,owner_uuid,payload_json from item_tx_ledger where owner_generation_id=1 and state='DELIVERED'"):
 data=json.loads(payload)
 kill=data['kill']
 assert kill['owner']==owner and kill['generation']==1 and kill['mob'] not in out['rewards']
 assert "gain-row "+kill['mob']+" "+owner+" Result[receipt="+tx in log
 level,xp,gold=c.execute("select level,xp,gold from players where uuid=?",(owner,)).fetchone()
 assert data['xp']==xp+sum(math.floor(100*i**1.65+.5) for i in range(1,level)) and gold==data['gold']
 assert dict(c.execute("select material_id,quantity from material_balances where owner_uuid=? and owner_generation_id=1",(owner,)))==data['materials']
 out['rewards'][kill['mob']]=dict(tx=tx,**data)
assert len(out['rewards'])==23
c.close()
paths.append(Path('review/m4/probe/BossHealthProbe.java'))
for name,total in [("focused",188),("regression",1619)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/gain-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
