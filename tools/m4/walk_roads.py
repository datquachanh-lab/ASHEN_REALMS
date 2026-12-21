"""Conservative footpath witnesses. Reads only trusted stopped Paper 1.21.4 copies."""
import argparse, hashlib, heapq, json, struct
from functools import lru_cache
from pathlib import Path
from portal_check import read_chunk, block, require, waystone, FLOORS

CLEAR = {"minecraft:"+n for n in "air cave_air short_grass poppy dandelion fern".split()}
BASE = {"minecraft:"+n for n in """
grass_block dirt stone stone_bricks polished_andesite gold_block cobblestone chiseled_stone_bricks
deepslate_tiles deepslate_bricks spruce_planks oak_planks chiseled_deepslate polished_deepslate
cracked_deepslate_tiles cracked_stone_bricks coarse_dirt mossy_stone_bricks mossy_cobblestone
moss_block polished_blackstone_bricks gilded_blackstone cobbled_deepslate gravel andesite granite
sand sandstone cut_sandstone smooth_sandstone white_concrete quartz_block bricks smooth_stone
dark_oak_planks birch_planks spruce_log oak_log packed_mud mud_bricks rooted_dirt tuff calcite
blackstone netherrack end_stone end_stone_bricks obsidian crying_obsidian lodestone""".split()}

def reader(folder):
    @lru_cache(maxsize=128)
    def chunk(cx,cz):
        try:
            return read_chunk(folder,cx,cz)
        except FileNotFoundError:
            return 'missing region'
        except (ValueError,KeyError,struct.error,IndexError) as e:
            return str(e)
    @lru_cache(maxsize=60000)
    def get(x,y,z):
        sections=chunk(x//16,z//16)
        if isinstance(sections,str):return '?'+sections
        try:return block(sections,x,y,z)
        except (ValueError,KeyError,struct.error,IndexError) as e:return '?'+str(e)
    return get

def corridor(x,z,a,b):
    dx,dz=b[0]-a[0],b[1]-a[1]
    u,v=x-a[0],z-a[1]
    length=dx*dx+dz*dz
    t=u*dx+v*dz
    if t<=0:return u*u+v*v<=16
    if t>=length:return (x-b[0])**2+(z-b[1])**2<=16
    return (u*dz-v*dx)**2<=16*length

def walk(get,start,points,end_y=None,limit=100000):
    """Search in waypoint order. State includes altitude and segment, never splice unmatched endpoints."""
    require(len(points)>=2 and list(start[::2])==list(points[0]),"start mismatch")
    unknown={}
    def at(x,y,z):
        value=get(x,y,z)
        if value.startswith('?'):unknown.setdefault((x//16,z//16),value[1:])
        return value
    def valid(x,y,z):
        return at(x,y-1,z) in BASE and at(x,y,z) in CLEAR and at(x,y+1,z) in CLEAR
    def gap(a,b):
        return abs(a[0]-b[0])+abs(a[1]-b[1])
    def failure(reason,p,i):
        x,y,z=p
        return dict(status=reason,last=p,next=points[i],column=[get(x,h,z) for h in range(y-1,y+2)],
                    unknown_chunks=len(unknown),example=next(([a,b,s] for (a,b),s in unknown.items()),None))
    if not valid(*start):return failure('UNKNOWN' if unknown else 'CHECK_START',start,1)
    tail=[0]*len(points)
    for i in range(len(points)-2,0,-1):tail[i]=tail[i+1]+gap(points[i],points[i+1])
    q=[]
    dist={}
    parent={}
    def add(p,i,n,prev):
        while i<len(points)-1 and gap(p[::2],points[i])==0:i+=1
        k=(p,i)
        if k in dist and n>=dist[k]:return
        dist[k]=n
        parent[k]=prev
        rem=gap(p[::2],points[i])+tail[i]
        heapq.heappush(q,(n+rem,rem,n,k))
    add(tuple(start),1,0,None)
    frontier=None
    while q:
        _,rem,n,k=heapq.heappop(q)
        if n!=dist[k]:continue
        p,i=k
        x,y,z=p
        if frontier is None or rem<frontier[0]:frontier=rem,p,i
        if rem==0 and (end_y is None or y==end_y):
            path=[]
            while k is not None:
                path.append(k[0])
                k=parent[k]
            path.reverse()
            return dict(status='WITNESS',steps=len(path)-1,rises=sum(b[1]>a[1] for a,b in zip(path,path[1:])),
                        finish=p,path=path)
        if len(dist)>=limit:return failure('LIMIT',frontier[1],frontier[2])
        for u,v in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if not corridor(u,v,points[i-1],points[i]):continue
            for h in (y,y+1,y-1):
                if not valid(u,h,v):continue
                if h>y and at(x,y+2,z) not in CLEAR:continue
                if h<y and at(u,y+1,v) not in CLEAR:continue
                add((u,h,v),i,n+1,k)
    return failure('UNKNOWN' if unknown else 'CHECK_ROAD',frontier[1],frontier[2])

def book(filename='DAWNWATCH_ROUTES.html'):
    raw=(Path(__file__).resolve().parents[2]/'review/m4'/filename).read_text(encoding='utf8')
    data=json.loads(raw.split("const worlds=",1)[1].split(",sha='",1)[0])
    require(tuple(d['world'] for d in data)==FLOORS,'unexpected directory')
    return data

def survey(root,d,full=False):
    folder=root/d['world']
    require(folder.resolve(strict=True)==folder and (folder/'region').is_dir(),'world path')
    start=d['city']
    if d['floor']==1:require(tuple(start)==waystone(root),'custom waystone, review first segment')
    terrain=reader(folder)
    bx,by,bz=d['back']
    def get(x,y,z):
        if abs(x-bx)<=1 and abs(z-bz)<=1 and y==by:return 'portal'
        return terrain(x,y,z)
    result={}
    for j in range(1,12):
        points=d['paths'][f'0-{j}']
        goal=d['zones'][j-1]['gate'] if j<=6 else d['minis'][j-7]['stand'] if j<=10 else d['guardian']['rally']
        require(points[-1]==(goal if len(goal)==2 else goal[::2]),'end mismatch')
        row=walk(get,start,points,goal[1] if len(goal)==3 else None)
        if 'path' in row and not full:
            row['sha256']=hashlib.sha256(json.dumps(row.pop('path'),separators=(',',':')).encode()).hexdigest()
        result[str(j) if j<=6 else 'B'+str(j-6) if j<=10 else 'G']=row
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('server',type=Path)
    p.add_argument('--floors',type=int,choices=range(1,8),default=1)
    p.add_argument('--full',action='store_true')
    args=p.parse_args()
    report={d['world']:survey(args.server.resolve(strict=True),d,args.full) for d in book()[:args.floors]}
    print(json.dumps(report,indent=2))
    if any(row['status']!='WITNESS' for world in report.values() for row in world.values()):raise SystemExit(2)
