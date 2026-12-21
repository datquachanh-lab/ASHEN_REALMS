"""Read-only verification of the two stopped packstack sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_forgewallet")
play=base/"packstack"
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
import zipfile
assert hashlib.sha256(jar.read_bytes()).hexdigest()=='d99afb12229528ab65fbf464221ed08f0783f2f69763ac1e0b0219f8def81002'
with zipfile.ZipFile(jar) as z:
    for f in (base/'target/classes').rglob('*.class'):
        assert f.read_bytes()==z.read(f.relative_to(base/'target/classes').as_posix())
focused=[ET.parse(p).getroot() for p in (base/'focused-xml').glob('TEST-*.xml')]
assert sum(len(s.findall('testcase')) for s in focused)==252
assert not any(s.findall('.//'+t) for s in focused for t in ('failure','error','skipped'))
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[252,1877]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1877
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
assert len(suites)==253
files=[jar,db,seed,first,*logs,server/"plugins/PackstackProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/PackstackProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),Path(__file__).relative_to(Path.cwd())]
assert {p.name:p.read_bytes() for p in xml}=={p.name:p.read_bytes() for p in (base/'regression-xml').glob('TEST-*.xml')}
files.extend([server/'owners.txt',Path('tools/m4/run_surge.py')])
assert len(set((server/'owners.txt').read_text().splitlines()))==7
plugin=server/'plugins/ValtheraVisuals.jar'
assert plugin.read_bytes()==(play/'ValtheraVisuals.jar').read_bytes()
src=Path('tools/m4/visuals')
with zipfile.ZipFile(plugin) as z:
    assert z.read('plugin.yml')==(src/'plugin.yml').read_bytes()
files.extend([src/'ValtheraVisuals.java',src/'build.py',src/'plugin.yml',plugin,server/'plugins/BetterModel-2.2.0-paper.jar'])
pin='80e3f8b337088b83ce2f917fc9f5a026016a616394a73bda321df5f3465640de'
bundle=server/'plugins/BetterModel/build.zip'
regalia=server/'plugins/AshenRPG/AshenRoyalRegalia.zip'
files.extend([src/'TowerPack.java',bundle,regalia,server/'paper-1.21.4.jar'])
assets=[]
sha1={}
for pack,expected in [(regalia,'9bf1f28849485195ee3825d5d695aa92d8bdf8f8aeda2a100f85f93acfc58c10'),(bundle,pin)]:
    assert hashlib.sha256(pack.read_bytes()).hexdigest()==expected
    sha1[pack.relative_to(server).as_posix()]=hashlib.sha1(pack.read_bytes()).hexdigest()
    with zipfile.ZipFile(pack) as z:
        assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
        meta=json.loads(z.read('pack.mcmeta'))
        assert meta['pack']['pack_format']==46 and 'filter' not in meta
        active={n for n in z.namelist() if n.startswith('assets/') and not n.endswith('/')}
        entries=meta.get('overlays',{}).get('entries',[])
        assert len(entries)==int(pack==bundle)
        for item in entries:
            assert item['formats']==[46,99] and item['directory']=='bettermodel_modern'
            prefix=item['directory']+'/'
            active.update(n[len(prefix):] for n in z.namelist() if n.startswith(prefix+'assets/') and not n.endswith('/'))
        assert active and all(n==n.lower() for n in active)
        assets.append(active)
assert not assets[0]&assets[1]
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    for marker in ['All dimensions are saved','Verified tower models: 161','R4 local enabled, 28 skins loaded',
                   'Local tower pack verified '+pin,'packstack-verified warm='+warm+' checks=82','packstack-finished']:
        assert text.count(marker)==1,marker
    assert 'java.sql.SQLException:' not in text and 'packstack-failed' not in text
    assert 'schema v4' in text and 'ValtheraVisuals (0.3)' in text
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    rows=re.findall(r'packstack-state first=(\w+) other=(\w+)',text)
    assert rows==[(a,b) for a in ['regalia','tower'] for b in ['DECLINED','FAILED_DOWNLOAD','INVALID_URL','FAILED_RELOAD','DISCARDED']]
    assert re.findall(r'packstack-bytes (\S+) ([a-f0-9]+)',text)==list(sha1.items())
    errors=[line for line in text.splitlines() if 'ERROR]:' in line]
    assert all('Failed to request yggdrasil public key' in l for l in errors)
    runs.append(dict(log=log,checks=82,events=rows,errors=errors))
print(json.dumps(dict(scope='Loopback HTTP bytes on Paper. Synthetic player status and quit events. No login, visual or client verification.',
    sha1=sha1,active_assets=dict(zip(['regalia','tower'],map(len,assets))),collisions=sorted(assets[0]&assets[1]),
    tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
