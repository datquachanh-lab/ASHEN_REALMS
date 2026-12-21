"""Reconcile surge settlements after Paper shutdown."""
import json, hashlib, sqlite3, uuid
from collections import Counter
from contextlib import closing
from pathlib import Path

base=Path('.runtime_sandbox/m4_ashfall')
server=base/'play/server'
seed=base.parent/'m4_heritage/gate-input/fixture.db'
saved=server/'plugins/AshenRPG/ashen_realms.db'
log=(base/'play/paper.log').read_text(errors='replace').splitlines()
assert any('All dimensions are saved' in s for s in log)
assert any('surge-verified' in s for s in log) and not any('surge-failed' in s for s in log)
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
assert old.items()<=new.items() and len(new)==len(old)+5
adds=[new[k] for k in new.keys()-old.keys()]
assert all(hashlib.sha256(r['payload_json'].encode()).hexdigest()==r['payload_hash'] and r['state']=='DELIVERED'
    and r['owner_generation_id']==1 and r['delivery_attempt'] is None for r in adds)
def wallet(db):
    return Counter({(r['owner_uuid'],r['owner_generation_id'],r['material_id']):r['quantity'] for r in db['material_balances']})
original=wallet(a)
expected=original.copy()
before={r['uuid']:r for r in a['players']}
after={r['uuid']:r for r in b['players']}

assert __debug__
assert Counter(r['action'] for r in adds)=={'ETERNAL_VOTE_V1/sandbox-council':2,'VALTHERA_MATERIALS_V1':3}
votes=[json.loads(r['payload_json']) for r in adds if r['action'].startswith('ETERNAL_VOTE')]
assert sorted(votes,key=lambda v:v['position'])==[
    dict(cycle=dict(id='sandbox-council',quorum=2),owner=owners[i],generation=1,position=i+1,choice='SHATTERED_REBIRTH')
    for i in range(2)]
recipient=owners[2]
awards=[]
for n in range(3):
    proof=[s for s in log if f'surge-pass={n} active={"true" if n else "false"} owner={recipient} ' in s]
    assert len(proof)==1
    tx=str(uuid.UUID(proof[0].split('receipt=')[1].split(',')[0]))
    r=new[tx]
    assert r in adds and r['owner_uuid']==recipient
    p=json.loads(r['payload_json'])
    assert p['materials']==({'stone_t6':1} if n==1 else {})
    assert p['kill']['owner']==recipient and p['kill']['generation']==1 and p['kill']['mob']=='aetherion_astral_stag'
    assert p['xp']==0
    awards.append(dict(tx=tx,**p))
assert len({v['kill']['encounter'] for v in awards})==3
expected[recipient,1,'stone_t6']+=1
assert wallet(b)==expected
assert before.keys()==after.keys()
for owner, row in before.items():
    if owner!=recipient:
        assert row==after[owner]
        continue
    assert after[owner]['gold']-row['gold']==sum(p['gold'] for p in awards)
    assert all(row[k]==after[owner][k] for k in row if k not in ('gold','updated_at'))
jar=base/'target/AshenRPG.jar'
assert jar.read_bytes()==(server/'plugins/AshenRPG.jar').read_bytes()
inputs=[f for f in Path('src').rglob('*') if f.is_file()]+[Path('pom.xml')]
assert all(f.read_bytes()==(base/f).read_bytes() for f in inputs)
for name,n in [('focused',406),('regression',1721)]:
    raw=(base/(name+'.log')).read_text(errors='replace')
    assert 'BUILD SUCCESS' in raw and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in raw
print(json.dumps(dict(scope='Paper services only. Synthetic profiles, explicit refresh and deterministic loot RNG. No player input.',
    inputs=len(inputs),focused=406,regression=1721,prior_receipts=len(old),added=len(adds),awards=awards,
    lines=[s for s in log if 'surge-' in s or 'Missing data pack' in s or 'ERROR]:' in s],
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (seed,saved,jar,base/'play/paper.log',
        server/'plugins/AshenRPG/config.yml',server/'plugins/SurgeProbe.jar',Path('review/m4/probe/SurgeProbe.java'),
        base/'focused.log',base/'regression.log')}),indent=2))
