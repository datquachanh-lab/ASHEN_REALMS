"""Independent read-only reconciliation of the dedicated, quiescent QA histories.
No arbitrary database input. Assumes no gold or asset sources outside the three
supported workflows during the comparison interval. Reject other operations.
"""
from collections import Counter
from contextlib import closing
from copy import deepcopy
from hashlib import sha256, md5
import json, re, sqlite3, uuid
from pathlib import Path

report=Path('review/m4')
def digest(p):return sha256(p.read_bytes()).hexdigest()
def require(ok,why):
    if not ok:raise ValueError(why)
def key(text):
    # Java UUID.nameUUIDFromBytes, for deterministic transaction IDs only
    return str(uuid.UUID(bytes=md5(text.encode(),usedforsecurity=False).digest(),version=3))
def snapshot(p,h):
    require(not list(p.parent.glob(p.name+'-*')) and digest(p)==h,'unsealed snapshot')
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        c.execute('PRAGMA query_only=ON')
        require(c.execute('pragma integrity_check').fetchall()==[('ok',)],'integrity')
        c.row_factory=sqlite3.Row
        s={t:[dict(r) for r in c.execute('select * from '+t)] for t in
           ['players','character_generations','material_balances','item_tx_ledger','auction_listings']}
    require(digest(p)==h,'input changed')
    return s

def identities(s, expected_players=5):
    generations={p['uuid']:p['generation_id'] for p in s['character_generations']}
    require(len(generations)==len(s['character_generations'])==len(s['players'])==expected_players,'roster')
    require(set(generations)=={p['uuid'] for p in s['players']},'character mismatch')
    return generations

def money(s,generations):
    bag=Counter()
    for r in s['players']:
        bag[r['uuid'],generations[r['uuid']],'gold']=r['gold']
    for r in s['material_balances']:
        k=r['owner_uuid'],r['owner_generation_id'],r['material_id']
        require(k not in bag and generations[k[0]]==k[1],'wallet ownership')
        bag[k]=r['quantity']
    require(all(type(q)==int and q>=0 for q in bag.values()),'negative balance')
    return bag

def audit(before,after,previous=None,*,expected_players=5):
    if previous is not None:
        require(all(r in after['item_tx_ledger'] for r in previous['item_tx_ledger']),'prior receipt changed')
    gen=identities(before,expected_players)
    require(gen==identities(after,expected_players),'changed generation')
    expected,actual=money(before,gen),money(after,gen)
    require(not before['item_tx_ledger'] and not before['auction_listings'],'nonempty seed')
    def shift(owner,life,asset,n):
        require(owner in gen and gen[owner]==life,'generation')
        expected[owner,life,asset]+=n
    def material(a):
        require(re.fullmatch(r'stone_t[1-7]|mat_floor_(0[1-9]|1[0-4])',a),'asset')
    ledger={r['tx_id']:r for r in after['item_tx_ledger']}
    require(len(ledger)==len(after['item_tx_ledger']),'duplicate tx')
    def check(tx,owner,generation,action,request,raw):
        r=ledger.get(tx)
        require(r is not None,'missing receipt')
        require((r['owner_uuid'],r['owner_generation_id'])==(owner,generation),'receipt ownership')
        require(r['action']==action and r['request_key']==request and r['payload_json']==raw,'pair mismatch')
    groups=set()
    for tx,row in ledger.items():
        raw=row['payload_json']
        require(row['state']=='DELIVERED' and row['delivery_attempt'] is None,'delivery')
        require(sha256(raw.encode()).hexdigest()==row['payload_hash'],'checksum')
        data=json.loads(raw)
        kind=row['action']
        if kind=='DIRECT_TRADE_V1':
            code=data['id']
            left,right=data['left'],data['right']
            require(left['session']['uuid']!=right['session']['uuid'] and data['give']['asset']!=data['receive']['asset'],'trade terms')
            for seat,side,send,get in [(left,'left','give','receive'),(right,'right','receive','give')]:
                owner=seat['session']['uuid']
                life=seat['generation']
                rx=key('trade/v1/'+code+'/'+side)
                check(rx,owner,life,kind,code,raw)
                if rx!=tx:continue
                for slot,sign in [(send,-1),(get,1)]:
                    leg=data[slot]
                    if leg['asset']!='gold':material(leg['asset'])
                    require(type(leg['count'])==int and 1<=leg['count']<=999999,'quantity')
                    shift(owner,life,leg['asset'],sign*leg['count'])
            require(tx in (key('trade/v1/'+code+'/left'),key('trade/v1/'+code+'/right')),'extra trade')
        elif kind=='GUILD_RESERVE_V1':
            owner,life=data['member'],data['memberGeneration']
            check(tx,owner,life,kind,tx,raw)
            require(data['tx']==tx and type(data['deposit'])==bool,'vault metadata')
            prefix,founder,g,nonce,name=data['guild'].split(':',4)
            require(prefix=='ar1' and founder==data['founder'] and int(g)==data['founderGeneration'] and name,'vault identity')
            require(str(uuid.UUID(nonce))==nonce,'vault id')
            a=data['material']
            material(a)
            require(type(data['quantity'])==int and 1<=data['quantity']<=9999,'vault quantity')
            q=data['quantity']*(1 if data['deposit'] else -1)
            shift(owner,life,a,-q)
            shift(founder,int(g),'guild/'+nonce+'/'+a,q)
        else:
            require(kind in ('AH_OPEN_V1','AH_BUY_V1','AH_SELL_V1','AH_CANCEL_V1'),'unsupported action')
            lot=data.get('lot',data)
            code='lot1/'+lot['id']
            require(tx==key(code+'/'+kind) and row['request_key']==code,'lot key')
            groups.add(code)
    listings={r['listing_id']:r for r in after['auction_listings']}
    require(len(listings)==len(after['auction_listings']) and set(listings)<=groups,'unbacked listing')
    for code in groups:
        def entry(action):return ledger.get(key(code+'/'+action))
        issued=entry('AH_OPEN_V1')
        require(issued is not None,'missing listing receipt')
        raw=issued['payload_json']
        lot=json.loads(raw)
        owner,life,a,q,price=map(lot.get,['seller','generation','asset','count','price'])
        material(a)
        require(type(q)==type(price)==int and 1<=q<=9999 and 1<=price<=999999999,'lot terms')
        check(issued['tx_id'],owner,life,'AH_OPEN_V1',code,raw)
        shift(owner,life,a,-q)
        cancel,sell,buy=map(entry,['AH_CANCEL_V1','AH_SELL_V1','AH_BUY_V1'])
        require(bool(buy)==bool(sell),'incomplete sale')
        require(sum([code in listings,bool(cancel),bool(sell)])==1,'ambiguous lot')
        if cancel:
            check(cancel['tx_id'],owner,life,'AH_CANCEL_V1',code,raw)
            shift(owner,life,a,q)
        elif sell:
            payload=sell['payload_json']
            detail=json.loads(payload)
            buyer,genB=detail['buyer'],detail['generation']
            require(buyer!=owner and detail['lot']==lot,'sale terms')
            check(sell['tx_id'],owner,life,'AH_SELL_V1',code,payload)
            check(buy['tx_id'],buyer,genB,'AH_BUY_V1',code,payload)
            shift(buyer,genB,a,q)
            shift(owner,life,'gold',price)
            shift(buyer,genB,'gold',-price)
        else:
            row=listings[code]
            require((row['seller_uuid'],row['item_instance_id'],row['price'],row['created_at'])==
                    (owner,f'material/{life}/{a}/{q}',price,lot['created']),'escrow mismatch')
    require(expected==actual,'balance mismatch')
    return dict(receipts=len(ledger),openLots=len(listings),walletKeys=len(actual))

