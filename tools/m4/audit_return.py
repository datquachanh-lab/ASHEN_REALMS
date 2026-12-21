"""Read-only verification of the V4 saved tower access."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_return")
play=base/"play"
server=play/"server"
seed=base.parent/"m4_heritage/gate-input/fixture.db"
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
owners_set=set(seed.with_name('owners.txt').read_text().splitlines())
def compare(a,b):
    assert a.keys()==b.keys()
    assert all(a[k]==b[k] for k in a if k!='players')
    expected={r['uuid']:r for r in a['players']}
    assert set(expected)=={r['uuid'] for r in b['players']} and len(expected)==len(b['players'])==len(a['players'])
    assert owners_set<=expected.keys()
    for row in b['players']:
        orig=expected[row['uuid']]
        if row['uuid'] in owners_set:
            assert row['updated_at']>orig['updated_at'] and row==dict(orig,updated_at=row['updated_at'])
        else:assert row==orig
intermediate=snapshot(first)
compare(before,intermediate)
compare(intermediate,after)
reports=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
assert sum(len(r.findall('testcase')) for r in reports)==1812
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/ReturnProbe.java'),play/'server/plugins/ReturnProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[485,1812]):
    text=file.read_text(errors='replace')
    assert 'BUILD SUCCESS' in text and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in text
import zipfile
manifest=Path('src/main/resources/config/mob_models.sha256')
files.extend([manifest,server/'motion.txt',Path('tools/m4/motion_assets.py'),Path('tools/m4/model_ownership.py')])
with zipfile.ZipFile(jar) as z:
    assert z.read('config/mob_models.sha256')==manifest.read_bytes()
owners=seed.with_name('owners.txt').read_text().splitlines()
assert len(set(owners))==len(owners)==7
expected=[f"{i} {uid} routes=8 checks=40" for i,uid in enumerate(owners)]
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('return-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'return-failed' not in text
    seen=re.findall(r'return-row (\d+ [\da-f-]+ routes=8 checks=40)',text)
    assert seen==expected
    runs.append(dict(log=path.as_posix(),matched=len(seen),errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
files.extend(Path('src/main/java/com/ashenrealms/rpg/'+p+'.java') for p in [
    'world/TowerPortal','listeners/PlayerConnectionListener','listeners/PaperCombat','listeners/PaperSkills'])
print(json.dumps(dict(scope='Paper V4 synthetic profiles, savedAccess only, 8 routes x 5 conditions, zero logins',
    delta="only players.updated_at of 7 loaded profiles per shutdown",focused=485,regression=1812,suites=len(reports),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
