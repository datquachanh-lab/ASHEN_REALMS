"""Audit the Townwalk42 stage reads on a restored Summit server without restarting Paper."""
import re, json, sqlite3
from pathlib import Path
from collections import Counter
from contextlib import closing
from hashlib import sha256

assert __debug__
def digest(p): return sha256(p.read_bytes()).hexdigest()

def state(p):
    assert not list(p.parent.glob(p.name+'-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
        return {k:Counter(db.execute('SELECT * FROM "'+k.replace('"','""')+'"'))
                for k, in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}

base=Path('.runtime_sandbox/m4_townwalk42')
run=base/'summit-stage02'
source=Path('.runtime_sandbox/m4_endless/chamber3/server')
owners=source/'owners.txt'
seed=source/'plugins/AshenRPG/ashen_realms.db'
sample=run/'ran-AshenRPG/ashen_realms.db'
jar=base/'target/AshenRPG.jar'
assert digest(jar)==digest(run/'ran-AshenRPG.jar')=='538be694713eea4fe745284e3c97af478d520a5c2934ae40d41ce475afb7d511'
assert digest(seed)=='662615924a5150febe4452b93ce5e9b01a27316fb6954cd9ff71ab15f464e069'
assert digest(owners)==digest(run/'classes/council-owners.txt')=='37a017e199bca244c4c2a898a521860be46df05e396fff9d87f14c7038f4e901'
assert not seed.samefile(sample)
baseline=state(seed)
assert len(baseline)==16 and state(sample)==baseline
with closing(sqlite3.connect(seed.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
    numbers=[1+db.execute("select count(*) from item_tx_ledger where action='ENDLESS_V1/sandbox-council' and owner_uuid=? and owner_generation_id=1",(uid,)).fetchone()[0] for uid in owners.read_text().splitlines()]
assert numbers==[1,1,8,8,8,8,8]
log=(run/'fit.log').read_text(encoding='utf-8',errors='replace')
assert 'survey-error' not in log and 'joined the game' not in log and 'All dimensions are saved' in log
rows=re.findall(r'stage-read (\d+) (\d+) Tháp Vô Tận · Vòng (\d+) · Tầng (\d+)/7',log)
assert rows==[(str(i),str(n),str(1+(n-1)//7),'1') for i,n in enumerate(numbers)]
assert log.count('survey-ended summit 21 stage pairs aligned=11 mismatch=10')==1
probe=Path('tools/m5/PartyStageProbe.java')
assert digest(probe)==digest(run/probe.name)
files=[seed,owners,sample,jar,probe,Path('tools/m5/summit_hunt.py'),run/'fit.log',run/'ran.jar',run/'ran-AshenRPG/config.yml']
data=dict(scope='Paper stage service and comparison on seven saved profiles. No clients, party command or live admission.',
          stages=numbers,aligned=11,mismatch=10,unchangedTables=len(baseline),hashes={p.as_posix():digest(p) for p in files})
with Path('review/m5/summit05/party-stage.json').open('x') as f:json.dump(data,f,indent=2)
print('Verified 7 saved profiles, 21 pairs and 16 unchanged tables')
