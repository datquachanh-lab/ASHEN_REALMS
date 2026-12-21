"""Replay loaded Paper routes against the frozen archive. No world writes."""
from trail_paper import c,out,archive,read
from walk_roads import reader
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,sys
assert __debug__ and sys.argv[1].isalnum()
sha=c.pf.sha
d=c.dst=c.pf.sandbox/'m4_townwalk33'/('summit-'+sys.argv[1])
prior=read(out/'paper.json')
assert sha(archive)==prior['archive'] and c.verify('fit','false')==prior['worlds']
assert sha(d/'ran-AshenRPG.jar')==sha(d.parent/'target/AshenRPG.jar')=='a9ab7a6a6744652cc90afeb206bb300e9b0bfbadbf7d071e4a7ef3a3edbe3e09'
assert sha(d/'ran.jar')==sha(d/'TowerCircuitProbe.jar')
assert sha(d/'TowerCircuitProbe.java')==sha(Path('tools/m5/TowerCircuitProbe.java'))
assert sha(c.server/'plugins/AshenRPG.jar')==prior['files']['server/plugins/AshenRPG.jar']
seed=c.server/'plugins/AshenRPG/ashen_realms.db'
assert sha(seed)=='b503d247df23adaf024cc7c88217945c914a29960ab9fb186ad8640d7c154fee'
log=(d/'fit.log').read_text(encoding='utf8')
assert log.count('survey-ended summit 16 circuit')==1 and 'survey-error' not in log
lines=[s.split('circuit-ok ')[1].split() for s in log.splitlines() if '[TowerCircuitProbe] circuit-ok ' in s]
assert len(lines)==16
hub='world_nexus'
maps=read(out.parent.parent/'m4/grade-book.json')['floors']+[dict(world='world_eternal_nexus',city=[0,100,0],back=[0,100,24])]
portals={hub:[(12*(i-3),100,50) for i in range(7)]+[(0,100,-50)]}
for m in maps:portals[m['world']]=[tuple(m['back'])]
def trigger(world,x,y,z):
    return any(y==b and max(abs(a-x),abs(z-k))<=1 for a,b,k in portals[world])
last=(hub,0,100,0)
trace=[]
columns=set()
def check(world,x,y,z):
    columns.add((world,x,y,z))
for j,row in enumerate(lines):
    seq,route,w,y,target,tx,ty,tz,exits,*samples=row
    y=int(y)
    m=maps[j//2]
    assert int(seq)==j and w==(m['world'] if j%2 else hub)
    assert int(exits)==4
    landing=(target,int(tx),int(ty),int(tz))
    assert landing==((hub,0,100,44) if j%2 else (m['world'],*m['city']))
    x0,h,z0=portals[w][0 if j%2 else j//2]
    assert y==h
    path=[tuple(map(int,s.split(','))) for s in samples]
    assert (w,path[0][0],y,path[0][1])==last
    assert len(set(path))==len(path)
    for i,(x,z) in enumerate(path):
        if i:assert abs(x-path[i-1][0])+abs(z-path[i-1][1])==1
        assert trigger(w,x,y,z)==(i==len(path)-1)
        check(w,x,y,z)
    assert path[-1]==(x0,z0+(1 if z0<0 else -1))
    for a in range(-1,2):
        for b in range(-1,2):check(w,x0+a,y,z0+b)
    _,x,h,z=landing
    for a,b in [(0,0),(0,-1),(0,1),(1,0),(-1,0)]:
        assert not trigger(target,x+a,h,z+b)
        check(target,x+a,h,z+b)
    trace.append(dict(route=route,world=w,start=last[1:],gate=[x0,y,z0],steps=len(path)-1,arrival=landing,exits=int(exits),path=path))
    last=landing
assert last==(hub,0,100,44) and len(set(t['route'] for t in trace))==16
materials=set()
with ZipFile(archive) as source:
    for world in portals:
        points=[(x,y,z) for w,x,y,z in columns if w==world]
        with TemporaryDirectory() as tmp:
            region=Path(tmp)/'region'
            region.mkdir()
            for a,b in {(x//512,z//512) for x,y,z in points}:
                name=f'r.{a}.{b}.mca'
                (region/name).write_bytes(source.read(f'{world}/region/{name}'))
            raw=reader(region.parent)
            live=reader(c.server/world)
            for x,y,z in points:
                blocks=[raw(x,k,z) for k in range(y-1,y+2)]
                assert blocks==[live(x,k,z) for k in range(y-1,y+2)],(world,x,y,z,blocks)
                assert blocks[1:]==['minecraft:air']*2 and blocks[0].startswith('minecraft:') and blocks[0]!='minecraft:air'
                if trigger(world,x,y,z) or any(t['arrival']==(world,x,y,z) for t in trace):
                    assert blocks[0]=='minecraft:gold_block'
                materials.add(blocks[0])
result=dict(archive=sha(archive),hashes={f:sha(d/f) for f in ['ran.jar','ran-AshenRPG.jar','TowerCircuitProbe.java','fit.log']},
            columns=len(columns),steps=sum(t['steps'] for t in trace),materials=sorted(materials),legs=trace)
print(len(columns),result['steps'],sorted(materials))
file=out/'circuit.json'
payload=(json.dumps(result,separators=(',',':'))+'\n').encode()
if file.exists():assert file.read_bytes()==payload
else:file.write_bytes(payload)
