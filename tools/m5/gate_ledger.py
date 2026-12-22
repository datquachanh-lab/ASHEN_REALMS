"""Cross-check the QA64 service gates and the sealed QA61K maps. Run at the repository root."""
import hashlib,json,shutil,sqlite3,subprocess,sys,tempfile,yaml
from collections import deque
from contextlib import closing
from pathlib import Path
from xml.etree import ElementTree as ET
sys.path.insert(0,'tools/m4')
from portal_check import audit,HUB,END,FLOORS,read_chunk,block_state
from walk_roads import BASE
from functools import lru_cache

if not __debug__:raise RuntimeError("assertions required")
root=Path('.runtime_sandbox/m4_townwalk64')
maps=Path('.runtime_sandbox/m4_townwalk61k').absolute()
srv=maps/'server'
assert (maps/'launch.log').read_text().splitlines()[-1]=='0'
assert 'All I/O tasks to complete' in (maps/'paper.log').read_text(errors='replace')
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
jar=root/'target/AshenRPG.jar'
assert digest(jar)=='c841ddd08eb8f14085d09da0e740c7053e386e1a1938d714214fee1b7870a0b8'
switches=yaml.safe_load((srv/'plugins/AshenRPG/config.yml').read_bytes())['progression']
for name in 'nexus-dawnwatch-gate nexus-sylvaris-gate sylvaris-hunts nexus-ironhearth-gate khazrund-hunts nexus-sunfang-gate drakgor-hunts nexus-noctharis-gate noctharis-hunts nexus-draconis-gate draconis-hunts nexus-aetherion-gate aetherion-hunts eternal-nexus-gate'.split():
    assert switches[name] is True
old=audit(srv,7,True,weathered=True)
assert len(old)==25 and all(r['status']=='OK' for r in old)
assert len({r['uid'] for r in old})==9
expected={}
originals={}
sources=['review/m4/probe/ClimbFixture.java','tools/m5/GateLedgerProbe.java']
with tempfile.TemporaryDirectory(dir=root,prefix='gates-') as folder:
    work=Path(folder)
    for series,filename in [('wallet','wallet-journey64'),('pair1','duo-journey64')]:
        hashes=json.loads(Path('review/m4',filename+'.json').read_bytes())['hashes']
        assert hashes[jar.as_posix()]==digest(jar)
        for file in Path('review/m4/terrain-v4').glob('*.yml'):
            assert digest(file)==hashes[file.as_posix()]
        for n in range(1,8):
            for prefix in (['won','floor'] if series=='wallet' else ['floor']):
                path=root/('seals-'+series)/'run'/f'{prefix}-{n}.db'
                assert not list(path.parent.glob(path.name+'-*'))
                originals[path]=hashes[path.as_posix()]
                assert digest(path)==originals[path]
                label=f'{series}-{prefix}-{n}'
                (work/label).mkdir()
                copy=work/label/'fixture.db'
                shutil.copyfile(path,copy)
                assert digest(copy)==originals[path]
                with closing(sqlite3.connect(copy.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
                    flags=db.execute('SELECT uuid,obtained_seals FROM player_floors').fetchall()
                assert len(flags)==(2 if series=='pair1' else 1)
                exits=n-int(prefix=='won')
                for uid,seals in flags:
                    assert json.loads(seals)==[f'floor_{j:02}_seal' for j in range(1,exits+1)]
                    expected[label,uid]=(exits,'1'*(exits+1)+'0'*(7-exits))
    xml,=(root/'target/surefire-reports').glob('TEST-*.EconomyCreditTest.xml')
    paths=[Path(p).resolve(strict=True) for p in ET.parse(xml).find(".//property[@name='java.class.path']").get('value').split(';') if p]
    assert paths[0]==(root/'target/test-classes').resolve()
    assert all(p.suffix=='.jar' and p.is_relative_to((Path.home()/'.m2/repository').resolve()) for p in paths[2:])
    cp=work/'classpath.args'
    cp.write_text('-cp\n"'+';'.join(p.as_posix() for p in [work.resolve(),jar.resolve(),paths[0],*paths[2:]])+'"\n')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(cp),'-d',work,*sources],check=True)
    run=subprocess.run(['java','-Xmx320m','-XX:ActiveProcessorCount=2','@'+str(cp),
        'com.ashenrealms.rpg.database.GateLedgerProbe',work,*sorted({k for k,_ in expected})],
        check=True,stdout=subprocess.PIPE,text=True)
