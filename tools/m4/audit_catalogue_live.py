from economy_reconcile import *
import sys
assert __debug__ and sys.argv[1].isalnum()
base=Path('.runtime_sandbox/m4_townwalk18')
work=base/('paper-'+sys.argv[1])
source=Path('.runtime_sandbox/m4_auction2/gate-input/fixture.db')
before=snapshot(source,json.loads((report/'auction-paper.json').read_bytes())['hashes'][source.as_posix()])
ids=(work/'case/ids.txt').read_text().splitlines()
_,s,b,c,_=(work/'case/owners.txt').read_text().splitlines()
assert len(set(ids))==7 and len({s,b,c})==3
prior=json.loads((report/'economy-paper.json').read_bytes())
old=Path('.runtime_sandbox/m4_townwalk17/economy/server/plugins')
assert digest(old/'AshenRPG/ashen_realms.db')==prior['runs'][-1]['db'] and digest(old/'AshenRPG.jar')==prior['jar']
assert digest(work/'ran-AshenRPG.jar')==digest(base/'target/AshenRPG.jar')=='015e5c342acf2c106a23728584c3b6276cb30c8e6f26437a8fc2e07d9cf10f10'
runs=[]
prev=None
for label in ['fresh','warm']:
    warm=label=='warm'
    log=work/label/'fit.log'
    text=log.read_text(errors='replace')
    assert 'All dimensions are saved' in text and 'cold-ok false' in text and 'survey-error' not in text
    assert 'joined the game' not in text and text.count('survey-ended catalogue warm='+str(warm).lower()+' open='+('0' if warm else '6'))==1
    db=work/label/'after.db'
    state=snapshot(db,digest(db))
    result=audit(before,state,prev)
    rows=state['item_tx_ledger']
    actions=Counter(r['action'] for r in rows)
    assert actions==Counter(AH_OPEN_V1=7,AH_SELL_V1=1,AH_BUY_V1=1,AH_CANCEL_V1=6 if warm else 0)
    assert {r['request_key'] for r in rows}=={'lot1/'+id for id in ids}
    assert {r['listing_id'] for r in state['auction_listings']}==(set() if warm else {'lot1/'+id for id in ids[1:]})
    sale,=[r for r in rows if r['action']=='AH_BUY_V1']
    assert sale['request_key']=='lot1/'+ids[0]
    winner=sale['owner_uuid']
    assert winner in (b,c)
    other=c if winner==b else b
    if not warm:
        assert 'catalogue contest sellerOffline=true '+('left=BOUGHT right=UNAVAILABLE' if winner==b else 'left=UNAVAILABLE right=BOUGHT') in text
    funds=money(state,identities(state))
    assert funds==Counter({(s,1,'gold'):4,(winner,1,'gold'):146,(other,1,'gold'):150,(winner,1,'stone_t3'):3,(s,1,'stone_t3'):7 if warm else 0})
    prev=state
    runs.append(dict(label=label,db=digest(db),log=digest(log),winner=winner,actions=actions,**result))
doc=dict(scope='Paper sandbox, synthetic sessions, two submitted buy futures, no client packet or simultaneous lock proof',
    jar=digest(work/'ran-AshenRPG.jar'),probe=digest(report/'probe/CatalogueProbe.java'),fixture=digest(source),
    lotIds=ids,runs=runs,priorDbRestored=digest(old/'AshenRPG/ashen_realms.db'))
path=report/'catalogue-paper.json'
if path.exists():assert json.loads(path.read_bytes())==doc
else:
    with path.open('x') as f:json.dump(doc,f,indent=2)
print(runs)
