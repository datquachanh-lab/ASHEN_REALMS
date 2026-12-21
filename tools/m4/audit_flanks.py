"""Read-only verification of the V4 spawn sites."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_flanks")
play=base/"flanks"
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
assert before==after==snapshot(first)
reports=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
assert sum(len(r.findall('testcase')) for r in reports)==1808
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/FlanksProbe.java'),play/'server/plugins/FlanksProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[481,1808]):
    text=file.read_text(errors='replace')
    assert 'BUILD SUCCESS' in text and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in text
import zipfile
manifest=Path('src/main/resources/config/mob_models.sha256')
files.extend([manifest,server/'motion.txt',Path('tools/m4/motion_assets.py'),Path('tools/m4/model_ownership.py')])
with zipfile.ZipFile(jar) as z:
    assert z.read('config/mob_models.sha256')==manifest.read_bytes()
old=base.parent/'m4_dens'
previous=old/'flanks'
assert hashlib.sha256((previous/'server/plugins/AshenRPG.jar').read_bytes()).hexdigest()=='ee2695864041b974e8a4d1342d1cd67e506219423ce7322d8a97b2e614f4269e'
assert {p.as_posix() for p in inputs if not (old/p).exists() or p.read_bytes()!=(old/p).read_bytes()}=={
    'src/main/java/com/ashenrealms/rpg/listeners/GuardianArena.java',
    'src/test/java/com/ashenrealms/rpg/listeners/GuardianFlanksTest.java'}
files.extend([Path('src/main/java/com/ashenrealms/rpg/listeners/GuardianArena.java'),
              Path('src/test/java/com/ashenrealms/rpg/listeners/GuardianFlanksTest.java'),
              previous/'server/plugins/AshenRPG.jar',previous/'server/plugins/FlanksProbe.jar',
              previous/'after-first.db',previous/'server/plugins/AshenRPG/ashen_realms.db'])
for p in files[-2:]:assert snapshot(p)==before
def probe(folder):
    with zipfile.ZipFile(folder/'server/plugins/FlanksProbe.jar') as z:
        return {f:z.read(f) for f in z.namelist() if f.endswith('.class')}
assert probe(previous)==probe(play) and 'qa/FlanksProbe.class' in probe(play)
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    pair=[]
    for directory in (previous,play):
        path=directory/log
        files.append(path)
        text=path.read_text(encoding='utf8',errors='replace')
        assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
        assert text.count('flanks-verified warm='+warm)==1
        assert 'java.sql.SQLException:' not in text and 'flanks-failed' not in text
        sites=re.findall(r'flanks-site (\d+) (\S+) (\S+) (\d+) (\d+) (-?\d+) (-?\d+)',text)
        assert [s[0] for s in sites]==list('1234567')
        pair.append(sites)
        runs.append(dict(log=path.as_posix(),sites=sites,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
    assert sum(int(s[-2])<0 for s in pair[0])==(7 if warm=='true' else 6)
    assert all(a[:5]==b[:5] and min(map(int,b[-2:]))>=0 for a,b in zip(*pair))
print(json.dumps(dict(scope='Paper V4 GuardianArena.spawn and summon invoked directly with real entities, no players',
    columns=['floor','guardian','reinforcement','guardian_radius','add_radius','min_guardian_gap','add_gap'],
    focused=481,regression=1808,suites=len(reports),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
