"""Read-only verification of the two stopped fieldexit sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_fieldexit")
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
assert sum(len(s.findall('testcase')) for s in focused)==244
assert not any(s.findall('.//'+t) for s in focused for t in ('failure','error','skipped'))
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[244,1872]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1872
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
assert len(suites)==253
for report in [focused,suites]:
    assert {c.get('name') for s in report for c in s.findall('testcase')} >= {
        'homeFromEveryFieldAndNoEarlyHandIn(Path)','lightsLeadHomeWithoutCrossingReturnGate(Path)','returnFromHuntingGroundsAndAllWaitingPads(Path)'}
files=[jar,db,seed,first,*logs,server/"plugins/FieldexitProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/FieldexitProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),Path(__file__).relative_to(Path.cwd())]
assert {p.name:p.read_bytes() for p in xml}=={p.name:p.read_bytes() for p in (base/'regression-xml').glob('TEST-*.xml')}
files.extend([server/'owners.txt',Path('tools/m4/run_surge.py')])
assert len(set((server/'owners.txt').read_text().splitlines()))==7
book=Path('review/m4/grade-book.json')
files.append(book)
expected=set()
for floor in json.loads(book.read_bytes())['floors']:
    city=tuple(floor['city'][::2])
    for z in floor['zones']:
        x,t=z['center']
        for sign in [-1,1]:expected.add((floor['world'],'field-'+str(z['zone']),x+sign*20,t,2.1,*city))
    for a in floor['minis']:
        for label,p in [('pad',a['stand']),('boss',a['boss'])]:
            for step in [1.,2.1,2.8]:expected.add((floor['world'],label+'-'+a['id'],p[0],p[2],step,*city))
assert len(expected)==252
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('fieldexit-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'fieldexit-failed' not in text
    rows=[]
    for row in re.findall(r'fieldexit-row ([^\r\n]+)',text):
        world,tag,x,z,step,tick,cx,cz=row.split()
        assert 0<int(tick)<20000 and int(tick)%10==0
        rows.append([world,tag,int(x),int(z),float(step),int(cx),int(cz),int(tick)])
    assert len(rows)==252 and {tuple(r[:-1]) for r in rows}==expected
    assert text.count('fieldexit-finished')==1
    assert text.count('schema v4')>=1
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert all('Failed to request yggdrasil public key' in l for l in text.splitlines() if 'ERROR]:' in l)
    if runs:assert runs[0]['rows']==rows
    runs.append(dict(log=log,rows=rows,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Paper V4, server lamp and trail sampler. Synthetic positions, no client, terrain or actual movement.',
    columns=['world','start','x','z','step','cityX','cityZ','ticks'],focused=244,regression=1872,suites=len(suites),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
