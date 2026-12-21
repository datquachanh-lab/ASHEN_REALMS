"""Find walkable four-neighbour paths with full footing and a clear head and jump arc."""
from collections import deque
from functools import lru_cache
from pathlib import Path
import sys,json,hashlib
from clearance import load
from hunts import sites
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'m4'))
from walk_roads import BASE

def check(src):
    (x0,y0,z0),data,pal=load(src)
    allowed={x.split(':')[-1] for x in BASE}|set('snow_block white_wool yellow_wool blue_wool red_wool cyan_wool orange_wool polished_diorite waxed_cut_copper'.split())
    good={i for i,p in enumerate(pal) if p.split('[')[0] in allowed}
    @lru_cache(maxsize=200000)
    def valid(x,y,z):
        return (data[y-y0-1,z-z0,x-x0] in good and
                all(b==0 for b in data[y-y0:y-y0+3,z-z0,x-x0]))
    def find(start,end):
        a,b,c=start
        assert valid(*start) and valid(*end),(start,end)
        q=deque([start])
        back={start:None}
        while q:
            point=q.popleft()
            if point==end:break
            x,y,z=point
            for i,j in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
                if abs(i-a)+abs(j-c)>abs(a-end[0])+abs(c-end[2])+14:continue
                if abs(i-95)<=1 and abs(j-212)<=1:continue
                for k in (y,y+1,y-1):
                    nxt=i,k,j
                    if nxt not in back and valid(*nxt):
                        back[nxt]=point
                        q.append(nxt)
        if end not in back:raise ValueError(('no approach',start,end))
        p=end
        trail=[]
        while p:
            trail.append(p)
            p=back[p]
        return trail[::-1]
    result={}
    grade=json.loads(Path('review/m4/grade-book.json').read_bytes())['floors'][0]
    for index,(a,b,u,v,h,w,d) in enumerate(sites):
        region=grade['zones'][index]
        x,z=region['center']
        target=(a+v*d,h+1,b-u*d)
        if index==0:target=(a,h+2,b+11)
        if index==4:target=(a,h+1,b)
        result[region['name']]=find((x,66,z),target)
    for i,tx in [(1,131),(2,61),(3,128),(4,62)]:
        info=grade['npc'][i]
        result[info['id']]=find(tuple(info['pos']),(tx,66,info['pos'][2]))
    for name,path in result.items():print(name,len(path)-1,'steps',path[-1])
    with (src/'approaches.json').open('x',encoding='utf8') as f:
        json.dump(result,f,ensure_ascii=False)
if __name__=='__main__':check(Path(sys.argv[1]))
