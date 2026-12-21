"""Check Summit hunt probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_summit2')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1684,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraLayoutTest','TrainingGateTest','ValtheraPortalTest','ValtheraSummitTest','ValtheraJournalTest','ValtheraModelOwnershipTest','ValtheraProgressTest')) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
base=base/'play'
jar=base/'server/plugins/AshenRPG.jar'
assert sha(jar)==out['jar']
with zipfile.ZipFile(jar) as z:
 for name in ('world_05_hunts.json','world_06_hunts.json','world_07_hunts.json','frontier_moves.json','items.yml','mob_models.sha256','hunting_atlas.yml'):
  assert z.read('config/'+name)==Path('src/main/resources/config',name).read_bytes()
log=base/'paper.log'
s=log.read_text(errors='replace')
for marker in ("summit-verified","summit-finished","All dimensions are saved","disabled cleanly","Verified tower models: 161","schema v4"):
    assert marker in s,marker
assert "summit-failed" not in s
assert not [line for line in s.splitlines() if " ERROR]" in line and "yggdrasil" not in line]

import sqlite3
assert 'Tests run: 1684, Failures: 0, Errors: 0, Skipped: 0' in (base.parent/'regression.log').read_text(errors='replace')
assert 'sevenSealsOnOneGenerationNeverCreateAnEighthFloor' in out['tests']
paths=[jar,log,Path('review/m4/probe/SummitProbe.java'),base/'server/plugins/SummitProbe.jar',base/'server/paper-1.21.4.jar',base.parent/'focused.log',base.parent/'regression.log']
assert 'Tests run: 256, Failures: 0, Errors: 0, Skipped: 0' in paths[-2].read_text(errors='replace')
server=base/'server'
base=base.parent
paths.extend([Path('review/m4/probe/SummitFixture.java'),base/'fixture.log',server/'plugins/ValtheraVisuals.jar',server/'plugins/AshenRPG/config.yml'])
owner=(server/'owner.txt').read_text().strip()
import yaml
atlas=yaml.safe_load(Path('src/main/resources/config/hunting_atlas.yml').read_text('utf8'))
roster=json.loads(Path('src/main/resources/config/tower_mobs.json').read_text('utf8'))
hosts=re.findall(r'summit-host=(\d)/(\d+) uuid=([a-f0-9-]+) model=(\w+) level=(\d+)',s)
assert len(hosts)==len(set(h[2] for h in hosts))==4320
sites=re.findall(r'summit-landing=(\w+) y=(\d+) uuid=([a-f0-9-]+)',s)
assert len(sites)==len(set(t[2] for t in sites))==4 and sites[0][:2]==('world_nexus','100')
groups=[]
for n,name in enumerate(['noctharis','draconis','aetherion'],5):
 f=atlas['world_0'+str(n)]
 assert sites[n-4][:2]==('floor_0'+str(n)+'_'+name,str(f['center'][1]))
 config=json.loads(Path('src/main/resources/config/world_0'+str(n)+'_hunts.json').read_text('utf8'))
 for npc in config['npcs']:
  assert len([l for l in s.splitlines() if 'summit-npc='+npc['id']+' ' in l and l.endswith('xyz='+','.join(map(str,npc['pos'])))])==1
 assert f'summit-proof={n} owner={owner} gen=1 reads=2' in s
 for i,z in enumerate(f['zones']):
  group=[(int(batch),k,int(level)) for floor,batch,_,k,level in hosts if int(floor)==n and int(batch)//40==i]
  assert len(group)==240 and len(set(b for b,k,l in group))==40
  assert all(roster[k]['floor']==n and (k in z['normal'] or k==z['elite'])
      and roster[k]['minLevel']<=level<=roster[k]['maxLevel'] for b,k,level in group)
  groups.append(dict(floor=n,zone=z['name'],count=len(group),elite=sum(k==z['elite'] for b,k,_ in group),models=sorted(set(k for b,k,_ in group))))
out['groups']=groups
out['observations']=[l for l in s.splitlines() if any('summit-'+tag in l for tag in ('verified','npc','landing','proof'))]
out['scope']='Paper flat worlds, synthetic viewer positions, temporary NPC supports, synthetic kills via settlement, no client or live teleport.'
def snap(p):
 paths.append(p)
 assert not list(p.parent.glob(p.name+'-*'))
 with sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as c:
  assert c.execute('pragma integrity_check').fetchone()==('ok',)
  return {k:sorted(c.execute('select * from '+k),key=str) for k, in c.execute("select name from sqlite_master where type='table'")}
a=snap(base/'gate-input/fixture.db')
b=snap(server/'plugins/AshenRPG/ashen_realms.db')
assert a.keys()==b.keys() and all(a[k]==b[k] for k in a if k not in ('players','material_balances','item_tx_ledger'))
assert set(a['item_tx_ledger'])<set(b['item_tx_ledger'])

new=set(b['item_tx_ledger'])-set(a['item_tx_ledger'])
assert len(new)==3
for row in new:
 assert row[1]==owner and row[8]==1 and row[5]=='DELIVERED' and row[9] is None
 assert hashlib.sha256(row[3].encode()).hexdigest()==row[4]
pay=[json.loads(r[3]) for r in new if r[2]=='VALTHERA_MATERIALS_V1']
assert len(pay)==3 and {roster[r['kill']['mob']]['floor'] for r in pay}=={5,6,7}
for row in new:
 data=json.loads(row[3])
 kill=data['kill']
 assert kill['owner']==owner and kill['generation']==1 and kill['playerLevel']==50
 mob=roster[kill['mob']]
 assert mob['tier']=='MINI_BOSS' and mob['maxLevel']==kill['level']
 n=mob['floor']
 assert f'summit-proof={n} owner={owner} gen=1 reads=2 receipt={row[0]}' in s
 assert set(data['materials'])<={f'mat_floor_{2*n-1:02d}',f'mat_floor_{2*n:02d}',f'stone_t{min(n,6)}'}
out['drops']=pay
out['receipts']=sorted(r[0] for r in new)
def balances(rows):
 with sqlite3.connect(rows.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as c:
  return dict(c.execute('select material_id,quantity from material_balances where owner_uuid=? and owner_generation_id=1',(owner,)))
wallet=balances(base/'gate-input/fixture.db')
for receipt in pay:
 for k,v in receipt['materials'].items():wallet[k]=wallet.get(k,0)+v

assert wallet==balances(server/'plugins/AshenRPG/ashen_realms.db')
x,=[r for r in a['players'] if r[0]==owner]
y,=[r for r in b['players'] if r[0]==owner]
assert y[7]-x[7]==sum(r['gold'] for r in pay)
assert all(r['xp']==0 for r in pay)
with sqlite3.connect((base/'gate-input/fixture.db').resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as db:
 assert db.execute('select level,xp from players where uuid=?',(owner,)).fetchone()==(50,0)
 floors,seals=db.execute('select unlocked_floors,obtained_seals from player_floors where uuid=?',(owner,)).fetchone()
 assert json.loads(floors)==list(range(1,8)) and set(json.loads(seals))=={f'floor_0{i}_seal' for i in range(1,8)}
out['prior_rejected_fixture']={'reason':'level 50 with nonzero XP','hashes':{str(p):sha(p) for p in [base.parent/'m4_summit/play/paper.log',base.parent/'m4_summit/gate-input/fixture.db']}}
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],out['observations'])
file=Path('review/m4/summit-paper.json')
if file.exists():assert json.loads(file.read_text(encoding='utf8'))==out
else:file.write_text(json.dumps(out,indent=2),encoding='utf8')
