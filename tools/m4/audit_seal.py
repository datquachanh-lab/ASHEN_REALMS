"""Reconcile seal settlements after Paper shutdown."""
import json, hashlib, sqlite3, uuid
from collections import Counter
from contextlib import closing
from pathlib import Path

import sys
if sys.argv[1:] not in ([],['--divine']):
    raise SystemExit('usage: audit_seal.py [--divine]')
divine=bool(sys.argv[1:])
label='divine' if divine else 'seal'
probe=label.capitalize()+'Probe'
focused,total=(631,1730) if divine else (441,1724)
ending='DIVINE_ASCENSION' if divine else 'ETERNAL_SEAL'
base=Path('.runtime_sandbox/m4_divine2' if divine else '.runtime_sandbox/m4_seal')
server=base/'play/server'
seed=base.parent/'m4_heritage/gate-input/fixture.db'
saved=server/'plugins/AshenRPG/ashen_realms.db'
log=(base/'play/paper.log').read_text(errors='replace').splitlines()
assert any('All dimensions are saved' in s for s in log)
assert any(label+'-verified' in s for s in log) and not any(label+'-failed' in s for s in log)
owners=(server/'owners.txt').read_text().splitlines()
assert len(set(owners))==len(owners)==7
def read(p):
    assert not list(p.parent.glob(p.name+'-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        c.row_factory=sqlite3.Row
        return {k:[dict(r) for r in c.execute('select * from '+k)]
                for k, in c.execute("select name from sqlite_master where type='table'")}
a,b=read(seed),read(saved)
assert a.keys()==b.keys()
for k in a:
    if k not in ('item_tx_ledger',):
        assert sorted(a[k],key=str)==sorted(b[k],key=str),k
old={r['tx_id']:r for r in a['item_tx_ledger']}
new={r['tx_id']:r for r in b['item_tx_ledger']}
assert old.items()<=new.items() and len(new)==len(old)+2
adds=[new[k] for k in new.keys()-old.keys()]
assert all(hashlib.sha256(r['payload_json'].encode()).hexdigest()==r['payload_hash'] and r['state']=='DELIVERED'
    and r['owner_generation_id']==1 and r['delivery_attempt'] is None for r in adds)
assert __debug__
assert all(r['action']=='ETERNAL_VOTE_V1/sandbox-council' for r in adds)
votes=sorted([json.loads(r['payload_json']) for r in adds],key=lambda v:v['position'])
assert votes==[dict(cycle=dict(id='sandbox-council',quorum=2),owner=owners[i],generation=1,position=i+1,choice=ending) for i in range(2)]
import re
warm=(base/'play/restart.log').read_text(errors='replace').splitlines()
assert any('All dimensions are saved' in s for s in warm)
readings=[]
for source,mode in [(log,'false'),(warm,'true')]:
    assert not any(label+'-failed' in s for s in source)
    values=re.findall(label+'-verified warm='+mode+r' base=([0-9.]+) effective=([0-9.]+) surge=false'+(' bridge=true votedTitle=true spectatorTitle=false' if divine else ''),' '.join(source))
    assert len(values)==1
    raw,effective=map(float,values[0])
    assert raw>0 and abs(raw*(1 if divine else 1.05)-effective)<1e-8
    readings.append(values[0])
assert readings[0]==readings[1]
log+=warm
jar=base/'target/AshenRPG.jar'
assert jar.read_bytes()==(server/'plugins/AshenRPG.jar').read_bytes()
inputs=[f for f in Path('src').rglob('*') if f.is_file()]+[Path('pom.xml')]
assert all(f.read_bytes()==(base/f).read_bytes() for f in inputs)
for name,n in [('focused',focused),('regression',total)]:
    raw=(base/(name+'.log')).read_text(errors='replace')
    assert 'BUILD SUCCESS' in raw and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in raw
print(json.dumps(dict(scope='Paper services only. Synthetic profiles. Explicit cold refresh and automatic warm verification. No player input.',
    inputs=len(inputs),focused=focused,regression=total,prior_receipts=len(old),added=len(adds),votes=votes,
    lines=[s for s in log if label+'-' in s or 'Missing data pack' in s or 'ERROR]:' in s],
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (seed,saved,jar,base/'play/paper.log',base/'play/restart.log',
        server/'plugins/AshenRPG/config.yml',server/'plugins'/(probe+'.jar'),Path('review/m4/probe')/(probe+'.java'),
        base/'focused.log',base/'regression.log')}),indent=2))
