"""Reconcile each currency and immutable reputation receipt after Paper shutdown."""
import json, hashlib, sqlite3, uuid
from collections import Counter
from contextlib import closing
from pathlib import Path

base=Path('.runtime_sandbox/m4_prestige')
server=base/'play/server'
seed=base.parent/'m4_heritage/gate-input/fixture.db'
saved=server/'plugins/AshenRPG/ashen_realms.db'
log=(base/'play/paper.log').read_text(errors='replace').splitlines()
assert any('All dimensions are saved' in s for s in log)
assert any('prestige-verified' in s for s in log) and not any('prestige-failed' in s for s in log)
owners=(server/'owners.txt').read_text().splitlines()
assert len(set(owners))==len(owners)==7
def read(p):
    assert not list(p.parent.glob(p.name+'-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        c.row_factory=sqlite3.Row
        return {k:[dict(r) for r in c.execute('select * from '+k)]
                for k, in c.execute("select name from sqlite_master where type='table'")}
a,b=read(seed),read(saved)
assert a.keys()==b.keys()
for k in a:
    if k not in ('players','item_tx_ledger','material_balances'):
        assert sorted(a[k],key=str)==sorted(b[k],key=str),k
old={r['tx_id']:r for r in a['item_tx_ledger']}
new={r['tx_id']:r for r in b['item_tx_ledger']}
assert old.items()<=new.items() and len(new)==len(old)+112
adds=[new[k] for k in new.keys()-old.keys()]
assert all(hashlib.sha256(r['payload_json'].encode()).hexdigest()==r['payload_hash'] and r['state']=='DELIVERED'
    and r['owner_generation_id']==1 and r['delivery_attempt'] is None for r in adds)
def wallet(db):
    return Counter({(r['owner_uuid'],r['owner_generation_id'],r['material_id']):r['quantity'] for r in db['material_balances']})
original=wallet(a)
expected=original.copy()
before={r['uuid']:r for r in a['players']}
after={r['uuid']:r for r in b['players']}
assert before.keys()==after.keys()
assert all(before[k]==after[k] for k in before.keys()-set(owners))
results=[]
for n,id in enumerate(owners,1):
    mine=[r for r in adds if r['owner_uuid']==id]
    assert Counter(r['action'] for r in mine)==dict(VALTHERA_MATERIALS_V1=8,FACTION_REPUTATION_V1=7,ETERNAL_FACTION_V1=1)
    faction=next(json.loads(r['payload_json']) for r in mine if r['action']=='ETERNAL_FACTION_V1')
    kills={}
    gold=0
    for r in mine:
        if r['action']!='VALTHERA_MATERIALS_V1':continue
        p=json.loads(r['payload_json'])
        k=p['kill']
        assert k['owner']==id and k['generation']==1 and k['encounter'] not in kills
        kills[k['encounter']]=k
        gold+=p['gold']
        for item,quantity in p['materials'].items():expected[id,1,item]+=quantity
    assert Counter(k['mob'] for k in kills.values())==dict(aetherion_astral_stag=6,aetherion_celestial_sentinel=2)
    assert after[id]['gold']-before[id]['gold']==gold
    assert all(before[id][col]==after[id][col] for col in before[id] if col not in ('gold','updated_at'))
    material=f'mat_floor_{2*n-1:02d}'
    expected[id,1,material]-=4
    slots=set()
    seen=set()
    for r in mine:
        if r['action']!='FACTION_REPUTATION_V1':continue
        p=json.loads(r['payload_json'])
        assert p['faction']==faction
        key=r['request_key']
        assert str(uuid.UUID(bytes=hashlib.md5(key.encode()).digest(),version=3))==r['tx_id']
        kind=p['kind']
        slots.add((kind,p['slot']))
        if kind=='GIFT':
            assert p['floor']==n and original[id,1,material]==p['before']==p['after']+4
        else:
            k=p['kill']
            assert p['floor']==7 and k==kills[k['encounter']] and k['encounter'] not in seen
            assert k['mob']==('aetherion_astral_stag' if kind=='DAILY' else 'aetherion_celestial_sentinel')
            seen.add(k['encounter'])
    assert slots=={('GIFT',0),('GUARDIAN',1),*(('DAILY',i) for i in range(1,6))}
    assert sum(f'prestige-award={id} faction={faction} material={material} before={original[id,1,material]} points=40 daily=5 guardian=1' in line for line in log)==1
    results.append(dict(id=id,faction=faction,material=material,quantity=4,hunt_gold=gold,points=40))
assert wallet(b)==expected and len(set(r['faction'] for r in results))==6
for tag,n in [('focused',277),('regression',1705)]:
    raw=(base/(tag+'.log')).read_text(errors='replace')
    assert 'BUILD SUCCESS' in raw and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in raw
jar=base/'target/AshenRPG.jar'
assert jar.read_bytes()==(server/'plugins/AshenRPG.jar').read_bytes()
print(json.dumps(dict(scope='Paper services, seven synthetic owners. Simulated kills, trial membership and confirmation. No client.',
    focused=277,regression=1705,prior_receipts=len(old),added=len(adds),results=results,
    lines=[s for s in log if 'prestige-' in s or 'Missing data pack' in s or 'ERROR]:' in s],
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (seed,saved,jar,base/'play/paper.log',
        server/'plugins/AshenRPG/config.yml',server/'plugins/PrestigeProbe.jar',Path('review/m4/probe/PrestigeProbe.java'),
        base/'focused.log',base/'regression.log')}),indent=2))
