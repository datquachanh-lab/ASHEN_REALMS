"""Read-only verification of the two stopped dawnservice sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_dawnservice")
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
assert sum(len(s.findall('testcase')) for s in focused)==220
assert not any(s.findall('.//'+t) for s in focused for t in ('failure','error','skipped'))
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[220,1863]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1863
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
assert len(suites)==250
for report in [focused,suites]:
    assert {c.get('name') for s in report for c in s.findall('testcase')} >= {
        'servicesRespectMapOverridesWithoutEnteringQuestChain(Path)','localOnlyReadNoSpendOrReceipt(Path)','rejectsAbsentOrStaleGeneration(Path)'}
files=[jar,db,seed,first,*logs,server/"plugins/DawnserviceProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/DawnserviceProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),Path(__file__).relative_to(Path.cwd())]
assert {p.name:p.read_bytes() for p in xml}=={p.name:p.read_bytes() for p in (base/'regression-xml').glob('TEST-*.xml')}
files.extend([server/'owners.txt',Path('tools/m4/run_surge.py')])
assert len(set((server/'owners.txt').read_text().splitlines()))==7
book=Path('review/m4/grade-book.json')
files.append(book)
expected={(d['world'],n['id']):n['pos'] for d in json.loads(book.read_bytes())['floors'] for n in d['npc']
          if d['floor']==1 and n['role']!='WAYSTONE_PORTAL'}
owners=(server/'owners.txt').read_text().splitlines()
balances=[]
with closing(sqlite3.connect(seed.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
    for owner in owners:
        [(gold,gen)]=c.execute('SELECT gold,generation_id FROM players JOIN character_generations USING(uuid) WHERE uuid=?',(owner,))
        assert gen==1
        stock=dict(c.execute('SELECT material_id,quantity FROM material_balances WHERE owner_uuid=? AND owner_generation_id=?',(owner,gen)))
        balances.append((owner,str(gold),*(str(stock.get(k,0)) for k in ['mat_floor_01','mat_floor_02','stone_t1'])))
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('dawnservice-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'dawnservice-failed' not in text
    rows=re.findall(r'dawnservice-row (\w+) (\w+) (ABSENT|-?\d+,-?\d+,-?\d+)',text)
    assert len(rows)==5 and {r[:2] for r in rows}==set(expected)
    for world,npc,point in rows:
        assert point!='ABSENT'
        coords=list(map(int,point.split(',')))
        assert all(abs(a-b)<=m for a,b,m in zip(expected[world,npc],coords,[3,2,3]))
        assert text.count('dawnservice-state '+npc+' valid=true persistent=false ai=false collidable=false invulnerable=true ')==1
    assert re.findall(r'dawnservice-wallet ([a-f0-9-]+) (\d+) (\d+) (\d+) (\d+)',text)==balances
    assert text.count('dawnservice-finished')==1
    assert text.count('schema v4')>=1
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert all('Failed to request yggdrasil public key' in l for l in text.splitlines() if 'ERROR]:' in l)
    if runs:assert runs[0]['rows']==rows
    runs.append(dict(log=log,rows=rows,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Paper Dawnwatch refresh with synthetic viewers. Actual villagers and read-only wallet calls for fixture owners. No client, trades, clicks or guild operations.',
    walletColumns=['owner','gold','iron','moss','stones'],wallets=balances,columns=['world','npc','feet'],
    focused=220,regression=1863,suites=len(suites),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
