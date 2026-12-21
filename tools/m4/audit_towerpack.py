"""Read-only verification of the two stopped guardlevel sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_guardlevel")
play=base/"towerpack"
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
files=[jar,db,seed,first,*logs,server/"plugins/TowerpackProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/TowerpackProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),Path(__file__).relative_to(Path.cwd())]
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
check=base/'tower-check/check.log'
files.extend([src/'TowerPack.java',bundle,check,Path('review/m4/probe/TowerPackCheck.java')])
assert check.read_text(encoding='utf-16').strip()=='tower-pack-verified '+pin if check.read_bytes().startswith(b'\xff\xfe') else check.read_text().strip()=='tower-pack-verified '+pin
assert hashlib.sha256(bundle.read_bytes()).hexdigest()==pin
with zipfile.ZipFile(bundle) as z:
    assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
    meta=json.loads(z.read('pack.mcmeta'))
    assert meta['pack']['pack_format']==46
    root='bettermodel_modern/'
    assert meta['overlays']['entries'][0]['directory']+'/'==root
    names=set(z.namelist())-{'pack.mcmeta','pack.png'}
    assert all(n.startswith(('assets/bettermodel/',root+'assets/bettermodel/')) for n in names)
    dispatch=json.loads(z.read(root+'assets/bettermodel/items/bm_models.json'))['model']
    refs={a.split(':')[1] for a in re.findall(r'"(bettermodel:modern_item/[^"]+)"',json.dumps(dispatch))}
    assert len(refs)==6683
    for ref in refs:
        model=json.loads(z.read(root+'assets/bettermodel/models/'+ref+'.json'))
        for tex in model['textures'].values():
            assert tex.startswith('bettermodel:item/') and 'assets/bettermodel/textures/'+tex.split(':')[1]+'.png' in names
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('towerpack-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'towerpack-failed' not in text
    assert 'Cannot display' not in text and 'ValtheraVisuals (0.3)' in text
    assert text.count('Local tower pack verified '+pin)==1
    rows=re.findall(r'towerpack-state (\w+)',text)
    assert rows==['DECLINED','FAILED_DOWNLOAD','INVALID_URL','FAILED_RELOAD','DISCARDED']
    assert text.count('schema v4')>=1
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert all('Failed to request yggdrasil public key' in l for l in text.splitlines() if 'ERROR]:' in l)
    runs.append(dict(log=log,rows=rows,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Paper localhost HTTP bytes vs generated BetterModel pack. Player callbacks synthetic. No Minecraft client.',
    parts=len(refs),sha1=hashlib.sha1(bundle.read_bytes()).hexdigest(),
    focused=108,regression=1849,suites=len(suites),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
