"""Read-only verification of the Nexus directory on a stopped isolated Paper copy."""
from pathlib import Path
from contextlib import closing
from collections import Counter
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import hashlib,json,sqlite3

base=Path('.runtime_sandbox/m4_directory3')
server=base/'play/server'
seed=base.parent/'m4_heritage/gate-input/fixture.db'
saved=server/'plugins/AshenRPG/ashen_realms.db'
jar=base/'target/AshenRPG.jar'
log=base/'play/paper.log'
lines=log.read_text(errors='replace').splitlines()
assert sum('directory-verified' in s for s in lines)==1
assert any('All dimensions are saved' in s for s in lines)
assert not any('directory-failed' in s for s in lines)
owners=(server/'owners.txt').read_text().splitlines()
assert len(set(owners))==len(owners)==7
for id in owners:
    assert sum(f'directory-owner={id} gates=8' in s for s in lines)==1

def read(path):
    assert not list(path.parent.glob(path.name+'-*'))
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        return {t:Counter(c.execute('select * from '+t)) for t, in c.execute("select name from sqlite_master where type='table'")}
a,b=read(seed),read(saved)
assert a==b, [k for k in a if a[k]!=b.get(k)]
inputs=[Path('pom.xml'),*(p for p in Path('src').rglob('*') if p.is_file())]
assert all(p.read_bytes()==(base/p).read_bytes() for p in inputs)
assert jar.read_bytes()==(server/'plugins/AshenRPG.jar').read_bytes()
with ZipFile(jar) as z:
    for name in ['gui/TowerDirectory','listeners/PaperSkills','world/valthera/ValtheraJournal','commands/AshenCommand']:
        rel='com/ashenrealms/rpg/'+name+'.class'
        assert z.read(rel)==(base/'target/classes'/rel).read_bytes()
reports=list((base/'target/surefire-reports').glob('TEST-*.xml'))
suites=[ET.parse(p).getroot() for p in reports]
assert all(int(s.get(field))==0 for s in suites for field in ('failures','errors','skipped'))
total=sum(len(s.findall('testcase')) for s in suites)
assert total==1716
for tag,n in [('focused',308),('regression',total)]:
    raw=(base/(tag+'.log')).read_text(errors='replace')
    assert 'BUILD SUCCESS' in raw and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in raw
print(json.dumps(dict(scope='Paper service and inventory creation, seven synthetic owners, one disabled menu. No client, click or teleport.',
    inputs=len(inputs),focused=308,regression=total,unchanged_tables={k:sum(v.values()) for k,v in a.items()},
    lines=[s for s in lines if 'directory-' in s or 'Missing data pack' in s or 'ERROR]:' in s],
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (seed,saved,jar,log,
        server/'plugins/AshenRPG/config.yml',server/'plugins/DirectoryProbe.jar',Path('review/m4/probe/DirectoryProbe.java'),
        base/'focused.log',base/'regression.log')}),indent=2))
