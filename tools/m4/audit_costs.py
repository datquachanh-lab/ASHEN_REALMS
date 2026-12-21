"""Reconcile immutable SQLite branches and the original Arsenal ledger."""
from arsenal_costs import *
import sqlite3,yaml
from contextlib import closing
from collections import Counter
cfg=base/'src/main/resources/config'
recipes={r['id']:r for r in yaml.safe_load((cfg/'recipes.yml').read_bytes())['recipes']}
config=yaml.safe_load((cfg/'enhancement.yml').read_bytes())
rules={r['from']:r for r in config['tier-upgrades']}
report=dict(scope='Level 50 synthetic, no XP event, custody and death requests simulated. SQLite V4 Core services.',jobs=[],hashes={})
assert sha(out/'ArsenalCosts.java')==sha(Path('review/m4/probe/ArsenalCosts.java'))
for file in [out/'ArsenalCosts.java',out/'costs.log',base/'target/AshenRPG.jar',Path('review/m4/arsenal.json')]:
    report['hashes'][file.as_posix()]=sha(file)
def read(p):
    assert not list(p.parent.glob('*.db-*'))
    report['hashes'][p.as_posix()]=sha(p)
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        assert c.execute('select count(*) from schema_migrations').fetchone()==(4,)
        assert c.execute('select * from character_generations').fetchall()==[(owner,1)]
        c.row_factory=sqlite3.Row
        [player]=c.execute('select * from players')
        assert player['uuid']==owner and player['level']==50
        wallet=Counter(dict(c.execute('select material_id,quantity from material_balances')))
        slots=dict(c.execute('select slot,instance_id from player_equipment'))
        items={r['instance_id']:dict(r) for r in c.execute('select * from item_instances')}
        assert all(i['owner_uuid']==owner and i['owner_generation_id']==1 and i['durability']==i['max_durability'] for i in items.values())
        history=[dict(r) for r in c.execute('select * from item_tx_ledger order by rowid')]
        return player['gold'],wallet,slots,items,history
def additions(old,new):
    assert old==new[:len(old)]
    for row in new[len(old):]:
        assert row['owner_uuid']==owner and row['owner_generation_id']==1 and row['state']=='DELIVERED' and row['delivery_attempt'] is None
        assert hashlib.sha256(row['payload_json'].encode()).hexdigest()==row['payload_hash']
        yield row,json.loads(row['payload_json'])
for job in data['jobs']:
    owner=job['owner']
    name=job['job']
    start,bag,_,old,baseRows=read(parent/'runs'/name/'fixture.db')
    gold,wallet,slots,items,history=read(out/name/'prepare/fixture.db')
    assert len(items)==9 and len(set(slots.values()))==len(slots)==7
    assert slots['WEAPON']==job['crafts'][0]['item']
    assert all(items[k]==v for k,v in old.items())
    cost=Counter()
    rev={}
    tiers={}
    for row,p in additions(baseRows,history):
        key=p['instanceId']
        group='armor' if items[key]['template_id'].startswith('armor_') else 'accessory'
        if row['action']=='CRAFT_T1':
            r=recipes[p['recipeId']]
            assert key not in rev and key not in old and r['template-id']==items[key]['template_id']
            rev[key]=0
            tiers[key]=1
            for m in ['material-a','material-b']:bag[r[m]['id']]-=r[m]['amount']
            cost[group+'Craft']+=r['gold-cost']
        else:
            assert row['action']=='TIER_UPGRADE' and key in rev and p['tierBefore']=='T'+str(tiers[key])
            r=rules[p['tierBefore']]
            rev[key]+=1
            tiers[key]+=int(p['succeeded'])
            assert p['revision']==rev[key] and p['tierAfter']=='T'+str(tiers[key])
            bag['stone_'+r['stone-tier'].lower()]-=r['stone-cost']
            cost[group+'Upgrade']+=r['gold-cost']
        assert min(bag.values())>=0
    assert len(rev)==6 and wallet==bag and start-gold==sum(cost.values())
    assert set(rev)==set(slots.values())-{slots['WEAPON']}
    assert all((items[k]['tier'],items[k]['revision'])==(tiers[k],rev[k]) for k in rev)
    detail=dict(job=name,start=start,spending=cost,beforeDamage=gold,attempts=sum(rev.values()),tiers={k:items[i]['tier'] for k,i in slots.items()},stones={k:v for k,v in wallet.items() if k.startswith('stone')})
    for mode in ['each','batch']:
        end,post,bound,final,rows=read(out/name/mode/'fixture.db')
        assert post==wallet and bound==slots and set(final)==set(items)
        hp={k:v['durability'] for k,v in items.items()}
        versions={k:v['revision'] for k,v in items.items()}
        links={}
        deaths=[]
        repairs=loss=fees=0
        for row,p in additions(history,rows):
            if 'children' in p:
                assert row['action']=='DEATH_DURABILITY_V1' and not links and p['deathId']==len(deaths)+1
                children=p['children']
                assert len(children)==7 and {v['instance'] for v in children}==set(slots.values())
                deaths.append(dict(id=p['deathId'],tx=row['tx_id'],hash=row['payload_hash']))
                links={v['tx']:(v['instance'],v['hash'],p['snapshotHash']) for v in children}
                continue
            k=p['instanceId']
            assert k in bound.values()
            if row['action']=='DEATH_DURABILITY_V1':
                assert links.pop(row['tx_id'])==(k,row['payload_hash'],p['snapshotHash'])
                assert p['owner']==owner and p['generation']==1 and p['deathId']==len(deaths)
                assert slots[p['slot']]==k and p['previousRevision']==versions[k] and p['previousDurability']==hp[k]
                hp[k]-=10
                loss+=10
                assert hp[k]==p['durability']
            else:
                assert row['action']=='EQUIP_REPAIR' and not links
                assert p['restored']==items[k]['max_durability']-hp[k]==(10 if mode=='each' else 30)
                assert p['goldCost']==config['repair']['base-gold-cost']+p['restored']*config['repair']['gold-per-durability']
                hp[k]+=p['restored']
                repairs+=1
                fees+=p['goldCost']
            versions[k]+=1
            assert versions[k]==p['revision']
        assert len(deaths)==3 and not links and loss==210 and repairs==(21 if mode=='each' else 7) and gold-end==fees
        for k,v in items.items():
            assert final[k]['durability']==hp[k] and final[k]['revision']==versions[k] and final[k]['tier']==v['tier']
            if k not in bound.values():assert final[k]==v
        detail[mode]=dict(remaining=end,repairs=repairs,gold=fees,loss=loss,deaths=deaths)
    report['jobs'].append(detail)
    print(name,dict(cost),detail['tiers'],detail['attempts'],detail['stones'])
save=Path('review/m4/arsenal-costs.json')
if save.exists():assert json.loads(save.read_bytes())==report
else:
    with save.open('x') as f:json.dump(report,f,indent=2)
