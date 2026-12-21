"""Check Mines hunt probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_mine_quests')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1674,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraLayoutTest','TrainingGateTest','ValtheraPortalTest','ValtheraMinesTest','ValtheraJournalTest','ValtheraModelOwnershipTest','ValtheraProgressTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
base=base/'play'
jar=base/'server/plugins/AshenRPG.jar'
assert sha(jar)==out['jar']
with zipfile.ZipFile(jar) as z:
 for name in ('khazrund_quests.yml','items.yml','mob_models.sha256','hunting_atlas.yml'):
  assert z.read('config/'+name)==Path('src/main/resources/config',name).read_bytes()
log=base/'paper.log'
s=log.read_text(errors='replace')
for marker in ("mquest-verified","mquest-finished","All dimensions are saved","disabled cleanly","Verified tower models: 69","schema v4"):
    assert marker in s,marker
assert "mquest-failed" not in s
assert not [line for line in s.splitlines() if " ERROR]" in line and "yggdrasil" not in line]

import sqlite3
assert 'miningJournalRequiresTierFourAndNativeKills' in out['tests']
paths=[jar,log,Path('review/m4/probe/MineQuestProbe.java'),base/'server/plugins/MineQuestProbe.jar',base/'server/paper-1.21.4.jar',base.parent/'focused.log',base.parent/'regression.log']
assert 'Tests run: 246, Failures: 0, Errors: 0, Skipped: 0' in paths[-2].read_text(errors='replace')
server=base/'server'
base=base.parent
owner=(server/'owner.txt').read_text().strip()
assert f'mquest-verified={owner} gen=1 mine=12' in s
for role,pos in zip(('quest','blacksmith','gatekeeper'),('-32,62,-18','32,62,-18','0,62,92')):
    assert len([l for l in s.splitlines() if 'mquest-npc=npc_world_03_'+role+' ' in l and l.endswith('xyz='+pos)])==1
out['observations']=[l for l in s.splitlines() if 'mquest-' in l]
out['scope']='Paper NPC refresh with synthetic positions on temporary stands, synthetic kills via settlement, no client'
def snap(p):
 paths.append(p)
 assert not list(p.parent.glob(p.name+'-*'))
 with sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as c:
  assert c.execute('pragma integrity_check').fetchone()==('ok',)
  return {k:sorted(c.execute('select * from '+k),key=str) for k, in c.execute("select name from sqlite_master where type='table'")}
a=snap(base.parent/'m4_ironhearth_gate/gate-input/fixture.db')
b=snap(server/'plugins/AshenRPG/ashen_realms.db')
assert a.keys()==b.keys() and all(a[k]==b[k] for k in a if k not in ('players','material_balances','item_tx_ledger'))
assert set(a['item_tx_ledger'])<set(b['item_tx_ledger'])

new=set(b['item_tx_ledger'])-set(a['item_tx_ledger'])
assert len(new)==25
for row in new:
 assert row[1]==owner and row[8]==1 and row[5]=='DELIVERED' and row[9] is None
 assert hashlib.sha256(row[3].encode()).hexdigest()==row[4]
pages={r[10].split('VALTHERA_QUEST_V1/'+owner+'/1/khazrund/')[1]:json.loads(r[3]) for r in new if r[2]=='VALTHERA_QUEST_V1'}
assert len(pages)==13
assert pages['step/1']['quest']=='q_world_03_01' and pages['step/1']['gold']==450
pay=[json.loads(r[3]) for r in new if r[2]=='VALTHERA_MATERIALS_V1']
assert len(pay)==12 and len({r['kill']['encounter'] for r in pay})==12
assert all(r['kill']['mob']=='khazdrumm_basalt_crab' and r['kill'] in pages.values() for r in pay)
assert all(pages['mine/'+str(i)] in [r['kill'] for r in pay] for i in range(1,13))
out['receipts']=sorted(r[0] for r in new)
def balances(rows):
 with sqlite3.connect(rows.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as c:
  return dict(c.execute('select material_id,quantity from material_balances where owner_uuid=? and owner_generation_id=1',(owner,)))
wallet=balances(base.parent/'m4_ironhearth_gate/gate-input/fixture.db')
for receipt in pay:
 for k,v in receipt['materials'].items():wallet[k]=wallet.get(k,0)+v
assert wallet==balances(server/'plugins/AshenRPG/ashen_realms.db')
x,=[r for r in a['players'] if r[0]==owner]
y,=[r for r in b['players'] if r[0]==owner]
assert y[7]-x[7]==450+sum(r['gold'] for r in pay)
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],out['observations'])
file=Path('review/m4/mine-quests-paper.json')
if file.exists():assert json.loads(file.read_text(encoding='utf8'))==out
else:file.write_text(json.dumps(out,indent=2),encoding='utf8')
