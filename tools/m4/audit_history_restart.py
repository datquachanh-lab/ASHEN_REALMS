"""Compare the two closed copies of the Paper economy test, including the full receipt ledger."""
from economy_reconcile import digest, snapshot, audit
from pathlib import Path
from collections import Counter
from contextlib import closing
import sqlite3, json, re

assert __debug__
root=Path('.runtime_sandbox/m4_townwalk40')
first,last=[root/('summit-history0'+n) for n in '12']
ref=json.loads(Path('review/m4/history-pages-paper.json').read_bytes())
seed=Path('.runtime_sandbox/m4_trade/gate-input/fixture.db')
original=snapshot(seed,ref['files'][seed.as_posix()])
a,b=[d/'ran-AshenRPG/ashen_realms.db' for d in (first,last)]
before=snapshot(a,ref['files'][a.as_posix()])
after=snapshot(b,digest(b))
result=audit(original,after,before)
assert result==ref['balances']
assert digest(last/'ran-AshenRPG.jar')==digest(first/'ran-AshenRPG.jar')==ref['files'][(first/'ran-AshenRPG.jar').as_posix()]
assert digest(last/'ReceiptPageProbe.java')==digest(Path('tools/m5/ReceiptPageProbe.java'))
log=(last/'fit.log').read_text(errors='replace')
assert 'survey-error' not in log and 'joined the game' not in log and 'All dimensions are saved' in log
assert log.count('replay-only 24 sealed entries')==log.count('survey-ended summit 24 receipts')==1
assert [list(x) for x in re.findall(r'history-ok (\w+) entries=(\d+) pages=(\d+) buttons=(\d+)',log)]==ref['checks']
def tables(path):
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        return {name:Counter(c.execute('SELECT * FROM "'+name.replace('"','""')+'"'))
                for name, in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
one,two=tables(a),tables(b)
assert one.keys()==two.keys()
changed=[k for k in one if one[k]!=two[k]]
assert changed==['players'],changed
old={r['uuid']:r for r in before['players']}
new={r['uuid']:r for r in after['players']}
assert old.keys()==new.keys() and len(old)==5
timestamps={}
for uid,row in old.items():
    assert row.keys()==new[uid].keys()
    assert {k for k in row if row[k]!=new[uid][k]}=={'updated_at'}
    assert row['updated_at']<new[uid]['updated_at']
    timestamps[uid]=[row['updated_at'],new[uid]['updated_at']]
assert before['item_tx_ledger']==after['item_tx_ledger']
report=dict(scope='Second isolated Paper startup. Synthetic sessions, no client, no new transaction.',
            tables=len(one),changes=changed,players_updated_at=timestamps,ordered_receipts=len(after['item_tx_ledger']),checks=ref['checks'],
            files={f.as_posix():digest(f) for f in [a,b,last/'fit.log',last/'ReceiptPageProbe.java',
                last/'ran.jar',last/'ran-AshenRPG.jar',last/'classes/sealed.txt',Path('tools/m5/summit_hunt.py')]})
with Path('review/m4/history-pages-restart.json').open('x') as f:json.dump(report,f,indent=2)
print(report['tables'],report['ordered_receipts'],report['checks'])
