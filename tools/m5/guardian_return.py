"""Check -Dashen.trace.walk=true output from HuntDirectoryGuardianReturnTest on stopped towncity01."""
from town_accept import *
import hashlib
from walk_roads import reader,walk,BASE
base=Path('.runtime_sandbox/m4_townwalk05')
BASE.update({'minecraft:waxed_cut_copper','minecraft:amethyst_block'})
trace={}
for line in (base/'focused.log').read_text(encoding='utf8').splitlines():
    if not line.startswith("gatekeeper-path "):continue
    _,world,data=line.split(' ',2)
    road=read(Path('src/main/resources/config/guardian_roads_v4.json'))[int(world[6:8])-1]
    points=json.loads(data)
    get=reader(c.server/world)
    res=walk(get,road['arena'],points,road['city'][1])
    path=res.pop('path',[])
    print(world,len(points),res)
    assert res['status']=='WITNESS' and world not in trace
    gx,gz=(95,212) if world.startswith('floor_01_') else (0,84)
    gap=min(max(abs(x-gx),abs(z-gz)) for x,y,z in path)
    assert gap>1
    changes=[a for a,b in zip(path,path[1:]) if a[1]!=b[1]]
    assert all(abs(a[1]-b[1])<=1 for a,b in zip(path,path[1:]))
    trace[world]=dict(samples=len(points),minChebyshevFromPortalCenter=gap,
                      heightChanges=changes,walkSHA256=hashlib.sha256(json.dumps(path).encode()).hexdigest(),**res)
assert len(trace)==7
from hashlib import sha256
import xml.etree.ElementTree as et
def inputs(d):
    return {p.relative_to(d).as_posix():sha256(p.read_bytes()).hexdigest() for p in [d/'pom.xml',*(d/'src').rglob('*')] if p.is_file()}
files=inputs(base)
assert files==inputs(Path('.'))
data={'inputs':len(files),'inputsSHA256':sha256(json.dumps(files,sort_keys=True).encode()).hexdigest(),'changedFiles':{n:v for n,v in files.items() if n.endswith(('GuardianRoad.java','HuntDirectory.java','PaperSkills.java','GuardianArena.java','FarmRoad.java','HuntDirectoryGuardianReturnTest.java'))}}
for log,sub,count in [('focused','focused-reports',23),('regression','target/surefire-reports',1898)]:
    p=base/(log+'.log')
    suites=[et.parse(f).getroot() for f in (base/sub).glob('TEST-*.xml')]
    results={k:sum(int(s.get(k)) for s in suites) for k in ['tests','errors','failures','skipped']}
    print(log,results)
    assert results==dict(tests=count,errors=0,failures=0,skipped=0) and b'BUILD SUCCESS' in p.read_bytes()
    assert any(s.get('name').endswith('.HuntDirectoryPadTest') for s in suites)
    data[log]=dict(path=p.as_posix(),sha256=sha256(p.read_bytes()).hexdigest(),suites=len(suites),**results)
assert b'BUILD SUCCESS' in (base/'package.log').read_bytes()
candidate=base/'target/AshenRPG.jar'
with ZipFile(candidate) as z:
    for f in (base/'target/classes/com/ashenrealms/rpg').rglob('*.class'):
        assert z.read(f.relative_to(base/'target/classes').as_posix())==f.read_bytes()
data.update(routes=trace,jar=c.pf.sha(candidate),server=c.server.as_posix(),packageLog=c.pf.sha(base/'package.log'))
out=root/'guardian-return.json'
if out.exists():assert read(out)==json.loads(json.dumps(data))
else:
    with out.open('x') as f:json.dump(data,f,indent=2)
