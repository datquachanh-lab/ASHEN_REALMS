"""Verify real portal contacts in both cleanly stopped Paper runs against the locked boundary build."""
from pathlib import Path
import hashlib,json,re,sqlite3,uuid
from contextlib import closing

if not __debug__:raise RuntimeError("assertions required")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot(p):
    assert p.is_file() and not list(p.parent.glob(p.name+'-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute("PRAGMA integrity_check").fetchone()==("ok",)
        return {k:sorted(c.execute('SELECT * FROM "' + k.replace('"','""') + '"'),key=repr)
                for k, in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
base=Path('.runtime_sandbox/m4_boundary')
play=base/'crossing'
server=play/'server'
jar=base/'target/AshenRPG.jar'
proof=Path('review/m4/boundary-paper.json')
earlier=json.loads(proof.read_text())
assert sha(jar)==earlier['hashes'][jar.as_posix()]=='bdb94a1bb5fc3062907df47245addc220163d5b1025910179fca667e27b718da'
assert sha(server/'plugins/AshenRPG.jar')==sha(jar)
paths=[proof,jar,server/'plugins/CrossingProbe.jar',Path('review/m4/probe/CrossingProbe.java'),server/'server.properties']
for name in ('paper-1.21.4.jar','plugins/BetterModel-2.2.0-paper.jar','plugins/ValtheraVisuals.jar'):
    assert sha(server/name)==earlier['hashes'][(base/'play/server'/name).as_posix()]
    paths.append(server/name)
dbs=[base/'gate-input/fixture.db',play/'after-first.db',server/'plugins/AshenRPG/ashen_realms.db']
paths.extend(dbs)
before=snapshot(dbs[0])
assert len(before)==16 and before==snapshot(dbs[1])==snapshot(dbs[2])
native=set()
for row in earlier['runs'][0]:
    if 'boundary-host ' in row:
        world,model,uid=row.split('boundary-host ')[1].split()
        native.add((world,model))
assert len(native)==161
worlds={w for w,m in native}
assert len(worlds)==7
seen=set()
runs=[]
for mode,file in [('false','paper.log'),('true','restart.log')]:
    log=play/file
    paths.append(log)
    text=log.read_text(encoding='utf8')
    assert 'All dimensions are saved' in text and 'crossing-failed' not in text and 'Could not pass event' not in text
    assert text.count('crossing-verified warm='+mode+' contacts=14 denied=7 passed=7')==1
    matches=re.findall(r'crossing-sample (\w+) (\w+) native=([\da-f-]+) vanilla=([\da-f-]+) nether=world_nexus_nether',text)
    assert len(matches)==7 and {r[0] for r in matches}==worlds
    for w,m,h,v in matches:
        assert (w,m) in native
        p=server/'plugins/BetterModel/models'/(m+'.bbmodel')
        assert sha(p)==next(line.split()[2] for line in Path('src/main/resources/config/mob_models.sha256').read_text().splitlines() if line.split()[1]==m)
        paths.append(p)
        for uid in (uuid.UUID(h),uuid.UUID(v)):
            assert uid not in seen
            seen.add(uid)
    runs.append([row for row in text.splitlines() if 'crossing-' in row or 'ERROR]:' in row])
assert len(seen)==28
print(json.dumps(dict(scope='Paper physical Nether portal, one native host and one Vanilla Husk per floor per boot. Placed inside portal, no pathfinding, clients or combat.',
    tables_unchanged=len(before),distinct_entities=len(seen),runs=runs,hashes={p.as_posix():sha(p) for p in paths}),indent=2))
