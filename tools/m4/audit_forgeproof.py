"""Verify the two Paper runs against the sealed synthetic seed, without opening live files."""
import json, hashlib, sqlite3, re, sys
from pathlib import Path
from contextlib import closing
from collections import Counter
if not __debug__:raise RuntimeError('assertions required')
sys.stdout.reconfigure(encoding='utf8')
base=Path('.runtime_sandbox/m4_forgeproof')
play=base/'play'
server=play/'server'
seed=base.parent/'m4_journal/gate-input'
owner=(seed/'owners.txt').read_text().strip()
jar=base/'target/AshenRPG.jar'
files=[jar,server/'plugins/ForgeproofProbe.jar',seed/'owners.txt',Path('review/m4/probe/JournalFixture.java'),
    Path('review/m4/probe/ForgeproofProbe.java'),Path('tools/m4/run_surge.py')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert len(sys.argv)==2 and sha(jar)==sha(server/'plugins/AshenRPG.jar')==sys.argv[1].lower()
import zipfile,xml.etree.ElementTree as ET
assert sha(seed/'fixture.db')=='3ad9ec0762d67f717ff9f377ae2d20e7be66c00accbe194deeadbf6619d4170c'
assert all((base/p).read_bytes()==p.read_bytes() for p in [Path('pom.xml'),*Path('src').rglob('*')] if p.is_file())
with zipfile.ZipFile(jar) as z:
    for p in (base/'target/classes').rglob('*.class'):
        assert z.read(p.relative_to(base/'target/classes').as_posix())==p.read_bytes()
for label,count in [('focused',326),('regression',1841)]:
    files.append(base/(label+'.log'))
    assert 'BUILD SUCCESS' in files[-1].read_text(errors='replace')
    suites=[ET.parse(p).getroot() for p in (base/(label+'-xml')).glob('TEST-*.xml')]
    assert sum(len(r.findall('testcase')) for r in suites)==count
    assert all(not r.findall('.//'+status) for r in suites for status in ['error','failure','skipped'])
    assert any(t.get('name')=='forgeAdviceRequiresDeliveredCraftAndUpgradeAndNeverTurnsIn' for r in suites for t in r.findall('testcase'))
files.extend([Path('tools/m4/audit_forgeproof.py'),server/'paper-1.21.4.jar',base/'package.log'])
for cls in ('world/valthera/ValtheraJournal','world/valthera/ValtheraQuests','world/valthera/Frontier','database/ItemTransactionLedger','listeners/ValtheraGivers'):
    files.append(Path('src/main/java/com/ashenrealms/rpg/'+cls+'.java'))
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
    assert 'forgeproof-failed' not in text and 'java.sql.SQLException' not in text and text.count('All dimensions are saved')==1
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert all('Failed to request yggdrasil public key' in l for l in text.splitlines() if 'ERROR]:' in l)
    ready=re.findall(r'forgeproof-ready (\d+) (\d+) (\d+) (.+)',text)
    assert [int(r[0]) for r in ready]==([7] if idx else list(range(1,8)))
    assert all(int(t)==min(7,int(f)+1) and 'Không cần nâng thêm' in hint for f,t,gold,hint in ready)
    assert text.count('forgeproof-verified warm='+('true steps=3 replays=7' if idx else 'false steps=32 replays=125'))==1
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
    assert credited==counted and len(credited)==131+idx*8
    assert rewards=={f'q_world_{i:02}_{s:02}' for i in range(1,8) for s in range(1,6) if i<7 or s<=2+idx*3}
    assert balance==wallet(db) and payout==db['players'][0]['gold']
    assert json.loads(db['player_floors'][0]['obtained_seals'])==[f'floor_{n:02}_seal' for n in range(1,7+idx)]
    assert json.loads(db['player_floors'][0]['unlocked_floors'])==list(range(1,8))
    if idx:assert runs[0]['ready'][-1]==ready[0]
    else:assert int(ready[-1][2])==payout
    runs.append(dict(log=log,steps=len(rewards),receipts=len(credited),gold=payout,ready=ready,seals=6+idx,
        hints=re.findall(r'forgeproof-hint (\d+) (\[.*?\])',text),errors=[l for l in text.splitlines() if 'ERROR]:' in l]))
print(json.dumps(dict(scope='Synthetic encounter inputs, Paper service and SQLite checks only',runs=runs,
    hashes={p.as_posix():sha(p) for p in files}),ensure_ascii=False,indent=2))
