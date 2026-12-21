"""Read-only replay of Sentinel accessories on copies of the authenticated class kit fixtures."""
from pathlib import Path
import hashlib,json,math,re,sqlite3,sys,zipfile,yaml
from collections import Counter
from contextlib import closing
if not __debug__:raise RuntimeError("checks required")
assert len(sys.argv)==2 and sys.argv[1].isalnum()
root=Path('.runtime_sandbox/m4_guardlevel')
out=root/('sentinel-'+sys.argv[1])
source=Path('review/m4/classkit-sqlite.json')
data=json.loads(source.read_text(encoding='utf-8-sig'))
jar=root/'target/AshenRPG.jar'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=[source,jar,out/'SentinelKit.java',Path('tools/m4/sentinel_kit.py'),Path(__file__).relative_to(Path.cwd())]
assert digest(files[2])==digest(Path('review/m4/probe/SentinelKit.java'))
assert digest(jar)==data['hashes'][jar.as_posix()]
with zipfile.ZipFile(jar) as z:
    items=yaml.safe_load(z.read('config/items.yml'))
    recipes={r['id']:r for r in yaml.safe_load(z.read('config/recipes.yml'))['recipes']}
    rule=next(r for r in yaml.safe_load(z.read('config/enhancement.yml'))['tier-upgrades'] if r['from']=='T1')
templates={i['id']:i for i in items['items']}
bonus=next(s['bonuses'][6] for s in items['sets'] if s['id']=='ashen_sentinel_set')
def snapshot(path):
    assert not list(path.parent.glob(path.name+'-*'))
    files.append(path)
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        c.row_factory=sqlite3.Row
        return {name:[dict(r) for r in c.execute('select * from "' + name.replace('"','""') + '"')]
            for name, in c.execute("select name from sqlite_master where type='table'")}
def wallet(s):return Counter({r['material_id']:r['quantity'] for r in s['material_balances']})
def close(a,b):return a.keys()==b.keys() and all(math.isclose(a[k],b[k],abs_tol=1e-9) for k in a)
reports={}
for job,d in data['roles'].items():
    seed=root/'classkit-a2'/job/'floor-4.db'
    assert digest(seed)==data['hashes'][seed.as_posix()]
    a=snapshot(seed)
    b=snapshot(out/job/'fixture.db')
    assert len(b['schema_migrations'])==4 and a.keys()==b.keys()
    for table in a.keys()-{'players','material_balances','item_tx_ledger','item_instances','player_equipment','pity_state'}:
        assert a[table]==b[table],table
    for table in ('item_tx_ledger','player_equipment','item_instances'):
        assert b[table][:len(a[table])]==a[table]
    log=out/job/'sentinel.log'
    files.append(log)
    text=log.read_text(errors='replace')
    assert text.count('sentinel-ok '+d['owner'])==1
    rows=b['item_tx_ledger'][len(a['item_tx_ledger']):]
    assert [r['action'] for r in rows]==['CRAFT_T1']*2+['TIER_UPGRADE']*2
    assert len(b['item_instances'])==len(b['player_equipment'])==7
    changes={}
    cost=0
    bag=wallet(a)
    for r in rows:
        assert r['owner_uuid']==d['owner'] and r['owner_generation_id']==1 and r['state']=='DELIVERED' and not r['delivery_attempt']
        assert hashlib.sha256(r['payload_json'].encode()).hexdigest()==r['payload_hash']
        payload=json.loads(r['payload_json'])
        uid=payload['instanceId']
        item,=[i for i in b['item_instances'] if i['instance_id']==uid]
        slot=templates[item['template_id']]['slot']
        assert slot in ('RING','AMULET') and item['owner_uuid']==d['owner'] and item['owner_generation_id']==1
        assert any(s['slot']==slot and s['instance_id']==uid and s['owner_uuid']==d['owner'] for s in b['player_equipment'])
        if r['action']=='CRAFT_T1':
            recipe=recipes[payload['recipeId']]
            assert recipe['template-id']==item['template_id'] and payload['tier']=='T1'
            cost+=recipe['gold-cost']
            for m in ['material-a','material-b']:bag[recipe[m]['id']]-=recipe[m]['amount']
        else:
            assert r['request_key']==uid+'/0' and item['revision']==payload['revision']==1
            assert item['tier']==1+int(payload['succeeded']) and payload['tierAfter']=='T'+str(item['tier'])
            assert item['durability']==item['max_durability']==100
            cost+=rule['gold-cost']
            bag['stone_t1']-=rule['stone-cost']
            for epoch,advance in [(2,'true'),(3,'false')]:
                assert text.count(f"sentinel-plan {epoch} {slot} {advance} T{item['tier']} {r['tx_id']}")==1
            changes[slot]=dict(instance=uid,tx=r['tx_id'],tier=item['tier'],revision=1)
    assert set(changes)=={'RING','AMULET'}
    assert wallet(b)==bag and a['players'][0]['gold']-b['players'][0]['gold']==cost
    stats={}
    for phase,n,values in re.findall(r'sentinel-view (\w+) (\d+) \{([^}]+)\}',text):
        assert phase not in stats
        actual={k:float(v) for k,v in (s.split('=') for s in values.split(','))}
        target=Counter(d['floors'][3]['stats'])
        ring=phase in ('ring','set','returned','full2','full3')
        amulet=phase in ('remove','set','returned','half2','half3','full2','full3')
        assert int(n)==4+ring+amulet
        for slot,active in [('RING',ring),('AMULET',amulet)]:
            if active:
                factor=1.15 if phase[-1] in '23' and changes[slot]['tier']==2 else 1
                for k,v in templates['acc_ashen_'+slot.lower()]['base-stats'].items():target[k.upper()]+=v*factor
        if ring and amulet:
            for k,v in bonus.items():target[k.upper()]+=v
        assert close(actual,target),(job,phase,actual,target)
        stats[phase]=actual
    assert set(stats)=={'base','ring','set','remove','returned','pending','pre2','half2','full2','pre3','half3','full3'}
    reports[job]=dict(cost=cost,accessories=changes,stats=stats)
print(json.dumps(dict(scope="Core and SQLite. Simulated custody, removal and delivery, no PDC or client.",roles=reports,
    hashes={f.as_posix():digest(f) for f in files}),indent=2))
