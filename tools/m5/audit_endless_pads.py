"""Compare both Summit staging sessions and independently check that the stored vote and ledger were preserved."""
import sqlite3, json, re
from pathlib import Path
from collections import Counter
from contextlib import closing
from hashlib import sha256

assert __debug__
def digest(p):return sha256(p.read_bytes()).hexdigest()
def state(p):
    assert not list(p.parent.glob(p.name+'-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
        return {k:Counter(db.execute('SELECT * FROM "'+k.replace('"','""')+'"'))
                for k, in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}

base=Path('.runtime_sandbox/m4_townwalk41')
origin=Path('.runtime_sandbox/m4_endless/chamber3/server/plugins/AshenRPG/ashen_realms.db')
assert digest(origin)=='662615924a5150febe4452b93ce5e9b01a27316fb6954cd9ff71ab15f464e069'
baseline=state(origin)
assert len(baseline)==16
evidence={'scope':'Actual blocks and mode decisions on Paper, synthetic locations. No player input or admission.',
          'tables':len(baseline),'hashes':{},'pads':{}}
files=[origin,base/'target/AshenRPG.jar',Path('tools/m5/EndlessPadProbe.java'),Path('tools/m5/summit_hunt.py')]
for mode in ('closed','open'):
    run=base/('summit-pad'+mode)
    db=run/'ran-AshenRPG/ashen_realms.db'
    config=run/'ran-AshenRPG/config.yml'
    assert (b'endless-tower: true' in config.read_bytes())==(mode=='open')
    assert state(db)==baseline
    assert digest(run/'ran-AshenRPG.jar')==digest(files[1])
    assert digest(run/'EndlessPadProbe.java')==digest(files[2])
    log=(run/'fit.log').read_text(errors='replace')
    assert 'survey-error' not in log and 'joined the game' not in log and 'All dimensions are saved' in log
    assert log.count('survey-ended summit 35 pads')==1
    rows=re.findall(r'pad-ok (\S+) (-?\d+) (-?\d+) (-?\d+) (\w+) (\w+)',log)
    assert len(rows)==35 and len(set(r[:4] for r in rows))==35
    assert len(set(r[0] for r in rows))==7
    for world in set(r[0] for r in rows):
        cells=sorted((int(x),int(y),int(z),mat,kind) for w,x,y,z,mat,kind in rows if w==world)
        assert len(cells)==5 and len(set(r[1:3] for r in cells))==1
        assert [r[0] for r in cells]==list(range(cells[2][0]-2,cells[2][0]+3))
        for i,cell in enumerate(cells):
            assert (cell[3]=='CRYING_OBSIDIAN')==(i==2)
            assert cell[4]==('NORMAL' if i!=2 else 'ENDLESS' if mode=='open' else 'CLOSED')
    evidence['pads'][mode]=rows
    files.extend([db,config,run/'fit.log',run/'ran.jar'])
assert [r[:5] for r in evidence['pads']['closed']]==[r[:5] for r in evidence['pads']['open']]
evidence['hashes']={f.as_posix():digest(f) for f in files}
with Path('review/m5/summit05/endless-pads.json').open('x') as f:json.dump(evidence,f,indent=2)
print('verified 70 pad decisions, 16 tables per run')
