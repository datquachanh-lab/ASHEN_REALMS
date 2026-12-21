"""Check the stopped physical registration surface probes and offline tests."""
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import Counter
from contextlib import closing
import hashlib,json,sqlite3,sys,re,zipfile
if not __debug__:raise RuntimeError("assertions required")
rally=sys.argv[1:2]==['--rallyjoin']
if rally:sys.argv.pop(1)
base=Path('.runtime_sandbox/m4_rallyjoin' if rally else '.runtime_sandbox/m4_groundjoin')
play=base/'play'
server=play/'server'
jar=base/'target/AshenRPG.jar'
seed=base.parent/'m4_heritage/gate-input/fixture.db'
doc=Path('review/m4')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot(p):
    assert not list(p.parent.glob(p.name+'-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as c:
        assert c.execute("pragma integrity_check").fetchone()==("ok",)
        c.row_factory=sqlite3.Row
        return {k:sorted(map(dict,c.execute('select * from "' + k.replace('"','""') + '"')),key=repr)
                for k, in c.execute("select name from sqlite_master where type='table'")}
inputs=sorted(p for p in Path('src').rglob('*') if p.is_file())+[Path('pom.xml')]
assert all(p.read_bytes()==(base/p).read_bytes() for p in inputs)
assert set(inputs)=={p.relative_to(base) for p in (base/'src').rglob('*') if p.is_file()}|{Path('pom.xml')}
assert digest(seed)=='5567953ba899ee1acfe681fc9472d85c932081b376fd22d9261b8abe816bab2f'
files=[seed,jar,base/'package.log',doc/'probe/GroundjoinProbe.java',doc/'probe/BossHealthProbe.java',Path('tools/m4/run_surge.py'),Path('tools/m4/audit_groundjoin.py')]
previous=base.parent/'m4_trialseal'
assert digest(previous/'target/AshenRPG.jar')=='27ea3000ace44beb020c3c34abe7fdf6ae1e923e6d240514def3119e0a469f6a'
changed=[p for p in inputs if not (previous/p).is_file() or p.read_bytes()!=(previous/p).read_bytes()]
assert sorted(p.name for p in changed)==sorted(['AshenCommand.java','GuardianArena.java','GuardianSignup.java','PaperCombat.java','PaperSkills.java','PaperValthera.java','ValtheraGuardianSignupTest.java']+(['Frontier.java'] if rally else []))
assert not any(not p.relative_to(previous).is_file() for p in (previous/'src').rglob('*') if p.is_file())
files.extend(changed)
for run,count in [('focused',292),('regression',1892)]:
    log=base/(run+'.log')
    files.append(log)
    assert 'BUILD SUCCESS' in log.read_text(errors='replace')
    suites=[ET.parse(p).getroot() for p in (base/(run+'-xml')).glob('TEST-*.xml')]
    cases=[t for s in suites for t in s.findall('testcase')]
    assert len(cases)==count and not any(t.find(tag) is not None for t in cases for tag in ['failure','error','skipped'])
    for name in ['registrationRequiresTopSurfaceAtFeet','fullHotbarAlternativeIsVisibleOnlyWhileEligibleToSign']:
        assert sum(t.get('name')==name for t in cases)==1
    if run=='regression':
        assert len(suites)==256
        old=[ET.parse(p).getroot() for p in (previous/'regression-xml').glob('TEST-*.xml')]
        ids=lambda suites:Counter((t.get('classname'),t.get('name')) for s in suites for t in s.findall('testcase'))
        assert ids(old).total()==1890 and not (ids(old)-ids(suites))
        assert {p.name:digest(p) for p in (base/'regression-xml').glob('TEST-*.xml')}=={p.name:digest(p) for p in (base/'target/surefire-reports').glob('TEST-*.xml')}
assert 'BUILD SUCCESS' in (base/'package.log').read_text(errors='replace')
with zipfile.ZipFile(jar) as z:
    for p in (base/'target/classes').rglob('*.class'):
        assert p.read_bytes()==z.read(p.relative_to(base/'target/classes').as_posix())
if rally:
    assert digest(jar)==sys.argv.pop(1).lower()
else:assert digest(jar)=='3337760a9998fae7278555654cfec911a2ca7cb82300a4cf6f0fdce2480887a0'
if sys.argv[1:]==['--offline']:sys.exit(0)
assert not sys.argv[1:] and digest(jar)==digest(server/'plugins/AshenRPG.jar')




db=server/'plugins/AshenRPG/ashen_realms.db'
first=play/'after-first.db'
files.extend([db,first,server/'plugins/GroundjoinProbe.jar',server/'paper-1.21.4.jar',base/'focused.log',base/'regression.log'])
tables=snapshot(seed)
assert tables==snapshot(first)==snapshot(db)
runs=[]
for name,warm in [('paper.log','false'),('restart.log','true')]:
    log=play/name
    files.append(log)
    text=log.read_text(encoding='utf8',errors='replace')
    assert 'Paper 1.21.4-232' in text and 'schema v4' in text
    assert 'joined the game' not in text and 'groundjoin-failed' not in text
    assert text.count('groundjoin-verified warm='+warm)==1 and text.count('All dimensions are saved')==1
    errors=[l for l in text.splitlines() if 'ERROR]:' in l]
    assert all('Failed to request yggdrasil public key' in l for l in errors)
    pads=[list(map(int,r)) for r in re.findall(r'groundjoin-pad (\d+) (-?\d+) (-?\d+) (-?\d+) surfaces=3 rejected=9',text)]
    assert [r[0] for r in pads]==list(range(1,8))
    if runs:assert runs[0]['pads']==pads
    if rally:
        assert re.findall(r'rallyjoin-menu (\d) states=6 permission=2',text)==list('1234567')
        earlier=json.loads((doc/'groundjoin-paper.json').read_bytes())['runs'][0]['pads']
        assert pads==[[f,x,y,z-8 if f<4 else z] for f,x,y,z in earlier]
    runs.append(dict(menuStates=42 if rally else 0,completions=14 if rally else 0,log=name,pads=pads,materials=21,refused=63,errors=errors))
print(json.dumps(dict(scope='Ground collision and refusal only. Real Paper blocks, offline Player proxy. No client or live admission.',
    focused=292,regression=1892,unchangedTables=len(tables),runs=runs,hashes={p.as_posix():digest(p) for p in files}),indent=2))
