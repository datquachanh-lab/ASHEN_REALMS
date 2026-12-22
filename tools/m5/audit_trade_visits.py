import hashlib, json, sqlite3, re, xml.etree.ElementTree as ET
from contextlib import closing
from pathlib import Path
assert __debug__
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
base=Path('.runtime_sandbox/m4_townwalk43')
report={}
for mode,path,count in [('focused','focused-reports',69),('regression','target/surefire-reports',1987)]:
    log=base/(mode+'.log')
    assert '[INFO] BUILD SUCCESS' in log.read_text(errors='replace')
    files=list((base/path).glob('TEST-*.xml'))
    cases=[test for f in files for test in ET.parse(f).iter('testcase')]
    assert len(cases)==count and not any(t.find(tag) is not None for t in cases for tag in ('failure','error','skipped'))
    assert sum(t.get('classname','').endswith('.TradePreviewsTest') for t in cases)==5
    report[mode]=dict(tests=count,xml=len(files),failures=0,errors=0,skipped=0,log=sha(log))
print(report)
for p in [Path('pom.xml'),*(p for p in Path('src').rglob('*') if p.is_file())]:assert sha(p)==sha(base/p)

run=base/'summit-tradevisit01'
seed=Path('.runtime_sandbox/m4_trade/gate-input/fixture.db')
sample=run/'ran-AshenRPG/ashen_realms.db'
owners=seed.with_name('owners.txt')
assert sha(owners)==sha(run/'classes/owners.txt')=='6008100bddbc586e5c81e88932862b28d0c0f261d7a52166fa60de7b707e14bc'
assert sha(seed)==json.loads(Path('review/m4/trade-paper.json').read_text())['hashes'][seed.as_posix()]
assert not sample.samefile(seed)
jar=base/'target/AshenRPG.jar'
assert sha(jar)==sha(run/'ran-AshenRPG.jar')=='090ab64f645c8f894fa6865ba80c94f69b23bccd438f20284ba6a182d21f4472'
probe=Path('tools/m5/TradeVisitProbe.java')
assert sha(probe)==sha(run/probe.name)
log=run/'fit.log'
text=log.read_text(encoding='utf-8',errors='replace')
assert 'survey-error' not in text and 'joined the game' not in text and 'All dimensions are saved' in text
tx,=re.findall(r'survey-ended summit 4 trade visits denied=3 applied=1 id=([a-f0-9-]{36})',text)
elapsed,=re.findall(r'trade-expired elapsed=(\d+)',text)
assert int(elapsed)>=625
a,b=owners.read_text().splitlines()[1:3]
def state(path):
    assert not list(path.parent.glob(path.name+'-*'))
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        assert c.execute('select count(*) from sqlite_master where type="table"').fetchone()==(16,)
        gold=dict(c.execute('select uuid,gold from players'))
        wallet={(uid,g,k):v for uid,g,k,v in c.execute('select owner_uuid,owner_generation_id,material_id,quantity from material_balances')}
        ledger=c.execute('select owner_uuid,owner_generation_id,action,state,request_key,payload_json,delivery_attempt from item_tx_ledger').fetchall()
        return gold,wallet,ledger
gold,wallet,old=state(seed)
end,items,entries=state(sample)
assert not old and len(entries)==2 and {e[0] for e in entries}=={a,b}
assert all(e[1:5]==(1,'DIRECT_TRADE_V1','DELIVERED',tx) and e[-1] is None for e in entries)
assert entries[0][5]==entries[1][5] and json.loads(entries[0][5])['id']==tx
gold[a]+=30
gold[b]-=30
wallet[a,1,'stone_t3']-=1
wallet[b,1,'stone_t3']=wallet.get((b,1,'stone_t3'),0)+1
assert end==gold and items==wallet
files=[seed,owners,sample,jar,probe,log,run/'ran.jar',Path('tools/m5/summit_hunt.py')]
report.update(scope='Real Paper expiry and SQLite settlement. Simulated sessions, retire calls and confirmations. No clients or actual death/world events.',
              expiryObservedAtTickDelta=int(elapsed),denied=3,applied=1,tx=tx,receipts=2,
              sellerGoldDelta=30,sellerStoneT3Delta=-1,files={p.as_posix():sha(p) for p in files})
with Path('review/m4/trade-visits.json').open('x',newline='\n') as f:json.dump(report,f,indent=2)
print('Verified both balances, 2 receipts and no extra ledger rows')
