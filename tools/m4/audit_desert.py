"""Check Drakgor hunt probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_desert')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1681,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraLayoutTest','TrainingGateTest','ValtheraPortalTest','ValtheraDrakgorTest','ValtheraJournalTest','ValtheraModelOwnershipTest','ValtheraProgressTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
base=base/'play'
jar=base/'server/plugins/AshenRPG.jar'
assert sha(jar)==out['jar']
with zipfile.ZipFile(jar) as z:
 for name in ('world_04_hunts.json','frontier_moves.json','items.yml','mob_models.sha256','hunting_atlas.yml'):
  assert z.read('config/'+name)==Path('src/main/resources/config',name).read_bytes()
log=base/'paper.log'
s=log.read_text(errors='replace')
for marker in ("desert-verified","desert-finished","All dimensions are saved","disabled cleanly","Verified tower models: 92","schema v4"):
    assert marker in s,marker
assert "desert-failed" not in s
assert not [line for line in s.splitlines() if " ERROR]" in line and "yggdrasil" not in line]

import sqlite3
assert 'desertDropsAndQuestRequireThreeVerifiedPassages' in out['tests']
paths=[jar,log,Path('review/m4/probe/DesertProbe.java'),base/'server/plugins/DesertProbe.jar',base/'server/paper-1.21.4.jar',base.parent/'focused.log',base.parent/'regression.log']
assert 'Tests run: 253, Failures: 0, Errors: 0, Skipped: 0' in paths[-2].read_text(errors='replace')
server=base/'server'
base=base.parent
owner=(server/'owner.txt').read_text().strip()
assert f'desert-verified={owner} gen=1 hunt=14' in s
for role,pos in zip(('quest','blacksmith','gatekeeper'),('-32,66,-18','32,66,-18','0,66,92')):
    assert len([l for l in s.splitlines() if 'desert-npc=npc_world_04_'+role+' ' in l and l.endswith('xyz='+pos)])==1
import yaml
atlas=yaml.safe_load(Path('src/main/resources/config/hunting_atlas.yml').read_text('utf8'))['world_04']
roster=json.loads(Path('src/main/resources/config/tower_mobs.json').read_text('utf8'))
hosts=re.findall(r'desert-host=(\d+) uuid=([a-f0-9-]+) model=(\w+) level=(\d+)',s)
assert len(hosts)==len(set(h[1] for h in hosts))==1440
assert set(int(h[0]) for h in hosts)==set(range(240))
groups=[]
for i,z in enumerate(atlas['zones']):
 group=[(k,int(level)) for n,_,k,level in hosts if int(n)//40==i]
 assert len(group)==240 and all(k.startswith('drakgor_') and (k in z['normal'] or k==z['elite'])
     and roster[k]['minLevel']<=level<=roster[k]['maxLevel'] for k,level in group)
 groups.append(dict(zone=z['name'],count=len(group),elite=sum(k==z['elite'] for k,_ in group),models=sorted(set(k for k,_ in group))))
out['groups']=groups
out['observations']=[l for l in s.splitlines() if 'desert-verified' in l or 'desert-npc' in l]
out['scope']='Paper NPC refresh with synthetic positions on flat terrain, synthetic kills via settlement, no client'
def snap(p):
 paths.append(p)
 assert not list(p.parent.glob(p.name+'-*'))
 with sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as c:
  assert c.execute('pragma integrity_check').fetchone()==('ok',)
  return {k:sorted(c.execute('select * from '+k),key=str) for k, in c.execute("select name from sqlite_master where type='table'")}
a=snap(base.parent/'m4_sunfang_gate/gate-input/fixture.db')
b=snap(server/'plugins/AshenRPG/ashen_realms.db')
assert a.keys()==b.keys() and all(a[k]==b[k] for k in a if k not in ('players','material_balances','item_tx_ledger'))
assert set(a['item_tx_ledger'])<set(b['item_tx_ledger'])

new=set(b['item_tx_ledger'])-set(a['item_tx_ledger'])
assert len(new)==31
for row in new:
 assert row[1]==owner and row[8]==1 and row[5]=='DELIVERED' and row[9] is None
 assert hashlib.sha256(row[3].encode()).hexdigest()==row[4]
pages={r[10].split('VALTHERA_QUEST_V1/'+owner+'/1/world_04/')[1]:json.loads(r[3]) for r in new if r[2]=='VALTHERA_QUEST_V1'}
assert len(pages)==16
assert pages['step/1']['quest']=='q_world_04_01' and pages['step/1']['gold']==600
pay=[json.loads(r[3]) for r in new if r[2]=='VALTHERA_MATERIALS_V1']
assert len(pay)==15 and len({r['kill']['encounter'] for r in pay})==15
assert sum(r['kill']['mob']=='drakgor_bone_vulture' and r['kill'] in pages.values() for r in pay)==14
mini,=[r for r in pay if r['kill']['mob']=='drakgor_bone_leviathan']
assert set(mini['materials'])=={'mat_floor_07','mat_floor_08','stone_t4'}
assert pages['step/2']['quest']=='q_world_04_02' and pages['step/2']['gold']==1200
assert all(pages['hunt/'+str(i)] in [r['kill'] for r in pay] for i in range(1,15))
out['receipts']=sorted(r[0] for r in new)
def balances(rows):
 with sqlite3.connect(rows.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as c:
  return dict(c.execute('select material_id,quantity from material_balances where owner_uuid=? and owner_generation_id=1',(owner,)))
wallet=balances(base.parent/'m4_sunfang_gate/gate-input/fixture.db')
for receipt in pay:
 for k,v in receipt['materials'].items():wallet[k]=wallet.get(k,0)+v
wallet['stone_t4']=wallet.get('stone_t4',0)+2
assert wallet==balances(server/'plugins/AshenRPG/ashen_realms.db')
x,=[r for r in a['players'] if r[0]==owner]
y,=[r for r in b['players'] if r[0]==owner]
assert y[7]-x[7]==1800+sum(r['gold'] for r in pay)
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],out['observations'])
file=Path('review/m4/desert-paper.json')
if file.exists():assert json.loads(file.read_text(encoding='utf8'))==out
else:file.write_text(json.dumps(out,indent=2),encoding='utf8')
