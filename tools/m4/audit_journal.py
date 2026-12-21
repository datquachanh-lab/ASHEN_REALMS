"""Verify the two Paper runs against the sealed synthetic seed, without opening live files."""
import json, hashlib, sqlite3, re, sys
from pathlib import Path
from contextlib import closing
from collections import Counter
if not __debug__:raise RuntimeError('assertions required')
sys.stdout.reconfigure(encoding='utf8')
base=Path('.runtime_sandbox/m4_journal')
play=base/'play'
server=play/'server'
seed=base/'gate-input'
owner=(seed/'owners.txt').read_text().strip()
jar=base/'target/AshenRPG.jar'
files=[jar,server/'plugins/JournalProbe.jar',seed/'owners.txt',Path('review/m4/probe/JournalFixture.java'),
    Path('review/m4/probe/JournalProbe.java'),Path('tools/m4/run_surge.py')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(jar)==sha(server/'plugins/AshenRPG.jar')==sha(base.parent/'m4_direction/target/AshenRPG.jar')=='a074f95efe8813cc33c22eca5029dd94a9815790e438c2b3c632629f94530d5e'
def snapshot(p):
    files.append(p)
    assert p.exists() and not list(p.parent.glob(p.name+'-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        c.row_factory=sqlite3.Row
        return {name:sorted(map(dict,c.execute('select * from "' + name.replace('"','""') + '"')),key=repr)
                for name, in c.execute("select name from sqlite_master where type='table'")}
initial=snapshot(seed/'fixture.db')
assert len(initial['players'])==len(initial['item_instances'])==1
assert len(initial['schema_migrations'])==4
def wallet(db):
    return Counter({r['material_id']:r['quantity'] for r in db['material_balances']})
def ledger(db):
    rows=db['item_tx_ledger']
    assert all(r['owner_uuid']==owner and r['owner_generation_id']==1 and r['delivery_attempt'] is None
        and r['state']=='DELIVERED' and hashlib.sha256(r['payload_json'].encode()).hexdigest()==r['payload_hash'] for r in rows)
    assert len({r['request_key'] for r in rows})==len(rows)
    return {r['tx_id']:r for r in rows}
old=ledger(initial)
assert Counter(r['action'] for r in old.values())=={'TIER_UPGRADE':6,'CRAFT_T1':1}
runs=[]
for idx,(p,log) in enumerate([(play/'after-first.db','paper.log'),(server/'plugins/AshenRPG/ashen_realms.db','restart.log')]):
    db=snapshot(p)
    for key in initial.keys()-{'item_tx_ledger','players','material_balances','player_floors'}:assert initial[key]==db[key],key
    assert len(db['players'])==len(db['player_floors'])==1
    logs=play/log
    files.append(logs)
    text=logs.read_text(encoding='utf8',errors='replace')
    assert 'journal-failed' not in text and 'java.sql.SQLException' not in text and text.count('All dimensions are saved')==1
    b=re.findall(r'journal-boundary ([\w-]+) (\d+) 1 (true|false)',text)
    assert len(b)==1 and b[0][2]==('false' if idx else 'true')
    txid,gold,_=b[0]
    assert text.count('journal-verified warm='+('true steps=2 replays=2' if idx else 'false steps=33 replays=131'))==1
    rows=ledger(db)
    assert all(rows[tx]==row for tx,row in old.items())
    old=rows
    payout=initial['players'][0]['gold']
    balance=wallet(initial)
    credited={}; counted={}; rewards=set()
    for tx,r in rows.items():
        payload=json.loads(r['payload_json'])
        if r['action']=='VALTHERA_MATERIALS_V1':
            kill=payload['kill']
            assert kill['owner']==owner and kill['generation']==1 and kill['encounter'] not in credited
            credited[kill['encounter']]=kill
            payout+=payload['gold']; balance.update(payload['materials'])
        elif r['action']=='VALTHERA_QUEST_V1':
            if 'quest' in payload:
                assert payload['quest'] not in rewards
                rewards.add(payload['quest'])
                payout+=payload['gold'];balance.update(payload['stones'])
            else:
                kill=payload.get('kill',payload)
                assert kill['encounter'] not in counted
                counted[kill['encounter']]=kill
        else:assert r['action'] in ('TIER_UPGRADE','CRAFT_T1')
    assert credited==counted and len(credited)==137+idx*2
    assert rewards=={f'q_world_{i:02}_{s:02}' for i in range(1,8) for s in range(1,6) if i<7 or s<=3+idx*2}
    assert balance==wallet(db) and payout==db['players'][0]['gold']
    assert json.loads(db['player_floors'][0]['obtained_seals'])==[f'floor_{n:02}_seal' for n in range(1,7+idx)]
    assert json.loads(db['player_floors'][0]['unlocked_floors'])==list(range(1,8))
    first=next(json.loads(r['payload_json']) for r in rows.values() if r['request_key'].endswith('/world_07/mini/1'))
    assert first==json.loads(rows[txid]['payload_json'])['kill']
    assert int(gold)==(runs[0]['gold'] if idx else payout)
    if idx:assert runs[0]['receipt']==txid
    runs.append(dict(log=log,steps=len(rewards),receipts=len(credited),gold=payout,receipt=txid,seals=6+idx,
        hints=re.findall(r'journal-hint (\d+) (\[.*?\])',text),errors=[l for l in text.splitlines() if 'ERROR]:' in l]))
print(json.dumps(dict(scope='Synthetic encounter inputs, Paper service and SQLite checks only',runs=runs,
    hashes={p.as_posix():sha(p) for p in files}),ensure_ascii=False,indent=2))
