"""Reconcile isolated Guardian feedback build with the exact candidate used on Paper."""
from pathlib import Path
import json
assert __debug__
from hashlib import sha256
import xml.etree.ElementTree as et
base=Path('.runtime_sandbox/m4_townwalk14')
def inputs(d):
 return {p.relative_to(d).as_posix():sha256(p.read_bytes()).hexdigest() for p in [d/'pom.xml',*(d/'src').rglob('*')] if p.is_file()}
files=inputs(base)
assert files==inputs(Path('.'))
data={'inputs':len(files),'inputsSHA256':sha256(json.dumps(files,sort_keys=True).encode()).hexdigest(),'changedFiles':{n:v for n,v in files.items() if n.endswith(('GuardianBoundary.java','GuardianArena.java','GuardianBoundaryTest.java'))}}
for log,sub,count in [('focused','focused-reports',90),('regression','target/surefire-reports',1914)]:
 p=base/(log+'.log')
 suites=[et.parse(f).getroot() for f in (base/sub).glob('TEST-*.xml')]
 results={k:sum(int(s.get(k)) for s in suites) for k in ['tests','errors','failures','skipped']}
 print(log,results)
 assert results==dict(tests=count,errors=0,failures=0,skipped=0) and b'BUILD SUCCESS' in p.read_bytes()
 assert any(s.get('name').endswith('.GuardianBoundaryTest') for s in suites)
 data[log]=dict(path=p.as_posix(),sha256=sha256(p.read_bytes()).hexdigest(),suites=len(suites),**results)
from zipfile import ZipFile
jar=base/'target/AshenRPG.jar'
assert b'BUILD SUCCESS' in (base/'package.log').read_bytes()
with ZipFile(jar) as z:
 assert z.read('config/nexus_walk_v4.txt')==Path('src/main/resources/config/nexus_walk_v4.txt').read_bytes()
 for f in (base/'target/classes/com/ashenrealms/rpg').rglob('*.class'):
  assert z.read(f.relative_to(base/'target/classes').as_posix())==f.read_bytes()
data.update(jar=sha256(jar.read_bytes()).hexdigest(),pkglog=sha256((base/'package.log').read_bytes()).hexdigest())
out=Path('review/m4/boundary-offline.json')
prior=base.parent/'m4_townwalk12'
prev=inputs(prior)
diff=sorted(n for n in files.keys() | prev.keys() if files.get(n)!=prev.get(n))
assert sorted(data['changedFiles'])==diff,diff
old=prior/'target/AshenRPG.jar'
assert sha256(old.read_bytes()).hexdigest()==json.loads(Path('review/m5/summit05/guardian-offline.json').read_bytes())['jar']
with ZipFile(old) as a, ZipFile(jar) as b:
 names={n for n in set(a.namelist()) | set(b.namelist()) if n.startswith('com/ashenrealms/rpg/') and n.endswith('.class')}
 changed=sorted(n for n in names if n not in a.NameToInfo or n not in b.NameToInfo or a.read(n)!=b.read(n))
 print('Binary changes',changed)
 data.update(changedClasses=changed,comparedTo=sha256(old.read_bytes()).hexdigest())
 assert all(n.rsplit('/',1)[-1].startswith(('GuardianArena','GuardianBoundary')) for n in changed)
if out.exists():
 assert json.loads(out.read_bytes())==data
else:
 with out.open('x') as f:json.dump(data,f,indent=2)
