"""Verify interaction routes in exported or cleanly stopped summit worlds."""
import sys,json,heapq
from pathlib import Path
from sylvan_verify import source,reader,BASE
from heritage_build import refs

def check(n,parent):
    d=source(n)
    raw=reader(parent.resolve(strict=True)/d['world'])
    ground=BASE|{'minecraft:'+b for b in 'pearlescent_froglight ochre_froglight verdant_froglight dark_oak_wood tuff_bricks polished_tuff chiseled_tuff gold_block shroomlight sea_lantern polished_deepslate polished_basalt quartz_block cracked_deepslate_tiles deepslate_tiles'.split()}
    start=tuple(d['city'])
    def walk(origin,target):
        x,y,z=target
        def gap(p):return sum(abs(a-b) for a,b in zip(target,p))
        todo=[(0,0,origin)]
        cost={origin:0}
        while todo:
            _,k,p=heapq.heappop(todo)
            if k!=cost[p]:continue
            a,b,c=p
            if gap(p)==1 and b==y:return p,k
            for i,j in [(a+1,c),(a-1,c),(a,c+1),(a,c-1)]:
                if abs(i)>264 or abs(j)>245:continue
                for h in (b,b+1,b-1):
                    q=(i,h,j)
                    if cost.get(q,100000)<=k+1 or raw(i,h-1,j) not in ground:continue
                    if any(raw(i,u,j)!='minecraft:air' for u in range(h,max(b,h)+2)):continue
                    if h>b and raw(a,b+2,c)!='minecraft:air':continue
                    cost[q]=k+1
                    heapq.heappush(todo,(k+1+2*gap(q),k+1,q))
        raise ValueError((origin,target,len(cost)))
    result=[]
    for x,y,z,m in refs(n)+refs(n)[:1] if len(refs(n))>1 else refs(n):
        assert raw(x,y,z)=='minecraft:'+m,(x,y,z,m,raw(x,y,z))
        endpoint,steps=walk(start,(x,y,z))
        result.append(dict(site=m,start=start,end=endpoint,steps=steps))
        start=endpoint
    return result
if __name__=='__main__':
    n=int(sys.argv[1])
    root=Path(sys.argv[2])
    if len(sys.argv)==3:print(json.dumps(check(n,root)))
    else:
        before=check(n,root/'anvil')
        after=check(n,Path(sys.argv[3]))
        assert before==after
        with (root/'quest-walk.json').open('x') as f:json.dump(dict(export=before,saved=after),f,indent=2)
        print(after)
