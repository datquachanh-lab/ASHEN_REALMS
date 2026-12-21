"""Check both closed Paper runs independently of the plugin's summaries."""
from economy_reconcile import *
assert __debug__
base=Path('.runtime_sandbox/m4_townwalk17')
work=base/'economy'
seed=Path('.runtime_sandbox/m4_trade/gate-input/fixture.db')
doc=json.loads((report/'trade-paper.json').read_bytes())
start=snapshot(seed,doc['hashes'][seed.as_posix()])
jar=base/'target/AshenRPG.jar'
assert digest(jar)==digest(work/'server/plugins/AshenRPG.jar')==json.loads((report/'vault-readback.json').read_bytes())['jar']
a,s,b,x,y=(work/'server/economy17/owners.txt').read_text().splitlines()
pay,give,swap,lot=(work/'server/economy17/ids.txt').read_text().splitlines()
prev=None
tables=None
runs=[]
for label in ('fresh','warm'):
    log=work/label/'fit.log'
    text=log.read_text(errors='replace')
    assert text.count('survey-ended economy warm='+str(label=='warm').lower()+' owners=5 history=29')==1
    assert 'All dimensions are saved' in text and 'cold-ok false' in text and 'joined the game' not in text
    assert 'survey-error' not in text and 'cold-error' not in text
    db=work/label/'after.db'
    state=snapshot(db,digest(db))
    with closing(sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        c.row_factory=sqlite3.Row
        current={t:sorted([dict(r) for r in c.execute('select * from "' + t.replace('"','""') + '"')],key=repr)
                 for t, in c.execute("select name from sqlite_master where type='table'")}
    assert len(current)==16
    if tables is not None:
        def extract_players(data):
            return {r['uuid']:dict(r) for r in data.pop('players')}
        old,new=extract_players(tables),extract_players(current)
        assert old.keys()==new.keys() and tables==current
        for owner,row in old.items():
            assert row.pop('updated_at')<=new[owner].pop('updated_at') and row==new[owner]
    tables=current
    result=audit(start,state,prev)
    ledger=state['item_tx_ledger']
    assert len(ledger)==7 and not state['auction_listings']
    assert Counter(r['request_key'] for r in ledger)==Counter({pay:1,give:1,swap:2,'lot1/'+lot:3})
    guilds={r['uuid']:r['guild_id'] for r in state['players']}
    assert guilds[a]==guilds[b]==guilds[s] and guilds[x]==guilds[y]==None
    keyid=guilds[a].split(':')[3]
    assert all(json.loads(r['payload_json'])['guild']==guilds[a] for r in ledger if r['action']=='GUILD_RESERVE_V1')
    funds=money(state,identities(state))
    assert funds==Counter({(s,1,'gold'):150,(s,1,'stone_t3'):1,(b,1,'stone_t3'):8,(a,1,'guild/'+keyid+'/stone_t3'):1})
    if prev:
        for t in ('item_tx_ledger','material_balances','character_generations'):
            assert sorted(state[t],key=repr)==sorted(prev[t],key=repr)
    prev=state
    runs.append(dict(label=label,db=digest(db),log=digest(log),history=29,**result))
result=dict(scope='Paper 1.21.4 isolated services with five synthetic sessions. No client or command dispatch.',
    jar=digest(jar),paper=digest(work/'server/paper-1.21.4.jar'),seed=digest(seed),
    probe=digest(report/'probe/EconomyProbe.java'),runs=runs,ownerIds=[a,s,b,x,y],transfers=[pay,give,swap,lot],
    balances=dict(sellerGold=150,buyerGold=0,sellerStone=1,buyerStone=8,reserveStone=1))
path=report/'economy-paper.json'
if path.exists():assert json.loads(path.read_bytes())==result
else:
    with path.open('x') as f:json.dump(result,f,indent=2)
print(runs)
