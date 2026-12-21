"""Replay four complete, independent character ledgers without writing to the database."""
import json,hashlib,sqlite3,math,yaml
from collections import Counter
from pathlib import Path
from contextlib import closing
assert __debug__
base=Path('.runtime_sandbox/m4_townwalk09')
root=base/'first-forge-Arsenal01'
cfg=base/'src/main/resources/config'
files=[base/'target/AshenRPG.jar',root/'journey.log',root/'ClimbFixture.java',root/'ArsenalJourney.java',cfg/'recipes.yml',cfg/'enhancement.yml',cfg/'items.yml']
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(files[0])==json.loads(Path('review/m5/arrival01/stone-offline.json').read_bytes())['jar']
for file in files[2:4]:assert sha(file)==sha(Path('review/m4/probe')/file.name)
recipes={r['id']:r for r in yaml.safe_load(files[4].read_bytes())['recipes']}
rules={r['from']:r for r in yaml.safe_load(files[5].read_bytes())['tier-upgrades']}
materials={r['id']:r['floor'] for r in yaml.safe_load(files[6].read_bytes())['materials']}
logs=[l.split() for l in files[1].read_text(errors='replace').splitlines() if l.startswith('arsenal-')]
jobs=[]
instances=set()
owners=set()
for job in ['VANGUARD','ARCANIST','RANGER','WARDEN']:
    db=root/'runs'/job/'fixture.db'
    assert db.is_file() and not list(db.parent.glob('*.db-*'))
    files.append(db)
    with closing(sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        assert c.execute('select count(*) from schema_migrations').fetchone()==(4,)
        [(owner,gen)]=c.execute('select * from character_generations')
        assert gen==1 and owner not in owners
        owners.add(owner)
        c.row_factory=sqlite3.Row
        [player]=c.execute('select * from players')
        [travel]=c.execute('select * from player_floors')
        assert player['player_class']==job.lower() and player['uuid']==travel['uuid']==owner
        assert json.loads(travel['unlocked_floors'])==list(range(1,8))
        assert json.loads(travel['obtained_seals'])==[f'floor_{i:02}_seal' for i in range(1,8)]
        items={i['instance_id']:i for i in c.execute('select * from item_instances')}
        assert len(items)==3 and not instances.intersection(items)
        instances.update(items)
        wallet=Counter()
        for r in c.execute('select * from material_balances'):
            assert (r['owner_uuid'],r['owner_generation_id'])==(owner,1)
            wallet[r['material_id']]+=r['quantity']
        earned=spent=step=rev=xp=0
        tier=level=1
        bag=Counter()
        kills={}
        tx=set()
        crafts=[]
        floors=[]
        for row in c.execute('select * from item_tx_ledger order by rowid'):
            op=row['action']
            assert row['owner_uuid']==owner and row['owner_generation_id']==1 and row['state']=='DELIVERED' and row['delivery_attempt'] is None
            assert row['tx_id'] not in tx and hashlib.sha256(row['payload_json'].encode()).hexdigest()==row['payload_hash']
            tx.add(row['tx_id'])
            p=json.loads(row['payload_json'])
            if op=='VALTHERA_MATERIALS_V1':
                k=p['kill']
                assert k['encounter'] not in kills and k['owner']==owner and k['generation']==1 and k['playerLevel']==level
                kills[k['encounter']]=k
                earned+=p['gold'];bag.update(p['materials']);xp+=p['xp']
                while level<50 and xp>=(cost:=math.floor(100*level**1.65+.5)):
                    xp-=cost;level+=1
            elif op=='VALTHERA_QUEST_V1':
                if 'quest' not in p:
                    k=p.get('kill',p)
                    assert kills[k['encounter']]==k
                else:
                    f,s=divmod(step,5);f+=1;s+=1
                    assert p['quest']==f'q_world_{f:02}_{s:02}'
                    if s==3:assert tier>=min(f+1,7)
                    step+=1
                    earned+=p['gold'];bag.update(p['stones'])
                    if s==5:
                        count=len(kills)-sum(a['kills'] for a in floors)
                        assert ['arsenal-floor',job,owner,*map(str,[f,count,level,earned-spent,len(crafts),rev])] in logs
                        floors.append(dict(floor=f,kills=count,level=level,balance=earned-spent,tier=tier,revision=rev))
            elif op=='CRAFT_T1':
                r=recipes[p['recipeId']]
                i=items[p['instanceId']]
                assert p['recipeId']==row['request_key'] and i['owner_uuid']==owner and i['owner_generation_id']==1 and i['template_id']==r['template-id']
                assert p['tier']=='T1' and i['template_id'].startswith('wpn_'+job.lower()+'_')
                assert i['durability']==i['max_durability']
                if crafts:assert (i['tier'],i['revision'])==(1,0)
                spent+=r['gold-cost']
                consume={r[key]['id']:r[key]['amount'] for key in ['material-a','material-b']}
                bag.subtract(consume)
                unlock=max(materials[k] for k in consume)
                assert step==(unlock-1)*5+2
                [a]=[l for l in logs if l[0]=='arsenal-craft' and l[5]==row['tx_id']]
                assert a[1:7]==[owner,str(unlock),i['template_id'],p['instanceId'],row['tx_id'],str(r['gold-cost'])]
                crafts.append(dict(template=i['template_id'],item=p['instanceId'],tx=row['tx_id'],floor=unlock,materials=consume,gold=r['gold-cost'],extra=int(a[7])))
            else:
                assert op=='TIER_UPGRADE' and p['instanceId']==crafts[0]['item'] and row['request_key']==p['instanceId']+'/'+str(rev)
                assert p['tierBefore']=='T'+str(tier)
                r=rules[p['tierBefore']]
                spent+=r['gold-cost'];bag['stone_'+r['stone-tier'].lower()]-=r['stone-cost']
                tier+=int(p['succeeded']);rev+=1
                assert p['revision']==rev and p['tierAfter']=='T'+str(tier)
            assert earned>=spent and all(a>=0 for a in bag.values())
        assert len(crafts)==3 and {a['item'] for a in crafts}==set(items)
        assert step==35 and len(floors)==7 and wallet==bag and earned-spent==player['gold']
        assert (level,xp)==(player['level'],player['xp']) and level==50
        main=items[crafts[0]['item']]
        assert tier==7==main['tier'] and rev==main['revision']
        jobs.append(dict(job=job,owner=owner,generation=gen,crafts=crafts,kills=len(kills),transactions=len(tx),earned=earned,spent=spent,floors=floors))
        print(job,len(kills),len(tx),earned,spent,rev,[a['extra'] for a in crafts])
assert len({r['template'] for job in jobs for r in job['crafts']})==12 and len(logs)==40
report=dict(scope='Offline V4, four Human profiles with tutorial + class set. Synthetic encounters, boss wins and delivery acknowledgement.',jobs=jobs,hashes={str(p.as_posix()):sha(p) for p in files})
save=Path('review/m4/arsenal.json')
if save.exists():assert json.loads(save.read_bytes())==report
else:
    with save.open('x') as f:json.dump(report,f,indent=2)
