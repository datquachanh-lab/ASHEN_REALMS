"""Reconcile the Paper service and JSON round trip with the closed SQLite copy."""
from collections import Counter
from pathlib import Path
import json, re, sys
from economy_reconcile import audit, snapshot, digest

assert __debug__ and sys.argv[1].isalnum()
base=Path('.runtime_sandbox/m4_townwalk40')
sample=base/('summit-'+sys.argv[1])
seed=Path('.runtime_sandbox/m4_trade/gate-input/fixture.db')
owners=seed.with_name('owners.txt')
original=json.loads(Path('review/m4/trade-paper.json').read_bytes())
before=snapshot(seed,original['hashes'][seed.as_posix()])
db=sample/'ran-AshenRPG/ashen_realms.db'
after=snapshot(db,digest(db))
result=audit(before,after)
assert result['receipts']==42 and result['openLots']==0
counts=Counter(r['action'] for r in after['item_tx_ledger'])
assert counts=={'DIRECT_TRADE_V1':24,'AH_OPEN_V1':6,'AH_CANCEL_V1':6,'GUILD_RESERVE_V1':6}
leader,seller,buyer,*others=owners.read_text().splitlines()
stock={(r['owner_uuid'],r['material_id']):r['quantity'] for r in after['material_balances'] if r['quantity']}
guild=next(r['guild_id'] for r in after['players'] if r['uuid']==leader)
assert {r['uuid'] for r in after['players'] if r['guild_id']==guild}=={leader,seller,buyer}
assert stock=={(leader,'guild/'+guild.split(':')[3]+'/stone_t3'):6,(seller,'stone_t3'):4}
assert {r['uuid']:r['gold'] for r in after['players'] if r['gold']}=={buyer:150}
log=(sample/'fit.log').read_text(errors='replace')
assert 'survey-error' not in log and 'joined the game' not in log and 'All dimensions are saved' in log
assert log.count('survey-ended summit 24 receipts')==1
matches=re.findall(r'history-ok (\w+) entries=(\d+) pages=(\d+) buttons=(\d+)',log)
assert matches==[('TRADE','12','3','4'),('AUCTION','6','2','2'),('VAULT','6','2','2')],matches
assert digest(sample/'ran-AshenRPG.jar')==digest(base/'target/AshenRPG.jar')
assert digest(sample/'ReceiptPageProbe.java')==digest(Path('tools/m5/ReceiptPageProbe.java'))
report=dict(scope='Paper 1.21.4 services and Adventure JSON, synthetic sessions. No player command dispatch or client.',
            checks=matches,columns=['channel','entries','pages','buttons'],actions=counts,balances=result,
            files={f.as_posix():digest(f) for f in [seed,owners,db,sample/'fit.log',sample/'ReceiptPageProbe.java',
                sample/'ran.jar',sample/'ran-AshenRPG.jar',Path('tools/m4/economy_reconcile.py'),Path(__file__).relative_to(Path.cwd())]})
with Path('review/m4/history-pages-paper.json').open('x') as f:
    json.dump(report,f,indent=2)
print(result,matches)
