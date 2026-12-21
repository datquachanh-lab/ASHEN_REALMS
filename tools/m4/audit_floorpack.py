"""Read-only verification of the two stopped guardlevel sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_guardlevel")
play=base/"floorpack"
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
        return {k:sorted(c.execute('select * from "' + k.replace('"','""') + '"'),key=repr)
                for k, in c.execute("select name from sqlite_master where type='table'")}
before=snapshot(seed)
first=play/'after-first.db'
assert snapshot(db)==before==snapshot(first)
import zipfile,sys
assert len(sys.argv)==2 and hashlib.sha256(jar.read_bytes()).hexdigest()==sys.argv[1].lower()
with zipfile.ZipFile(jar) as z:
    for f in (base/'target/classes').rglob('*.class'):
        assert f.read_bytes()==z.read(f.relative_to(base/'target/classes').as_posix())
focused=[ET.parse(p).getroot() for p in (base/'focused-xml').glob('TEST-*.xml')]
assert sum(len(s.findall('testcase')) for s in focused)==108
assert not any(s.findall('.//'+t) for s in focused for t in ('failure','error','skipped'))
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[108,1849]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1849
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
assert len(suites)==247
files=[jar,db,seed,first,*logs,server/"plugins/FloorpackProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/FloorpackProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),Path(__file__).relative_to(Path.cwd())]
assert {p.name:p.read_bytes() for p in xml}=={p.name:p.read_bytes() for p in (base/'regression-xml').glob('TEST-*.xml')}
files.extend([server/'owners.txt',Path('tools/m4/run_surge.py')])
assert len(set((server/'owners.txt').read_text().splitlines()))==7
plugin=server/'plugins/ValtheraVisuals.jar'
assert plugin.read_bytes()==(play/'ValtheraVisuals.jar').read_bytes()
src=Path('tools/m4/visuals')
with zipfile.ZipFile(plugin) as z:
    assert z.read('plugin.yml')==(src/'plugin.yml').read_bytes()
files.extend([src/'ValtheraVisuals.java',src/'build.py',src/'plugin.yml',plugin,server/'plugins/BetterModel-2.2.0-paper.jar'])
expected=['valthera','sylvaris','khaz_drumm','drakgor','noctharis','draconis','aetherion']
hosts=set()
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('floorpack-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'floorpack-failed' not in text
    assert 'Cannot display' not in text and 'ValtheraVisuals (0.2)' in text
    rows=re.findall(r'floorpack-row (\d+) (\w+) ([0-9a-f-]+) preserved=6',text)
    assert [r[0] for r in rows]==list('1234567') and len(set(r[1] for r in rows))==7
    for n,w,u in rows:
        assert w=='floor_0'+n+'_'+expected[int(n)-1],w
        assert u not in hosts
        hosts.add(u)
    assert text.count('schema v4')>=1
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert all('Failed to request yggdrasil public key' in l for l in text.splitlines() if 'ERROR]:' in l)
    runs.append(dict(log=log,rows=rows,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Real Paper worlds, Husk hosts and BetterModel trackers. Synthetic Player sessions and pack status callbacks. No client or pack delivery.',
    columns=['floor','world','host'],
    focused=108,regression=1849,suites=len(suites),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
