"""Reconcile endless settlements after Paper shutdown."""
import json, hashlib, sqlite3, uuid
from collections import Counter
from contextlib import closing
from pathlib import Path

base=Path('.runtime_sandbox/m4_endless')
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('--chamber',action='store_true')
parser.add_argument('--frozen',action='store_true',help='Use the saved build inputs instead of requiring the current working tree')
options=parser.parse_args()
chamber=options.chamber
play=base/('chamber3' if chamber else 'play')
label='chamber' if chamber else 'endless'
probe=label.title()+'Probe'
count=35 if chamber else 14
server=play/'server'
seed=base.parent/'m4_heritage/gate-input/fixture.db'
saved=server/'plugins/AshenRPG/ashen_realms.db'
log=(play/'paper.log').read_text(errors='replace').splitlines()
assert any('All dimensions are saved' in s for s in log)
assert any(label+'-verified' in s for s in log) and not any(label+'-failed' in s for s in log)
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
assert old.items()<=new.items() and len(new)==len(old)+2+2*count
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
import re,yaml
from map_pins import FLOORS
warm=(play/'restart.log').read_text(errors='replace').splitlines()
assert any('All dimensions are saved' in s for s in warm)
for lines,mode in [(log,'false'),(warm,'true')]:
    assert sum(label+'-verified warm='+mode+(' participants=5 stages=7' if chamber else ' stages=8,8,1') in s for s in lines)==1
    assert not any(label+'-failed' in s for s in lines)
point=label+('-site=' if chamber else '-step=')
assert not any(point in s for s in warm)
assert sum(point in s for s in log)==7
party=owners[2:7 if chamber else 4]
if chamber:
    from arena_check import audit
    sites=audit(server,7)
    assert len(sites)==7 and all(s['status']=='OK' for s in sites)
log+=warm
assert Counter(r['action'] for r in adds)=={'ETERNAL_VOTE_V1/sandbox-council':2,'VALTHERA_MATERIALS_V1':count,'ENDLESS_V1/sandbox-council':count}
atlas_path=Path('src/main/resources/config/hunting_atlas.yml')
assert atlas_path.read_bytes()==(base/atlas_path).read_bytes()
atlas=yaml.safe_load((base/atlas_path).read_text(encoding='utf8'))
worlds=[str(uuid.UUID(bytes=(server/f/'uid.dat').read_bytes())) for f in FLOORS]
assert len(set(worlds))==7
kills={}
steps={}
votes={}
gold=Counter()
awards=[]
for r in adds:
    p=json.loads(r['payload_json'])
    owner=r['owner_uuid']
    if r['action'].startswith('ETERNAL_VOTE'):
        assert owner==p['owner'] and p['choice']=='MORTAL_FREEDOM' and p['generation']==1
        votes[p['position']]=owner
        continue
    k=p['kill']
    assert owner in party and owner==k['owner'] and k['generation']==1
    if r['action'].startswith('ENDLESS_'):
        steps[owner,p['number']]=k
    else:
        kills[owner,k['encounter']]=k
        assert p['xp']==0
        gold[owner]+=p['gold']
        for item,quantity in p['materials'].items():expected[owner,1,item]+=quantity
assert votes=={1:owners[0],2:owners[1]}
assert wallet(b)==expected and len(kills)==len(steps)==count
for n in range(1,8):
    boss=atlas[f'world_0{n}']['guardian']
    encounter=steps[owners[2],n]['encounter']
    entries=[s for s in log if f'{point}{n} world={worlds[n-1]} mob={boss} encounter={encounter} ' in s]
    assert len(entries)==1
    details={}
    if chamber:
        site=sites[n-1]
        assert site['guardian']==boss and site['world']==FLOORS[n-1]
        fields=dict(pair.split('=') for pair in entries[0].split(' encounter=')[1].split()[1:])
        assert int(fields['radius'])*2+1==site['diameter'] and int(fields['height'])==site['height']
        for key,col in [('block','marker'),('spawn','spawn')]:
            assert list(map(int,fields[key].split(',')))==site[col]
        details=dict(site=site,hp=int(fields['hp']))
    for owner in party:
        assert steps[owner,n]==kills[owner,encounter] and steps[owner,n]['mob']==boss
    awards.append(dict(stage=n,boss=boss,encounter=encounter,world=worlds[n-1],**details))
assert before.keys()==after.keys()
for owner,row in before.items():
    if owner not in party:
        assert row==after[owner]
        continue
    assert after[owner]['gold']-row['gold']==gold[owner]
    assert all(after[owner][k]==v for k,v in row.items() if k not in ('gold','updated_at'))
jar=base/'target/AshenRPG.jar'
assert jar.read_bytes()==(server/'plugins/AshenRPG.jar').read_bytes()
inputs=[f.relative_to(base) for f in (base/'src').rglob('*') if f.is_file()]+[Path('pom.xml')]
assert len(inputs)==574 and hashlib.sha256(jar.read_bytes()).hexdigest()=='ff77c6f4803b2592de7200c260330f2d70e8fa5bd2e90681425c3767cb68fb97'
if not options.frozen:
    assert set(inputs)=={f for f in Path('src').rglob('*') if f.is_file()}|{Path('pom.xml')}
    assert all(f.read_bytes()==(base/f).read_bytes() for f in inputs)
for name,n in [('focused',633),('regression',1732)]:
    raw=(base/(name+'.log')).read_text(errors='replace')
    assert 'BUILD SUCCESS' in raw and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in raw
print(json.dumps(dict(scope=('Paper physical host spawn and synthetic service settlements. No combat or client.' if chamber else 'Paper services only. Synthetic guardian trial completions with service calls. No physical combat. No player input.'),
    inputs=len(inputs),focused=633,regression=1732,prior_receipts=len(old),added=len(adds),awards=awards,
    lines=[s for s in log if label+'-' in s or 'Missing data pack' in s or 'ERROR]:' in s],
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (seed,saved,jar,play/'paper.log',play/'restart.log',
        server/'plugins/AshenRPG/config.yml',server/f'plugins/{probe}.jar',Path(f'review/m4/probe/{probe}.java'),
        base/'focused.log',base/'regression.log')}),indent=2))
