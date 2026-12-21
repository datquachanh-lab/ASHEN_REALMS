"""Reconcile Paper X/Z samples with block columns on the stopped V5 sandbox."""
from trail_paper import c,archive,out as root,read
from walk_roads import reader,BASE,CLEAR
from pathlib import Path
import json,sys,itertools
assert __debug__ and sys.argv[1].isalnum()
d=c.dst=c.pf.sandbox/'m4_townwalk29'/('summit-'+sys.argv[1])
sha=c.pf.sha
ref=read(root/'paper.json')
assert c.verify('fit','false')==ref['worlds'] and sha(archive)==ref['archive']
assert sha(d/'ran-AshenRPG.jar')==sha(d.parent/'target/AshenRPG.jar')
assert sha(d/'ran.jar')==sha(d/'NexusReturnProbe.jar')
assert sha(d/'NexusReturnProbe.java')==sha(Path('tools/m5/NexusReturnProbe.java'))
text=(d/'fit.log').read_text(encoding='utf8')
assert text.count('survey-ended summit 126 returns')==1 and 'survey-error' not in text
rows=[l.split('return-route ')[1].split() for l in text.splitlines() if '[NexusReturnProbe] return-route ' in l]
assert len(rows)==126
floors=read(root.parent.parent/'m4/grade-book.json')['floors']
ground=BASE|{'minecraft:'+m for m in 'waxed_cut_copper lapis_block polished_diorite sea_lantern ochre_froglight blue_terracotta emerald_block waxed_oxidized_cut_copper smooth_quartz red_wool amethyst_block pearlescent_froglight verdant_froglight dark_oak_wood tuff_bricks polished_tuff chiseled_tuff shroomlight polished_basalt quartz_block cracked_deepslate_tiles deepslate_tiles'.split()}
ground.add('minecraft:red_nether_bricks')  # Solid Draconis paving at y=79.
def step(p,i,k):
    x,y,z=p
    if abs(i-x)+abs(k-z)!=1:return
    for j in (y,y+1,y-1):
        if raw(i,j-1,k) not in ground or any(raw(i,h,k) not in CLEAR for h in range(j,max(y,j)+2)):continue
        if j>y and raw(x,y+2,z) not in CLEAR:continue
        yield i,j,k
def heights(path,y):
    valid={(path[0][0],y,path[0][1])}
    for i,k in path[1:]:
        choices=set()
        for p in valid:
            x,_,z=p
            if i!=x and z!=k:
                for mid in itertools.chain(step(p,x,k),step(p,i,z)):choices.update(step(mid,i,k))
            else:choices.update(step(p,i,k))
        if not choices:return [i,k,min(valid)[1]]
        valid=choices
    return None if any(p[1]==city_y for p in valid) else list(min(valid))
result=[]
for n,(key,count,ticks,*points) in enumerate(rows):
    f,j=divmod(n,18)
    info=floors[f]
    city_y=info['city'][1]
    if j==0:raw=reader(c.server/info['world'])
    assert int(key)==n and 0<int(count)<=8*(int(ticks)-1)
    path=[p for p,_ in itertools.groupby(tuple(map(int,item.split(','))) for item in points)]
    start=info['city'] if j==0 else info['guardian']['rally'] if j==17 else info['minis'][j-13]['stand'] if j>=13 else None
    if start is None:
        a,b=info['zones'][(j-1)%6]['gate' if j<=6 else 'center']
        start=[a,city_y,b]
    assert tuple(start[::2])==path[0],(n,start,path[0])
    x,y,z=info['back']
    assert all(max(abs(i-x),abs(k-z))>=2 for i,k in path)
    assert (path[-1][0]-x)**2+(path[-1][1]-z+3)**2<=2
    gap=heights(path,start[1])
    if gap:print('unverified',n,gap)
    result.append(dict(floor=f+1,source=j,lights=int(count),pulses=int(ticks)-1,start=start,finish=path[-1],first_unverified=gap))
summary=dict(checked=len(rows),verified_columns=sum(not r['first_unverified'] for r in result),
    lights=sum(r['lights'] for r in result),pulses=sum(r['pulses'] for r in result),
    hashes={k:sha(d/k) for k in ('fit.log','ran.jar','NexusReturnProbe.java','ran-AshenRPG.jar')})
print(summary)
out=root/'return-columns.json'
data=json.dumps(dict(**summary,routes=result),indent=2)+'\n'
if out.exists():assert out.read_bytes()==data.encode()
else:out.write_bytes(data.encode())
