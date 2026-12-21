"""Reconcile the level cap finish with its immutable source and every appended transaction."""
from arsenal_finish import *
from collections import Counter
from contextlib import closing
import sqlite3,yaml,re
cfg=yaml.safe_load((base/'src/main/resources/config/enhancement.yml').read_bytes())
rules={r['from']:r for r in cfg['tier-upgrades']}
report=dict(parent=sha(Path('review/m4/arsenal-costs.json')),scope='Level 50 batch repair branch. Synthetic mob kills. No Paper.',jobs=[],hashes={})
for p in [*dest.glob('*.java'),dest/'finish.log']:
    report['hashes'][p.as_posix()]=sha(p)
log=(dest/'finish.log').read_text(errors='replace')
def load(p):
    assert not list(p.parent.glob('*.db-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        assert c.execute('select * from character_generations').fetchall()==[(owner,1)]
        assert c.execute('select count(*) from schema_migrations').fetchone()==(4,)
        c.row_factory=sqlite3.Row
        [player]=c.execute('select * from players')
        assert player['uuid']==owner and player['level']==50
        return (player['gold'],Counter(dict(c.execute('select material_id,quantity from material_balances'))),
            dict(c.execute('select slot,instance_id from player_equipment')),
            {r['instance_id']:dict(r) for r in c.execute('select * from item_instances')},
            [dict(r) for r in c.execute('select * from item_tx_ledger order by rowid')])
for j in data['jobs']:
    owner=j['owner']
    name=j['job']
    start,bag,slots,items,old=load(previous/name/'batch/fixture.db')
    db=dest/name/'fixture.db'
    report['hashes'][db.as_posix()]=sha(db)
    gold,actual,bound,final,rows=load(db)
    assert rows[:len(old)]==old and slots==bound and set(items)==set(final)
    assert len(slots)==7 and len(items)==9
    income=fees=upgrades=fusions=attempts=0
    kills=set()
    stones=Counter()
    for r in rows[len(old):]:
        assert r['owner_uuid']==owner and r['owner_generation_id']==1 and r['state']=='DELIVERED' and r['delivery_attempt'] is None
        assert hashlib.sha256(r['payload_json'].encode()).hexdigest()==r['payload_hash']
        p=json.loads(r['payload_json'])
        if r['action']=='VALTHERA_MATERIALS_V1':
            k=p['kill']
            assert k['playerLevel']==50 and k['owner']==owner and k['generation']==1 and k['encounter'] not in kills
            kills.add(k['encounter'])
            income+=p['gold']
            bag.update(p['materials'])
            stones.update({i:v for i,v in p['materials'].items() if i.startswith('stone_')})
        elif r['action']=='STONE_FUSION':
            assert p['ratio']==cfg['stone-fusion']['ratio']==5
            assert int(p['targetStone'][-1])==int(p['sourceStone'][-1])+1
            bag[p['sourceStone']]-=5
            bag[p['targetStone']]+=1
            fees+=cfg['stone-fusion']['gold-cost']
            fusions+=1
        else:
            assert r['action']=='TIER_UPGRADE' and p['instanceId'] in slots.values()
            item=items[p['instanceId']]
            assert p['tierBefore']=='T'+str(item['tier']) and p['revision']==item['revision']+1
            rule=rules[p['tierBefore']]
            upgrades+=rule['gold-cost']
            attempts+=1
            bag['stone_'+rule['stone-tier'].lower()]-=rule['stone-cost']
            item['tier']+=int(p['succeeded'])
            item['revision']+=1
            assert p['tierAfter']=='T'+str(item['tier'])
        assert start+income>=fees+upgrades and min(bag.values())>=0
    assert gold==start+income-fees-upgrades and bag==actual
    for k,i in items.items():
        assert i['owner_uuid']==owner and i['owner_generation_id']==1 and final[k]['tier']==(7 if k in slots.values() else 1)
        for field in ['owner_uuid','owner_generation_id','revision','tier','durability','max_durability','template_id']:
            assert i[field]==final[k][field]
    [count]=re.findall(fr'finish {owner} {len(kills)} {gold} (\[.+?\])',log)
    floors=json.loads(count)
    assert len(floors)==8 and sum(floors)==len(kills)
    fields={int(f):dict(zone=int(z),chance=round(float(v),4),kills=floors[int(f)]) for f,z,v in re.findall(fr'farm {owner} (\d+) (\d+) ([\d.]+)',log)}
    assert sum(a['kills'] for a in fields.values())==len(kills)
    row=dict(job=name,fields=fields,stones=stones,kills=len(kills),earned=income,fusions=fusions,fees=fees,attempts=attempts,upgradeGold=upgrades,remaining=gold)
    report['jobs'].append(row)
    print(name,len(kills),stones,income,fusions,attempts,upgrades,gold)
save=Path('review/m4/arsenal-finish.json')
if save.exists():assert json.loads(save.read_bytes())==report
else:
    with save.open('x') as f:json.dump(report,f,indent=2)
