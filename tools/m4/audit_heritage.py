"""Compare the entire synthetic SQLite fixture before and after the seven heritage trials."""
import json,re,sqlite3,hashlib,subprocess
from contextlib import closing
from pathlib import Path

base=Path('.runtime_sandbox/m4_heritage')
server=base/'play/server'
seed=base/'gate-input/fixture.db'
saved=server/'plugins/AshenRPG/ashen_realms.db'
log=(base/'play/paper.log').read_text(errors='replace').splitlines()
assert any('All dimensions are saved' in s for s in log)
assert any('heritage-verified' in s for s in log) and not any('heritage-failed' in s for s in log)
assert sum('heritage-site=' in s for s in log)==19
spec=subprocess.check_output(['git','show','8e9c072:design_workspace/M4_WORLDS_MAP_QUEST_LORE/config/m4_quests_progression.yml']).decode()
quests=re.findall(r'- id: (q_race_\w+)\s+race: (\w+)\s+world: world_0(\d)\s+title: [^\n]+\s+min_level: (\d+)\s+reward_gold: (\d+)',spec)
owners=(server/'owners.txt').read_text().splitlines()
assert len(quests)==len(set(owners))==7
def read(p):
    assert not list(p.parent.glob(p.name+'-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        return {k:[dict(zip([col[0] for col in cur.description],r)) for r in cur]
            for k, in c.execute("select name from sqlite_master where type='table'") for cur in [c.execute('select * from '+k)]}
a,b=read(seed),read(saved)
assert a.keys()==b.keys()
for k in a:
    if k not in ('players','item_tx_ledger','material_balances'):
        assert sorted(a[k],key=str)==sorted(b[k],key=str),k
old={r['tx_id']:r for r in a['item_tx_ledger']}
new={r['tx_id']:r for r in b['item_tx_ledger']}
assert old.items()<=new.items() and len(new)==len(old)+29
adds=[new[k] for k in new.keys()-old.keys()]
assert all(hashlib.sha256(r['payload_json'].encode()).hexdigest()==r['payload_hash'] and r['state']=='DELIVERED'
    and r['owner_generation_id']==1 and r['delivery_attempt'] is None for r in adds)
attacks=[re.search(r'heritage-attack=(\d) kill=(\S+) eligible=(\w+) gold=(\d+)',line).groups() for line in log if 'heritage-attack=' in line]
assert len(attacks)==2 and attacks[0][2]=='false' and attacks[1][2]=='true'
before={r['uuid']:r for r in a['players']}
after={r['uuid']:r for r in b['players']}
assert before.keys()==after.keys()
assert all(before[k]==after[k] for k in before.keys()-set(owners))
awards={}
for quest,race,floor,level,amount in quests:
    owner=owners[int(floor)-1]
    x,y=before[owner],after[owner]
    assert x['race']==race and all(x[k]==y[k] for k in x if k not in ('gold','updated_at'))
    pages={r['request_key']:json.loads(r['payload_json']) for r in adds if r['owner_uuid']==owner and r['action']=='VALTHERA_QUEST_V1'}
    prefix=f'VALTHERA_QUEST_V1/{owner}/1/heritage/{quest}/'
    count=2 if race=='beastfolk' else 3
    assert set(pages)=={prefix+str(i) for i in range(count+1)}
    for i in range(count):
        step=pages[prefix+str(i)]
        if race=='beastfolk' and i==1:
            assert step['encounter']==attacks[1][1] and step['mob']=='drakgor_mammoth_brute' and step['owner']==owner
        else:assert step==quest+'/'+str(i)
    award=pages[prefix+str(count)]
    assert award['quest']==quest and award['gold']==int(amount)
    bonus=sum(int(r[3]) for r in attacks) if race=='beastfolk' else 0
    assert y['gold']-x['gold']==int(amount)+bonus
    awards[quest]=dict(award,owner=owner,before=x['gold'],after=y['gold'],hunt_gold=bonus)
for tag,n in [('focused',273),('regression',1701)]:
    raw=(base/(tag+'.log')).read_text(errors='replace')
    assert 'BUILD SUCCESS' in raw and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in raw
jar=base/'target/AshenRPG.jar'
assert jar.read_bytes()==(server/'plugins/AshenRPG.jar').read_bytes()
print(json.dumps(dict(scope='Paper journal API, temporary block states on flat copies, synthetic combat and fire timer. No player interaction.',
    focused=273,regression=1701,prior_receipts=len(old),added=len(adds),awards=awards,
    lines=[s for s in log if 'heritage-' in s or 'Missing data pack' in s or 'ERROR]:' in s],
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (seed,saved,jar,base/'play/paper.log',
        server/'plugins/AshenRPG/config.yml',server/'plugins/HeritageProbe.jar',Path('review/m4/probe/HeritageProbe.java'),
        Path('review/m4/probe/HeritageFixture.java'),base/'focused.log',base/'regression.log')}),indent=2))
