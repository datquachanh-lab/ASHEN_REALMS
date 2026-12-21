"""Check each offline class loadout against the frozen JAR item definitions and persisted receipts."""
import json, hashlib, re, sys, sqlite3, math, zipfile, yaml
from pathlib import Path
from collections import Counter
from contextlib import closing

if not __debug__: raise RuntimeError('checks required')
assert len(sys.argv)==2 and sys.argv[1].isalnum()
base=Path('.runtime_sandbox/m4_guardlevel')
out=base/('classkit-'+sys.argv[1])
jar=base/'target/AshenRPG.jar'
log=out/'classkit.log'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(jar)=='f81ef7d15143b57d24f4e23c42ac336196e744b34bf740dd50c38d667b4a88d4'
files=[jar,log,Path('tools/m4/classkit.py'),Path(__file__).relative_to(Path.cwd())]
for name in ('LoadoutFixture.java','ClassKitFixture.java'):
    assert sha(out/name)==sha(Path('review/m4/probe')/name)
    files.append(out/name)
with zipfile.ZipFile(jar) as z:
    cfg=yaml.safe_load(z.read('config/items.yml'))
    recipes={r['template-id']:r for r in yaml.safe_load(z.read('config/recipes.yml'))['recipes']}
book={r['id']:r for r in cfg['items']}
bonus=next(s['bonuses'] for s in cfg['sets'] if s['id']=='ashen_sentinel_set')
mult=[0,1,1.15,1.32,1.52,1.75,2.02,2.35]
roles={'VANGUARD':'greatsword','ARCANIST':'staff','RANGER':'longbow','WARDEN':'tower_mace'}
text=log.read_text(errors='replace')
assert text.count('loadout-complete ')==4 and text.count('kit-result ')==28
result={}
seen=set()
for role,weapon in roles.items():
    wid='wpn_'+role.lower()+'_'+weapon
    ids={}
    floors=[]
    prior=[]
    owner=None
    for floor in range(1,8):
        p=out/role/f'floor-{floor}.db'
        assert p.is_file() and not list(p.parent.glob(p.name+'-*'))
        files.append(p)
        with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
            assert db.execute('pragma integrity_check').fetchone()==('ok',)
            assert db.execute('select count(*) from schema_migrations').fetchone()==(4,)
            [(uid,gen)]=db.execute('select * from character_generations')
            assert gen==1 and owner in (None,uid)
            owner=uid
            [(name,lv,gold)]=db.execute('select player_class,level,gold from players where uuid=?',(uid,))
            assert name==role.lower() and gold>=0
            [(seals,)]=db.execute('select obtained_seals from player_floors where uuid=?',(uid,))
            assert len(json.loads(seals))==floor
            equipped=list(db.execute('select owner_uuid,slot,instance_id from player_equipment'))
            assert len(equipped)==5 and all(u==uid for u,_,_ in equipped)
            slots={s:i for _,s,i in equipped}
            assert set(slots)=={'WEAPON','CHESTPLATE','LEGGINGS','HELMET','BOOTS'}
            if ids:assert ids==slots
            else:
                ids=slots
                assert len(set(ids.values()))==5 and not seen.intersection(ids.values())
                seen.update(ids.values())
            db.row_factory=sqlite3.Row
            items={i['instance_id']:i for i in db.execute('select * from item_instances')}
            assert set(items)==set(ids.values())
            ledger=[dict(r) for r in db.execute('select * from item_tx_ledger order by rowid')]
        assert prior==ledger[:len(prior)]
        prior=ledger
        assert len(set(r['tx_id'] for r in ledger))==len(ledger)
        tier={}
        revisions=Counter()
        quests=[]
        for r in ledger:
            assert r['owner_uuid']==uid and r['owner_generation_id']==gen and r['state']=='DELIVERED'
            assert r['delivery_attempt'] is None and hashlib.sha256(r['payload_json'].encode()).hexdigest()==r['payload_hash']
            payload=json.loads(r['payload_json'])
            if r['action']=='CRAFT_T1':
                k=payload['instanceId']
                assert k not in tier and payload['recipeId']==recipes[items[k]['template_id']]['id']
                tier[k]=1
            elif r['action']=='TIER_UPGRADE':
                k=payload['instanceId']
                assert r['request_key']==k+'/'+str(revisions[k]) and payload['tierBefore']=='T'+str(tier[k])
                tier[k]+=int(payload['succeeded'])
                revisions[k]+=1
                assert payload['tierAfter']=='T'+str(tier[k]) and payload['revision']==revisions[k]
            elif 'quest' in payload:quests.append(payload['quest'])
        assert quests==[f'q_world_{n:02}_{j:02}' for n in range(1,floor+1) for j in range(1,6)]
        assert set(tier)==set(items)
        stats=Counter()
        for s,k in slots.items():
            i=items[k]
            t=book[i['template_id']]
            assert i['owner_uuid']==uid and i['owner_generation_id']==1 and i['rarity']=='COMMON'
            assert i['tier']==tier[k] and i['revision']==revisions[k] and i['durability']==t['base-max-durability']
            assert s==t['slot']
            if s=='WEAPON':assert t['id']==wid and role.lower() in t['allowed-classes'] and tier[k]==min(floor+1,7)
            else:assert t['set-id']=='ashen_sentinel_set' and t['category']=='UNIVERSAL'
            for key,val in t['base-stats'].items():stats[key.upper()]+=val*mult[tier[k]]
        for threshold in (2,4):
            for key,val in bonus[threshold].items():stats[key.upper()]+=val
        [(item,power,mods)]=re.findall(fr'kit-result {role} {floor} (\w+) ([\d.]+) \{{(.*?)\}}',text)
        actual={k:float(v) for k,v in (m.split('=') for m in mods.split(','))}
        expected=book[wid]['base-weapon-power']*mult[tier[slots['WEAPON']]]
        assert item==wid and math.isclose(float(power),expected,abs_tol=1e-8)
        assert actual.keys()==stats.keys() and all(math.isclose(stats[k],v,abs_tol=1e-8) for k,v in actual.items())
        floors.append(dict(floor=floor,level=lv,gold=gold,tiers={s:tier[k] for s,k in slots.items()},
            revision={s:revisions[k] for s,k in slots.items()},power=round(expected,4),stats={k:round(v,4) for k,v in actual.items()}))
    assert lv==50 and set(tier.values())=={7}
    assert text.count('loadout-complete '+owner+' '+slots['WEAPON'])==1
    result[role]=dict(owner=owner,weapon=wid,slots=slots,transactions=len(ledger),upgrades=sum(revisions.values()),floors=floors)
print(json.dumps(dict(scope='Offline Core and SQLite V4. Simulated encounters, delivery and custody. No player or Paper.',roles=result,hashes={p.as_posix():sha(p) for p in files}),indent=2))
