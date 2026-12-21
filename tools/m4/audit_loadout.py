"""Independently replay balances in ledger insertion order, snapshot by snapshot."""
import json,hashlib,sqlite3,sys,re,yaml,math
from collections import Counter
from pathlib import Path
from contextlib import closing
if not __debug__:raise RuntimeError('assertions required')
assert len(sys.argv)==2 and sys.argv[1].isalnum()
base=Path('.runtime_sandbox/m4_guardlevel')
out=base/('loadout-'+sys.argv[1])
cfg=base/'src/main/resources/config'
files=[base/'target/AshenRPG.jar',cfg/'recipes.yml',cfg/'enhancement.yml',out/'loadout.log',out/'LoadoutFixture.java',Path('tools/m4/loadout.py'),Path(__file__).relative_to(Path.cwd())]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(files[0])=='f81ef7d15143b57d24f4e23c42ac336196e744b34bf740dd50c38d667b4a88d4'
assert sha(out/'LoadoutFixture.java')==sha(Path('review/m4/probe/LoadoutFixture.java'))
recipes={r['id']:r for r in yaml.safe_load(files[1].read_bytes())['recipes']}
fusion=yaml.safe_load(files[2].read_bytes())['stone-fusion']
expected={'wpn_vanguard_greatsword':140,'armor_ashen_helmet':120,'armor_ashen_chestplate':160,'armor_ashen_leggings':140,'armor_ashen_boots':110}
rules={r['from']:r for r in yaml.safe_load(files[2].read_bytes())['tier-upgrades']}
log=files[3].read_text(encoding='utf8',errors='replace')
[(owner,sword)]=re.findall(r'loadout-complete ([a-f0-9-]+) ([a-f0-9-]+)',log)
summary=[list(map(int,s.split())) for s in re.findall('loadout-floor ([0-9 ]+)',log)]
steps=[list(map(int,s.split())) for s in re.findall('loadout-step ([0-9 ]+)',log)]
assert len(steps)==35 and len(summary)==7
progress=[]
history=[]
carry=[]
for f in range(1,8):
    path=out/'run'/f'floor-{f}.db'
    assert not list(path.parent.glob(path.name+'-*'))
    files.append(path)
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        assert c.execute('select count(*) from schema_migrations').fetchone()==(4,)
        assert c.execute('select * from character_generations').fetchall()==[(owner,1)]
        actualPity=Counter()
        for u,g,t,v,_ in c.execute('select * from pity_state'):
            assert (u,g)==(owner,1)
            actualPity[t]=v
        c.row_factory=sqlite3.Row
        [player]=c.execute('select * from players')
        items={i['instance_id']:dict(i) for i in c.execute('select * from item_instances')}
        [travel]=c.execute('select * from player_floors')
        for r in c.execute('select * from material_balances'):
            assert (r['owner_uuid'],r['owner_generation_id'])==(owner,1)
        wallet=Counter(dict(c.execute('select material_id,quantity from material_balances')))
        rows=[dict(r) for r in c.execute('select * from item_tx_ledger order by rowid')]
    assert history==rows[:len(history)]
    if progress:
        previous=progress[-1]
        old=[r for r in history if r['action']=='TIER_UPGRADE']
        new=[r for r in rows[len(history):] if r['action']=='TIER_UPGRADE']
        if old and new:
            last=json.loads(old[-1]['payload_json'])
            first=json.loads(new[0]['payload_json'])
            if last['pityCount'] and first['tierBefore']==last['tierBefore']:
                count=last['pityCount']
                assert previous['pity'][int(first['tierBefore'][1:])+1]==count
                streak=[json.loads(r['payload_json']) for r in old[-count:]]
                assert len(streak)==count and all(not p['succeeded'] and p['tierBefore']==first['tierBefore'] for p in streak)
                carry.append(dict(floor=f,previousTx=old[-1]['tx_id'],nextTx=new[0]['tx_id'],
                    sameItem=all(p['instanceId']==first['instanceId'] for p in streak),before=last,after=first))
    history=rows
    assert player['uuid']==travel['uuid']==owner
    assert len(items)==5 and {i['template_id'] for i in items.values()}==set(expected)
    for i in items.values():
        assert (i['owner_uuid'],i['owner_generation_id'])==(owner,1)
        assert i['durability']==i['max_durability']==expected[i['template_id']]
    assert items[sword]['template_id']=='wpn_vanguard_greatsword'
    assert json.loads(travel['unlocked_floors'])==list(range(1,min(f+1,7)+1))
    assert json.loads(travel['obtained_seals'])==[f'floor_{k:02}_seal' for k in range(1,f+1)]
    earned=spent=xp=fused=0
    tiers={}
    revisions=Counter()
    pity=Counter()
    level=1
    bag=Counter()
    kills={}
    quests=[]
    tx=set()
    for row in rows:
        assert row['owner_uuid']==owner and row['owner_generation_id']==1 and row['state']=='DELIVERED' and row['delivery_attempt'] is None
        assert row['tx_id'] not in tx
        tx.add(row['tx_id'])
        assert hashlib.sha256(row['payload_json'].encode()).hexdigest()==row['payload_hash']
        p=json.loads(row['payload_json'])
        key=row['request_key']
        if row['action']=='VALTHERA_MATERIALS_V1':
            k=p['kill']
            assert k['encounter'] not in kills and k['owner']==owner and k['generation']==1 and k['playerLevel']==level
            assert key=='VALTHERA_MATERIALS_V1/'+k['encounter']+'/'+owner+'/1'
            kills[k['encounter']]=k
            earned+=p['gold']; bag.update(p['materials']); xp+=p['xp']
            while level<50 and xp>=(cost:=math.floor(100*level**1.65+.5)):
                xp-=cost;level+=1
            if level==50:assert xp==0
        elif row['action']=='VALTHERA_QUEST_V1':
            if 'quest' in p:
                n,s=divmod(len(quests),5);n+=1;s+=1
                assert p['quest']==f'q_world_{n:02}_{s:02}'
                if s==3:assert tiers[sword]>=min(n+1,7)
                earned+=p['gold'];bag.update(p['stones'])
                assert steps[len(quests)]==[n,s,len(kills)-sum(r[1] for r in summary[:n-1]),level,earned-spent]
                quests.append(p['quest'])
            else:
                k=p.get('kill',p)
                assert kills[k['encounter']]==k
        elif row['action']=='CRAFT_T1':
            uid=p['instanceId']
            recipe=recipes[key]
            assert uid not in tiers and items[uid]['template_id']==recipe['template-id'] and p['recipeId']==key and p['tier']=='T1'
            spent+=recipe['gold-cost'];tiers[uid]=1
            for m in ('material-a','material-b'):bag[recipe[m]['id']]-=recipe[m]['amount']
        elif row['action']=='STONE_FUSION':
            src=int(key[1:])
            assert 1<=src<7 and p==dict(sourceStone=f'stone_t{src}',targetStone=f'stone_t{src+1}',ratio=fusion['ratio'])
            bag[p['sourceStone']]-=p['ratio']
            bag[p['targetStone']]+=1
            spent+=fusion['gold-cost']
            fused+=1
        else:
            uid=p['instanceId']
            assert row['action']=='TIER_UPGRADE' and key==uid+'/'+str(revisions[uid])
            assert p['tierBefore']=='T'+str(tiers[uid])
            r=rules[p['tierBefore']]
            spent+=r['gold-cost'];bag['stone_'+r['stone-tier'].lower()]-=r['stone-cost']
            dest=tiers[uid]+1
            assert p['pityTriggered']==(pity[dest]>=r['pity-threshold']) and (not p['pityTriggered'] or p['succeeded'])
            pity[dest]=0 if p['succeeded'] else pity[dest]+1
            tiers[uid]+=int(p['succeeded']);revisions[uid]+=1
            assert p['revision']==revisions[uid] and p['pityCount']==pity[dest] and p['tierAfter']=='T'+str(tiers[uid])
        assert earned>=spent and all(v>=0 for v in bag.values())
    assert len(quests)==5*f and len(kills)==sum(r[1] for r in summary[:f])
    assert wallet==bag and player['gold']==earned-spent
    assert (player['level'],player['xp'])==(level,xp)
    assert pity==actualPity and set(tiers)==set(items)
    for uid,i in items.items():
        assert tiers[uid]==i['tier'] and revisions[uid]==i['revision']
        assert (6<=tiers[uid]<=7 if f==6 else tiers[uid]==min(f+1,7))
    assert tiers[sword]==min(f+1,7)
    revision=sum(revisions.values())
    attempts=revision-(progress[-1]['revision'] if progress else 0)
    assert summary[f-1]==[f,summary[f-1][1],level,earned-spent,attempts,revision]
    progress.append(dict(floor=f,encounters=summary[f-1][1],level=level,xp=xp,earnedTotal=earned,spentTotal=spent,
        balance=earned-spent,wallet=wallet,attempts=attempts,equipment={i['template_id']:[uid,tiers[uid],revisions[uid]] for uid,i in items.items()},fusions=fused,pity=pity,revision=revision,steps=steps[(f-1)*5:f*5]))
assert level==50 and len(quests)==35 and set(tiers.values())=={7}
print(json.dumps(dict(scope='One offline synthetic Human Vanguard. Class and tutorial preselected. Simulated kills and inventory acknowledgement. No live player.',
    owner=owner,generation=1,weapon=sword,kills=len(kills),quests=len(quests),transactions=len(rows),upgradeMisses=revision-30,
    floors=progress,carry=carry,hashes={str(p.as_posix()):sha(p) for p in files}),indent=2))
