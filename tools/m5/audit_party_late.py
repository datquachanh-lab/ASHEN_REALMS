"""Read-only checks for the scheduled mailbox cases. Do not open any live database."""
import json, re, sqlite3
from pathlib import Path
from hashlib import sha256
from contextlib import closing
from collections import Counter

assert __debug__
def digest(f): return sha256(f.read_bytes()).hexdigest()

def rows(path):
    assert not list(path.parent.glob(path.name+'-*'))
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        return {name:Counter(db.execute('select * from "'+name.replace('"','""')+'"'))
                for name, in db.execute("select name from sqlite_master where type='table'")}

base=Path('.runtime_sandbox/m4_townwalk42')
run=base/'summit-late01'
season=Path('.runtime_sandbox/m4_endless/chamber3/server')
seed=season/'plugins/AshenRPG/ashen_realms.db'
sample=run/'ran-AshenRPG/ashen_realms.db'
baseline=json.loads(Path('review/m5/summit05/party-stage.json').read_text())['hashes']
jar=base/'target/AshenRPG.jar'
for f in [seed,jar,season/'owners.txt']:
    assert digest(f)==baseline[f.as_posix()]
assert digest(jar)==digest(run/'ran-AshenRPG.jar')
assert digest(season/'owners.txt')==digest(run/'classes/council-owners.txt')
assert not sample.samefile(seed)
before=rows(seed)
assert len(before)==16 and before==rows(sample)
log=run/'fit.log'
text=log.read_text(encoding='utf-8',errors='replace')
assert 'survey-error' not in text and 'joined the game' not in text and 'All dimensions are saved' in text
assert text.count('survey-ended summit 7 mailbox cases')==1
events=re.findall(r'\[PartyLateProbe\] mailbox-ok (\w+) invoked=(\d+) accepted=(\d+) age=(\d+)',text)
expected={'NORMAL':(1,1),'REFORM':(1,0),'TRANSFER':(0,0),'RECONNECT':(0,0),
          'SIGNUP':(1,0),'DUPLICATE':(2,1),'WORLD_RETURN':(0,0)}
assert len(events)==len(expected) and {name:(int(i),int(a)) for name,i,a,t in events}==expected
assert all(0<=int(t)<100 for name,i,a,t in events)
probe=Path('tools/m5/PartyLateProbe.java')
assert digest(probe)==digest(run/probe.name)
files=[seed,sample,jar,probe,Path('tools/m5/summit_hunt.py'),log,run/'ran.jar',run/'ran-AshenRPG/config.yml']
result=dict(scope='Paper combat mailbox and real async season reads, isolated synthetic visits and parties. Duplicate post deliberately injected. No player, command or message delivery.',
            cases={name:dict(invoked=int(i),accepted=int(a),elapsedTicks=int(t)) for name,i,a,t in events},
            unchangedTables=len(before),hashes={p.as_posix():digest(p) for p in files})
with Path('review/m5/summit05/party-late.json').open('x',newline='\n') as out:
    json.dump(result,out,indent=2)
print('7 verified cases, 16 unchanged tables')