assert all(digest(p)==h for p,h in originals.items())
arch={}
checks=[]
for line in run.stdout.splitlines():
    if line.startswith('rights '):
        _,label,uid,n,bits=line.split()
        assert expected.pop((label,uid))==(int(n),bits)
        checks.append(dict(sample=label,exits=int(n),destinations=bits))
    elif line.startswith('arch '):
        _,name,w,x,y,z,d,a,b,c=line.split()
        gate=tuple(map(int,[x,y,z]))
        arrival=tuple(map(int,[a,b,c]))
        assert any(r['world']==w and r['site']==d and tuple(r['feet'])==gate for r in old)
        assert any(r['world']==d and r['site']=='landing' and tuple(r['feet'])==arrival for r in old)
        assert (w,d) not in arch
        arch[w,d]=(name,gate,arrival)
assert len(arch)==16 and not expected and len(checks)==28
# Conservative flat routes only. Each step crosses one face, never a diagonal or a jump.
solids=BASE|{'minecraft:'+name for name in (
    'amethyst_block calcite red_wool rooted_dirt sea_lantern waxed_cut_copper waxed_oxidized_cut_copper '
    'lapis_block emerald_block ochre_froglight quartz_block polished_blackstone_bricks '
    'polished_diorite polished_granite granite bricks red_nether_bricks').split()}
@lru_cache(maxsize=256)
def chunk(w,cx,cz):
    return read_chunk(srv/w,cx,cz)
@lru_cache(maxsize=None)
def clear(w,x,y,z):
    data=chunk(w,x//16,z//16)
    ground,feet,head=[block_state(data,x,h,z) for h in (y-1,y,y+1)]
    snow=feet['Name']=='minecraft:snow' and feet.get('Properties',{}).get('layers')=='1'
    return ground['Name'] in solids and (feet['Name']=='minecraft:air' or snow) and head['Name']=='minecraft:air'
def trace(w,d,start):
    name,(gx,y,gz),arrival=arch[w,d]
    x0,h,z0=start
    assert y==h and clear(w,x0,h,z0)
    todo=deque([(x0,z0)])
    prev={(x0,z0):None}
    while todo:
        x,z=todo.popleft()
        if abs(x-gx)<=1 and abs(z-gz)<=1:
            path=[]
            point=x,z
            while point is not None:
                path.append(point)
                point=prev[point]
            path.reverse()
            # Store turns instead of all intermediate tiles. Every segment is axis aligned.
            turns=[path[0]]
            for before,p,after in zip(path,path[1:],path[2:]):
                if before[0]!=after[0] and before[1]!=after[1]:turns.append(p)
            turns.append(path[-1])
            assert sum(abs(a-c)+abs(b-e) for (a,b),(c,e) in zip(turns,turns[1:]))==len(path)-1
            return dict(route=name,world=w,start=start,gate=[gx,y,gz],arrival=arrival,
                        destination=d,steps=len(path)-1,turns=turns)
        for a,b in [(x,z+1),(x+1,z),(x-1,z),(x,z-1)]:
            if (a,b) in prev or abs(a)>120 or abs(b)>220:continue
            if any(w==world and target!=d and abs(a-i)<=1 and abs(b-j)<=1
                   for (world,target),(other_name,(i,gate_y,j),pad) in arch.items()):continue
            if not clear(w,a,y,b):continue
            prev[a,b]=x,z
            todo.append((a,b))
    raise AssertionError((name,start,len(prev)))
legs=[]
for w in (*FLOORS,END):
    home=arch[w,HUB][2]
    for start in [(0,100,12),home]:
        legs.append(trace(HUB,w,start))
    legs.append(trace(w,HUB,arch[HUB,w][2]))
assert len(legs)==24
pins=[Path(s) for s in sources]+[Path(__file__).relative_to(Path.cwd()),
      Path('review/m4/wallet-journey64.json'),Path('review/m4/duo-journey64.json')]
assert len(checks)*8==224
summary=dict(scope="QA64 offline service and QA61K saved blocks only. No live movement or teleport.",
    hashes={p.as_posix():digest(p) for p in pins},worldCount=9,landingPads=9,gatePads=16,
    jar=digest(jar),samples=len(originals),allowed=sum(r['destinations'].count('1') for r in checks),
    denied=sum(r['destinations'].count('0') for r in checks),checks=checks,
    checksPerArch=75,steps=sum(r['steps'] for r in legs),legs=legs)
print(json.dumps(summary,separators=(',',':')))
