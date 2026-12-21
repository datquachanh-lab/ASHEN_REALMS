"""Reconcile Paper X/Z samples with block columns on the stopped V5 sandbox."""
from trail_paper import c,archive,out as root,read
from walk_roads import reader,BASE,CLEAR
from pathlib import Path
import json,sys,itertools
assert __debug__ and sys.argv[1].isalnum()
d=c.dst=c.pf.sandbox/'m4_townwalk35'/('summit-'+sys.argv[1])
sha=c.pf.sha
ref=read(root/'paper.json')
assert c.verify('fit','false')==ref['worlds'] and sha(archive)==ref['archive']
assert sha(d/'ran-AshenRPG.jar')==sha(d.parent/'target/AshenRPG.jar')=='92849fb2f52cded8589a7f4502783fc648e3f3dcbecbfc68144a2404f7b62403'
assert sha(c.server/'plugins/AshenRPG.jar')==ref['files']['server/plugins/AshenRPG.jar']
assert sha(c.server/'plugins/AshenRPG/ashen_realms.db')=='b503d247df23adaf024cc7c88217945c914a29960ab9fb186ad8640d7c154fee'
import xml.etree.ElementTree as ET
tests={}
for path,count in [('focused-reports',263),('target/surefire-reports',1966)]:
    reports=[ET.parse(p).getroot() for p in (d.parent/path).glob('TEST-*.xml')]
    assert sum(len(r.findall('testcase')) for r in reports)==count
    assert all(int(r.get(k))==0 for r in reports for k in ('failures','errors','skipped'))
    tests[path]=dict(xml=len(reports),tests=count)
assert sha(d/'ran.jar')==sha(d/'HuntTrailProbe.jar')
assert sha(d/'HuntTrailProbe.java')==sha(Path('tools/m5/HuntTrailProbe.java'))
text=(d/'fit.log').read_text(encoding='utf8')
assert text.count('survey-ended summit 126 hunts')==1 and 'survey-error' not in text
rows=[l.split('hunt-trail ')[1].split() for l in text.splitlines() if '[HuntTrailProbe] hunt-trail ' in l]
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
def heights(path,y,goal):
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
    return None if any(goal is None or p[1]==goal for p in valid) else list(min(valid))
result=[]
for n,(key,count,ticks,slot,nx,nz,pads,*points) in enumerate(rows):
    f,k=divmod(n,18)
    slot=int(slot)
    info=floors[f]
    city_y=info['city'][1]
    if k==0:raw=reader(c.server/info['world'])
    assert int(key)==n and 0<int(count)<=8*(int(ticks)-1)
    path=[p for p,_ in itertools.groupby(tuple(map(int,item.split(','))) for item in points)]
    start=info['city']
    assert tuple(start[::2])==path[0]
    x,y,z=info['back']
    assert all(max(abs(i-x),abs(j-z))>=2 for i,j in path)
    if k<12:
        index=[10,11,12,14,15,16].index(slot)
        if k<6:assert index==k
        gx,gz=info['zones'][index]['gate']
        gy=None
    elif k<16:
        assert slot==[28,29,33,34][k-12]
        gx,gy,gz=info['minis'][k-12]['stand']
    else:
        assert slot==31
        gx,gy,gz=info['guardian']['rally']
    assert (gx,gz)==(int(nx),int(nz))
    i,j=path[-1]
    if k>=16:assert j==gz and abs(i-gx)<=2 and (i==gx)==(k==17)
    else:assert (i-gx)**2+(j-gz)**2<=2
    gap=heights(path,start[1],gy)
    if gap:print('unverified',n,gap)
    result.append(dict(floor=f+1,mode='field' if k<6 else 'ordinary' if k<9 else 'elite' if k<12 else 'mini' if k<16 else 'guardian' if k==16 else 'endless',slot=slot,target=[gx,gy,gz],padHints=int(pads),lights=int(count),pulses=int(ticks)-1,start=start,finish=path[-1],first_unverified=gap))
summary=dict(scope="Paper proxy players, simulated objectives, camp state and X/Z movement, endpoint Y used in probe, saved V5 block heights, no client.",checked=len(rows),verified_columns=sum(not r['first_unverified'] for r in result),
    lights=sum(r['lights'] for r in result),pulses=sum(r['pulses'] for r in result),
    hashes={k:sha(d/k) for k in ('fit.log','ran.jar','HuntTrailProbe.java','ran-AshenRPG.jar')})
summary['tests']=tests
print(summary)
out=root/'hunt-trails.json'
data=json.dumps(dict(**summary,routes=result),indent=2)+'\n'
if out.exists():assert out.read_bytes()==data.encode()
else:out.write_bytes(data.encode())
