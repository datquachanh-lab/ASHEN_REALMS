"""Reconcile each Guardian reward and immutable kill receipt after Paper shutdown."""
import json, hashlib, sqlite3, uuid
from collections import Counter
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile
import yaml

from xml.etree import ElementTree as ET
if not __debug__:raise RuntimeError('checks required')
probe='BosshudProbe'
prefix='bosshud-'
focused,regression=460,1790
base=Path('.runtime_sandbox/m4_boss_hud')
server=base/'play/server'
seed=base.parent/'m4_heritage/gate-input/fixture.db'
saved=server/'plugins/AshenRPG/ashen_realms.db'
log=(base/'play/paper.log').read_text(errors='replace').splitlines()
assert any('All dimensions are saved' in s for s in log)
assert any(prefix+'verified' in s for s in log) and not any(prefix+'failed' in s for s in log)
owners=(server/'owners.txt').read_text().splitlines()
assert sum(prefix+'models=161 denied=181286' in s for s in log)==1
assert sum('Verified tower models: 161' in s for s in log)==1
manifest=Path('src/main/resources/config/mob_models.sha256')
rows=[row.split() for row in manifest.read_text().splitlines()]
assert Counter(row[0] for row in rows)=={str(i):23 for i in range(1,8)}
assert len(set(row[2] for row in rows))==len(set(row[1] for row in rows))==161
files=list((server/'plugins/BetterModel/models').rglob('*.bbmodel'))
assert len(files)==161 and {p.stem:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}=={id:sha for floor,id,sha in rows}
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
assert old.items()<=new.items() and len(new)==len(old)+3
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
    if n>3:
        assert not mine and before[id]==after[id]
        continue
    assert len(mine)==1
    r=mine[0]
    assert r['action']=='VALTHERA_MATERIALS_V1'
    p=json.loads(r['payload_json'])
    k=p['kill']
    assert k['mob']=='aetherion_celestial_sentinel' and k['owner']==id and k['generation']==1
    assert sum(f"{prefix}award={id} encounter={k['encounter']} receipt={r['tx_id']}" in line for line in log)==1
    for item,quantity in p['materials'].items():expected[id,1,item]+=quantity
    assert after[id]['gold']-before[id]['gold']==p['gold']
    assert all(before[id][col]==after[id][col] for col in before[id] if col not in ('gold','updated_at'))
    results.append(dict(id=id,role=['killer','damage','support'][n-1],encounter=k['encounter'],gold=p['gold'],materials=p['materials']))
assert wallet(b)==expected and len({r['encounter'] for r in results})==1
for tag,n in [('focused',focused),('regression',regression)]:
    raw=(base/(tag+'.log')).read_text(errors='replace')
    assert 'BUILD SUCCESS' in raw and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in raw
jar=base/'target/AshenRPG.jar'
assert jar.read_bytes()==(server/'plugins/AshenRPG.jar').read_bytes()
with ZipFile(jar) as z:
    for name in ('hunting_atlas.yml','tower_mobs.json','mob_models.sha256'):
        assert z.read('config/'+name)==(manifest.parent/name).read_bytes()
    atlas=yaml.safe_load(z.read('config/hunting_atlas.yml'))
    book=json.loads(z.read('config/tower_mobs.json'))
assert {id:int(n) for n,id,sha in rows}=={id:v['floor'] for id,v in book.items()}
assert len(atlas)==7
for floor in range(1,8):
    area=atlas[f'world_{floor:02d}']
    zones=area['zones']
    assert len(zones)==6 and all(len(set(z['normal']))==4 for z in zones)
    assert set(area['elite'])=={z['elite'] for z in zones}
    for tier,ids,size in [('NORMAL',{id for z in zones for id in z['normal']},12),
                          ('ELITE',set(area['elite']),6),('MINI_BOSS',set(area['lairs']),4),
                          ('WORLD_GUARDIAN',{area['guardian']},1)]:
        assert len(ids)==size and ids=={id for id,v in book.items() if v['floor']==floor and v['tier']==tier}
first=base/'play/after-first.db'
assert read(first)==b
inputs=[p for p in Path('src').rglob('*') if p.is_file()]+[Path('pom.xml')]
assert all((base/p).read_bytes()==p.read_bytes() for p in inputs)
xml=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
assert sum(len(s.findall('testcase')) for s in xml)==regression
assert not any(s.findall('.//'+t) for s in xml for t in ('failure','error','skipped'))
again=base/'play/restart.log'
warm=again.read_text(errors='replace').splitlines()
boss=book['aetherion_celestial_sentinel']
hp=round(boss['hp']*3.6)
threshold=(hp+99)//100
for lines,mode in [(log,'false'),(warm,'true')]:
    assert sum('All dimensions are saved' in s for s in lines)==1
    assert sum(prefix+'verified' in s for s in lines)==1
    assert not any(prefix+'failed' in s for s in lines)
    assert sum(f'bosshud-health={hp} threshold={threshold} warm={mode}' in s for s in lines)==1
    assert sum('bosshud-bars=2 pending=0 earned=1 needed=1 closed=true' in s for s in lines)==1
    for r in adds:
        assert sum(f"receipt={r['tx_id']}" in s for s in lines)==1
assert 'guardian-minimum-contribution: true' in (server/'plugins/AshenRPG/config.yml').read_text(encoding='utf8')
log+=warm
scope='Paper Guardian services, five synthetic characters. Simulated losses and support. Two unattached Bukkit boss bars. No live damage events or clients.'
print(json.dumps(dict(scope=scope,hp=hp,threshold=threshold,inputs=len(inputs),suites=len(xml),tables=len(b),
    focused=focused,regression=regression,models=161,rejected=181286,prior_receipts=len(old),added=len(adds),results=results,
    lines=[s for s in log if prefix in s or 'Missing data pack' in s or 'ERROR]:' in s],
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (seed,saved,jar,first,again,base/'play/paper.log',
        server/'plugins/AshenRPG/config.yml',server/f'plugins/{probe}.jar',Path(f'review/m4/probe/{probe}.java'),
        base/'focused.log',base/'regression.log',manifest)}),indent=2))