def main():
    results={}
    for name in ('trade','auction','vault'):
        manifest=json.loads((report/(name+'-paper.json')).read_bytes())
        refs={Path(p).name:(Path(p),h) for p,h in manifest['hashes'].items() if p.endswith('.db')}
        require(len(refs)==3,'snapshot count')
        seed,first,last=[snapshot(*refs[k]) for k in ('fixture.db','after-first.db','ashen_realms.db')]
        result=dict(first=audit(seed,first),last=audit(seed,last,first),hashes={k:h for k,(_,h) in refs.items()})
        faults={}
        def reject(tag,source,change,why,prior=None):
            test=deepcopy(source)
            change(test)
            try:audit(seed,test,prior)
            except ValueError as err:
                require(str(err)==why,(tag,str(err)))
                faults[tag]=why
            else:raise AssertionError(tag)
        reject('entire database reverted',last,lambda s:s.update(deepcopy(seed)),'prior receipt changed',first)
        reject('old receipt rewritten',last,lambda s:s['item_tx_ledger'][0].update(updated_at=0),'prior receipt changed',first)
        reject('extra gold',last,lambda s:s['players'][0].update(gold=99999),'balance mismatch')
        reject('stale generation',last,lambda s:s['character_generations'][0].update(generation_id=5),'changed generation')
        reject('bad payload',last,lambda s:s['item_tx_ledger'][0].update(payload_json='{}'),'checksum')
        reject('ambiguous delivery',last,lambda s:s['item_tx_ledger'][0].update(delivery_attempt='pending'),'delivery')
        def swap(s):
            a,b=[r for r in s['material_balances'] if not r['material_id'].startswith('guild/')][:2]
            a['quantity']-=1
            b['quantity']+=1
        reject('wrong wallet same total',last,swap,'balance mismatch')
        if name=='auction':
            reject('reserve missing',first,lambda s:s['auction_listings'].clear(),'ambiguous lot')
            reject('sold still listed',last,lambda s:s.update(auction_listings=first['auction_listings']),'ambiguous lot')
            reject('wrong price',first,lambda s:s['auction_listings'][0].update(price=1),'escrow mismatch')
            reject('no buyer',last,lambda s:s['item_tx_ledger'].__setitem__(slice(None),[r for r in s['item_tx_ledger'] if r['action']!='AH_BUY_V1']),'incomplete sale')
        if name=='trade':reject('missing half',last,lambda s:s['item_tx_ledger'].pop(),'missing receipt')
        if name=='vault':reject('duplicate withdrawal',last,lambda s:s['item_tx_ledger'].append(s['item_tx_ledger'][-1]),'duplicate tx')
        results[name]=dict(**result,detected=faults)
        print(name,result['first'],result['last'],len(faults))
    path=report/'economy-continuity.json'
    if path.exists():require(json.loads(path.read_bytes())==results,'unexpected change')
    else:
        with path.open('x') as f:json.dump(results,f,indent=2)
if __name__=='__main__':main()
