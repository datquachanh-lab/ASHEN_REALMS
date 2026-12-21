"""Read-only verification of the two stopped quest path sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_scroll")
play=base/"play"
server=play/"server"
seed=base/"gate-input/fixture.db"
db=server/"plugins/AshenRPG/ashen_realms.db"
jar=base/"target/AshenRPG.jar"
assert jar.read_bytes()==(server/"plugins/AshenRPG.jar").read_bytes()
inputs=[p for p in Path("src").rglob("*") if p.is_file()]+[Path("pom.xml")]
assert all(p.read_bytes()==(base/p).read_bytes() for p in inputs)
def snapshot(p):
    assert not list(p.parent.glob(p.name+"-*"))
    with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as c:
        assert c.execute("pragma integrity_check").fetchone()==("ok",)
        c.row_factory=sqlite3.Row
        return {k:sorted(map(dict,c.execute('select * from "' + k.replace('"','""') + '"')),key=repr)
                for k, in c.execute("select name from sqlite_master where type='table'")}
before=snapshot(seed)
after=snapshot(db)
first=play/'after-first.db'
assert before==after==snapshot(first)
owners=(base/'gate-input/owners.txt').read_text().splitlines()
assert owners==(server/'owners.txt').read_text().splitlines() and len(set(owners))==len(owners)==5
# reachKey creates one independent, unqualified control for each of the last two stages.
players={r['uuid'] for r in before['players']}
assert len(players)==7 and set(owners)<players
assert {r['owner_uuid'] for r in before['item_tx_ledger']}==set(owners[1:])
reports=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
assert sum(len(r.findall('testcase')) for r in reports)==1797
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/ScrollProbe.java'),play/'server/plugins/ScrollProbe.jar',
       Path('review/m4/probe/ScrollFixture.java'),seed,first,db]
for file,n in zip(files[1:3],[467,1797]):
    text=file.read_text(errors='replace')
    assert 'BUILD SUCCESS' in text and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in text
logs=[]
for name,warm in [('paper.log','false'),('restart.log','true')]:
    p=play/name
    files.append(p)
    text=p.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1
    assert text.count('scroll-verified samples=11 denied=2 warm='+warm)==1 and 'scroll-failed' not in text
    assert re.findall(r'java.sql.SQLException: ([^\r\n]+)',text)==['Stale or exhausted character generation','Quest directory access denied']
    logs.extend(line for line in text.splitlines() if 'scroll-' in line or 'ERROR]:' in line or 'java.sql.SQLException:' in line)
print(json.dumps(dict(scope='Read-only quest journal and localized lines, isolated Paper, 5 synthetic profiles, no client or player commands.',
        focused=467,regression=1797,suites=len(reports),tables={k:len(v) for k,v in before.items()},lines=logs,
        hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
