"""Compare both refuge runs against the original M4 sandbox fixture."""
import hashlib, json, re, sqlite3
from contextlib import closing
from pathlib import Path

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_return")
play=base/"refuge-flat"
server=play/"server"
seed=base.parent/"m4_heritage/gate-input/fixture.db"
jar=base/"target/AshenRPG.jar"
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
prior=json.loads(Path('review/m4/return-paper.json').read_text(encoding='utf-8-sig'))
for path in [seed,jar]:
    assert digest(path)==prior['hashes'][path.as_posix()]
assert digest(jar)==digest(server/'plugins/AshenRPG.jar')
def snapshot(p):
    assert not list(p.parent.glob(p.name+"-*"))
    with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as c:
        assert c.execute("pragma integrity_check").fetchone()==("ok",)
        return {k:sorted(c.execute('select * from "' + k.replace('"','""') + '"'),key=repr)
                for k, in c.execute("select name from sqlite_master where type='table'")}
first=play/'after-first.db'
last=server/'plugins/AshenRPG/ashen_realms.db'
assert snapshot(seed)==snapshot(first)==snapshot(last)
initial=base/'refuge/paper.log'
failed=initial.read_text(errors='replace')
assert 'refuge-failed' in failed and 'unexpected terrain' in failed and 'All dimensions are saved' in failed
files=[seed,first,last,jar,initial,server/'plugins/RefugeProbe.jar',Path('review/m4/probe/RefugeProbe.java')]
expected='floor_01_valthera floor_02_sylvaris floor_03_khaz_drumm floor_04_drakgor floor_05_noctharis floor_06_draconis floor_07_aetherion world_eternal_nexus'.split()
runs=[]
for name,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/name
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1
    assert text.count('refuge-verified warm='+warm+' restored=27')==1
    assert 'java.sql.SQLException:' not in text and 'refuge-failed' not in text
    assert re.findall(r'refuge-row (\w+) checks=12',text)==expected
    runs.append(dict(log=path.as_posix(),cases=len(expected)*12,restored=27,errors=[s for s in text.splitlines() if 'ERROR]:' in s]))
print(json.dumps(dict(scope='Paper sanctuary lookup only, zero players, first harness stopped on dirt',worlds=expected,
                      delta='no SQLite row changes',runs=runs,hashes={p.as_posix():digest(p) for p in files}),indent=2))
