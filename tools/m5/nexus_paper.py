import quest_paper as qp
from nexus_world import HUB,END,sites,altars,Path,json,sys
from portal_check import audit,Nbt
from walk_roads import reader,BASE
from collections import deque
import gzip,re
pf=qp.pf
qp.dst=pf.dst=dst=pf.sandbox/'m4_nexus04'
qp.server=pf.server=server=dst/'server'
root=pf.sandbox/'nexus04'
extra={w:(root/w,altars(w==END)) for w in [HUB,END]}
npc=Path('src/main/java/com/ashenrealms/rpg/listeners/NexusDesk.java').read_text()
desks=[(int(x),int(z)) for x,z in re.findall(r'",(-?\d+),(-?\d+)\)',npc)]
assert len(desks)==7 and __debug__
pads=[(HUB,x,100,z,'npc') for x,z in desks]
gates=list(sites(7,True,(95,66,175)))
for w,k,(a,h,b),r in gates:
    for i in range(a-r,a+r+1):
        for j in range(b-r,b+r+1):pads.append((w,i,h,j,k))
def paths(base,w):
    g=reader(base/w)
    ok=BASE|{'minecraft:'+m for m in 'waxed_cut_copper lapis_block polished_diorite sea_lantern ochre_froglight blue_terracotta emerald_block waxed_oxidized_cut_copper smooth_quartz red_wool amethyst_block'.split()}
    def foot(i,j):return g(i,99,j) in ok and g(i,100,j)==g(i,101,j)=='minecraft:air'
    targets={(x,z) for x,z in extra[w][1]}
    assert all(g(i,100,j)=='minecraft:lectern' for i,j in targets)
    destinations=[(i,j+1) for i,j in sorted(targets)]+(desks if w==HUB else [])
    forbidden=set()
    for name,dest,(a,h,b),r in gates:
        if w!=name:continue
        if r:
            forbidden.update((x,z) for x in range(a-r,a+r+1) for z in range(b-r,b+r+1))
            destinations.append((a,b-2 if b>0 else b+2))
        else:destinations.append((a,b))
    start=(0,0)
    assert foot(*start)
    seen={start:0};todo=deque([start])
    while todo:
        i,j=todo.popleft()
        for x,z in ((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
            if abs(x)>50 or abs(z)>55 or (x,z) in seen or (x,z) in forbidden or not foot(x,z):continue
            seen[x,z]=seen[i,j]+1
            todo.append((x,z))
    assert all(p in seen for p in destinations),[p for p in destinations if p not in seen]
    return [[*p,seen[p]] for p in destinations]
def verify():
    log=(dst/'paper.log').read_text(errors='replace')
    assert 'All dimensions are saved' in log and 'frame-end sites=36' in log
    assert all(s not in log for s in ['frame-error','joined the game','logged in with entity'])
    actual=[s.split('pad-ok ',1)[1] for s in log.splitlines() if '[QuestSurvey] pad-ok ' in s]
    assert actual==(server/'pads.tsv').read_text().splitlines()
    sight=[s.split('site-ok ',1)[1] for s in log.splitlines() if '[QuestSurvey] site-ok ' in s]
    assert len(sight)==36 and all(s.endswith('ray=target') for s in sight)
    checks=audit(server,7,True)
    assert len(checks)==25 and all(p['status']=='OK' for p in checks)
    data={}
    for w in extra:
        state=Nbt(gzip.decompress((server/w/'level.dat').read_bytes())).root()['Data']
        pos=[state['Spawn'+k] for k in 'XYZ']
        assert pos==[0,100,0]
        routes=paths(server,w)
        assert routes==paths(root,w)
        data[w]=dict(spawn=pos,paths=routes)
    files=['paper.log','server/paper-1.21.4.jar','server/plugins/AshenRPG.jar','server/plugins/QuestSurvey.jar','server/pads.tsv','server/sites.tsv']
    with (dst/'checked.json').open('x') as f:json.dump(dict(sha256={k:pf.sha(dst/k) for k in files},sites=sight,pads=actual,checks=checks,worlds=data),f,indent=2)
    print(len(sight),len(actual),len(checks),flush=True)
if __name__=='__main__':
    for w in extra:print(w,len(paths(root,w)),flush=True)
    if sys.argv[1:]==['--localhost']:qp.start(extra,pads)
    elif sys.argv[1:]==['--static']:sys.exit(0)
    else:assert sys.argv[1:]==['--verify']
    verify()
