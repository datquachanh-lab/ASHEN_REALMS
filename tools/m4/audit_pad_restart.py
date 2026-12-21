"""Read-only verification of the tower sanctuaries on a stopped isolated Paper copy."""
from pathlib import Path
from contextlib import closing
from collections import Counter
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import hashlib,json,sqlite3

base=Path('.runtime_sandbox/m4_sanctuary3')
server=base/'play/server'
seed=base.parent/'m4_heritage/gate-input/fixture.db'
saved=server/'plugins/AshenRPG/ashen_realms.db'
jar=base/'target/AshenRPG.jar'
first=base/'play/paper.log'
prepared=first.read_text(errors='replace')
assert 'sanctuary-prepared=9' in prepared and 'All dimensions are saved' in prepared
assert 'sanctuary-failed' not in prepared
log=base/'play/restart.log'
lines=log.read_text(errors='replace').splitlines()
assert sum('sanctuary-verified' in s for s in lines)==1
assert any('All dimensions are saved' in s for s in lines)
assert not any('sanctuary-failed' in s for s in lines)
expected={'world_nexus':(0,100,44),'world_eternal_nexus':(0,100,0),'floor_01_valthera':(95,66,175),
    'floor_02_sylvaris':(0,70,0),'floor_03_khaz_drumm':(0,62,0),'floor_04_drakgor':(0,66,0),
    'floor_05_noctharis':(0,70,0),'floor_06_draconis':(0,80,0),'floor_07_aetherion':(0,108,0)}
for world,(x,y,z) in expected.items():
    assert sum(f'sanctuary-pad={world} xyz={x+.5},{float(y)},{z+.5}' in s for s in lines)==1
    samples=[s for s in lines if f'sanctuary-spawn={world} ' in s]
    assert sum('reason=NATURAL' in s and 'cancelled=true valid=false' in s for s in samples)==1
    assert sum('reason=CUSTOM' in s and 'cancelled=false valid=true' in s for s in samples)==1
    assert sum('reason=NATURAL' in s and 'cancelled=false valid=true' in s for s in samples)==int(world.startswith('floor_'))
assert sum('sanctuary-blocked=8' in s for s in lines)==1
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
    for name in ['listeners/TowerSanctuary','listeners/DeathPenaltyListener','listeners/PaperCombat','listeners/PaperValthera','listeners/PaperSkills','listeners/PlayerConnectionListener']:
        rel='com/ashenrealms/rpg/'+name+'.class'
        assert z.read(rel)==(base/'target/classes'/rel).read_bytes()
reports=list((base/'target/surefire-reports').glob('TEST-*.xml'))
suites=[ET.parse(p).getroot() for p in reports]
assert all(int(s.get(field))==0 for s in suites for field in ('failures','errors','skipped'))
total=sum(len(s.findall('testcase')) for s in suites)
assert total==1718
for tag,n in [('focused',403),('regression',total)]:
    raw=(base/(tag+'.log')).read_text(errors='replace')
    assert 'BUILD SUCCESS' in raw and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in raw
print(json.dumps(dict(scope='After restart, nine warm pads, eight simultaneous local and fallback obstructions, server-requested spawns. No player, death or reconnect.',
    first_launch=[s for s in prepared.splitlines() if 'sanctuary-' in s or 'ERROR]:' in s],
    inputs=len(inputs),focused=403,regression=total,unchanged_tables={k:sum(v.values()) for k,v in a.items()},
    lines=[s for s in lines if 'sanctuary-' in s or 'Missing data pack' in s or 'ERROR]:' in s],
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (seed,saved,jar,first,log,
        server/'plugins/AshenRPG/config.yml',server/'plugins/PadProbe.jar',Path('review/m4/probe/PadProbe.java'),
        base/'focused.log',base/'regression.log')}),indent=2))
