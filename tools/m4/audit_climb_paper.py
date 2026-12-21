"""Only read snapshots after both Paper processes stop."""
import hashlib,json,re,sqlite3
from pathlib import Path
from contextlib import closing
if not __debug__:raise RuntimeError('assertions required')
base=Path('.runtime_sandbox/m4_forgeproof')
play=base/'climb'
server=play/'server'
proof=Path('review/m4/climb-sqlite.json')
data=json.loads(proof.read_bytes())
source=base/'climb-b/run/floor-7.db'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for p,h in data['hashes'].items(): assert sha(Path(p))==h,p
assert sha(base/'target/AshenRPG.jar')==sha(server/'plugins/AshenRPG.jar')
files=[proof,source,server/'paper-1.21.4.jar',server/'plugins/AshenRPG.jar',server/'plugins/ClimbProbe.jar',
       Path('review/m4/probe/ClimbProbe.java'),Path('tools/m4/run_surge.py'),Path('tools/m4/audit_climb_paper.py')]
def read(p):
    assert not list(p.parent.glob(p.name+'-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        c.row_factory=sqlite3.Row
        return {name:[dict(r) for r in c.execute('select * from "' + name.replace('"','""') + '" order by rowid')]
                for name, in c.execute("select name from sqlite_master where type='table'")}
snap=read(source)
rows=snap['item_tx_ledger']
clears=[json.loads(r['payload_json'])['kill'] for r in rows if r['action']=='VALTHERA_QUEST_V1' and r['request_key'].endswith('/guardian')]
loot={json.loads(r['payload_json'])['kill']['encounter']:r['tx_id'] for r in rows if r['action']=='VALTHERA_MATERIALS_V1'}
assert len(clears)==7 and len(loot)==data['kills']
expected=[(str(n),loot[k['encounter']],str(data['floors'][-1]['balance'])) for n,k in enumerate(clears,1)]
runs=[]
for name,warm,p in [('paper.log','false',play/'after-first.db'),('restart.log','true',server/'plugins/AshenRPG/ashen_realms.db')]:
    log=play/name
    files.extend([p,log])
    text=log.read_text(encoding='utf8',errors='replace')
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text and 'climb-failed' not in text
    assert text.count('All dimensions are saved')==1 and text.count('climb-verified warm='+warm+' exits=7 finale=true')==1
    seen=re.findall(r'climb-proof (\d+) ([\w-]+) (\d+)',text)
    assert seen==expected,(seen,expected)
    errors=[s for s in text.splitlines() if 'ERROR]:' in s]
    assert all('Failed to request yggdrasil public key' in l for l in errors)
    now=read(p)
    assert now==snap,[k for k in snap if snap[k]!=now.get(k)]
    runs.append(dict(log=name,exits=7,finale=True,firstGuardian=seen,errors=errors))
print(json.dumps(dict(scope='Read-only Paper service checks on a copy of the offline journey. No gameplay or portal traversal.',
    tables={k:len(v) for k,v in snap.items()},runs=runs,hashes={p.as_posix():sha(p) for p in files}),indent=2))
