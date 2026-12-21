"""Read-only verification of the V4 phase two reinforcements."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_flanks")
play=base/"awakening"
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
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/AwakeningProbe.java'),play/'server/plugins/AwakeningProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[481,1808]):
    text=file.read_text(errors='replace')
    assert 'BUILD SUCCESS' in text and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in text
import zipfile
manifest=Path('src/main/resources/config/mob_models.sha256')
files.extend([manifest,server/'motion.txt',Path('tools/m4/motion_assets.py'),Path('tools/m4/model_ownership.py')])
with zipfile.ZipFile(jar) as z:
    assert z.read('config/mob_models.sha256')==manifest.read_bytes()
assert hashlib.sha256(jar.read_bytes()).hexdigest()=='11e16d8fad244cad467780e868d5fa7f01e618dc4596b837e5b3db2a9531f8a4'
runs=[]
from decimal import Decimal, ROUND_HALF_UP
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('awakening-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'awakening-failed' not in text
    sites=re.findall(r'awakening-site (\d+) (\d+) (p2_\S+) (\d+) ([\d.]+) (\d+)',text)
    assert [(int(f),int(n)) for f,n,*_ in sites]==[(f,n) for f in range(1,8) for n in range(1,6)]
    assert len(set(s[2] for s in sites))==7
    for f,n,clip,hp,damage,count in sites:
        first=sites[5*(int(f)-1)]
        assert clip==first[2] and int(count)==(2 if int(n)>=3 else 0)
        assert Decimal(hp)==(Decimal(first[3])*(1+Decimal('.65')*(int(n)-1))).quantize(Decimal(1),rounding=ROUND_HALF_UP)
        assert abs(Decimal(damage)-Decimal(first[4])*(1+Decimal('.15')*(int(n)-1)))<Decimal('1e-7')
    if runs:assert sites==runs[0]['sites']
    runs.append(dict(log=path.as_posix(),sites=sites,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Paper V4 synthetic roster, challenge key checks, direct clock and impact calls with real entities, no player damage',
    columns=['floor','roster','awakening_clip','trial_hp','trial_base_damage','reinforcements'],
    focused=481,regression=1808,suites=len(reports),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
