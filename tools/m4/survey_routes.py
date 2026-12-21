"""Conservative footpaths in a stopped, local M4 Anvil save. No writes to the world."""
from pathlib import Path
import math, struct, io, zlib, re, collections, json, hashlib, sys
import numpy as np

def nbt(raw):
    src=io.BytesIO(raw)
    def read(fmt):return struct.unpack('>'+fmt,src.read(struct.calcsize('>'+fmt)))[0]
    def string():return src.read(read('H')).decode('utf8',errors='replace')
    def value(kind):
        if 1<=kind<=6:return read('bhiqfd'[kind-1])
        if kind==8:return string()
        if kind==9:
            sub=read('B')
            return [value(sub) for _ in range(read('i'))]
        if kind==10:
            d={}
            while t:=read('B'):
                name=string()
                d[name]=value(t)
            return d
        if kind in (7,11,12):
            n=read('i')
            w={7:1,11:4,12:8}[kind]
            return np.frombuffer(src.read(n*w),dtype='>u'+str(w))
        raise ValueError(kind)
    assert read('B')==10
    string()
    return value(10)

class Tile:
    def __init__(self,world,x,z,r):
        self.x=x-r
        self.z=z-r
        self.size=2*r+1
        self.names=['unknown','air']
        self.blocks=np.zeros((48,self.size,self.size),dtype=np.uint16)
        regions=world/'region'
        for i in range(self.x//16,(x+r)//16+1):
            for j in range(self.z//16,(z+r)//16+1):
                file=regions/f'r.{i//32}.{j//32}.mca'
                if not file.exists():continue
                with file.open('rb') as f:
                    f.seek(4*(i%32+32*(j%32)))
                    offset=int.from_bytes(f.read(3),'big')*4096
                    if not offset:continue
                    f.seek(offset)
                    n=int.from_bytes(f.read(4),'big')
                    assert f.read(1)==b'\x02'
                    tag=nbt(zlib.decompress(f.read(n-1)))
                assert tag['xPos']==i and tag['zPos']==j
                if tag['Status']!='minecraft:full':continue
                sx,sz=i*16-self.x,j*16-self.z
                ix,iz=max(sx,0),max(sz,0)
                ex,ez=min(sx+16,self.size),min(sz+16,self.size)
                for sec in tag['sections']:
                    y=sec['Y']
                    if not 4<=y<=6:continue
                    states=sec['block_states']
                    ids=[]
                    for entry in states['palette']:
                        name=entry['Name'].removeprefix('minecraft:')
                        if name not in self.names:self.names.append(name)
                        ids.append(self.names.index(name))
                    dest=self.blocks[16*(y-4):16*(y-3),iz:ez,ix:ex]
                    if len(ids)==1:dest[:]=ids[0]
                    else:
                        bits=max(4,(len(ids)-1).bit_length())
                        per=64//bits
                        unpacked=((states['data'][:,None]>>(np.arange(per,dtype=np.uint64)*bits)) & ((1<<bits)-1)).ravel()[:4096]
                        dest[:]=np.array(ids)[unpacked].reshape(16,16,16)[:,iz-sz:ez-sz,ix-sx:ex-sx]
        self.clear=np.isin(self.blocks,[i for i,n in enumerate(self.names) if n in ('air','cave_air','short_grass','poppy')])
        solid={'grass_block','dirt','stone_bricks','polished_andesite','gold_block','cobblestone','chiseled_stone_bricks',
               'deepslate_tiles','deepslate_bricks','spruce_planks','oak_planks','chiseled_deepslate','polished_deepslate',
               'cracked_deepslate_tiles','cracked_stone_bricks','coarse_dirt','mossy_stone_bricks','mossy_cobblestone',
               'moss_block','polished_blackstone_bricks','gilded_blackstone','cobbled_deepslate','gravel'}
        support=np.isin(self.blocks,[i for i,n in enumerate(self.names) if n in solid])
        self.walk=support[:-2]&self.clear[1:-1]&self.clear[2:]
    def at(self,x,y,z):
        return self.names[self.blocks[y-64,z-self.z,x-self.x]]
    def route(self,start,targets):
        def local(pt):
            x,y,z=pt
            return x-self.x,y-65,z-self.z
        root=local(start)
        assert self.walk[root[1],root[2],root[0]],start
        seen={root:None}
        queue=collections.deque([root])
        while queue:
            x,y,z=queue.popleft()
            for a,b in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
                if not (0<=a<self.size and 0<=b<self.size):continue
                for h in (y,y+1,y-1):
                    v=(a,h,b)
                    if not 0<=h<45 or v in seen or not self.walk[h,b,a]:continue
                    if h>y and not self.clear[y+3,z,x] or h<y and not self.clear[h+3,b,a]:continue
                    seen[v]=(x,y,z)
                    queue.append(v)
        result={}
        for name,pt in targets.items():
            p=local(pt)
            if p not in seen:
                result[name]=None
                continue
            path=[]
            while p is not None:
                path.append([self.x+p[0],p[1]+65,self.z+p[2]])
                p=seen[p]
            result[name]=path[::-1]
        return result

def measure(run):
    world=run/'server/floor_01_valthera'
    log=(run/'paper.log').read_text(errors='replace')
    assert 'All dimensions are saved' in log and 'survey-verified=8' in log
    north='survey-built=70 ' in log
    pts={n:tuple(map(int,xyz.split(','))) for n,xyz in re.findall(r'survey-(?:npc|lair)=(\w+) site=([0-9,-]+)',log)}
    pts['guardian']=tuple(map(int,re.search(r'survey-guardian=([0-9,-]+)',log)[1].split(',')))
    assert len(pts)==8
    results={}
    for tag,x,z,r,start,targets in [
        ('city',95,175,117,(95,66,175),{**{k:v for k,v in pts.items() if k.startswith('npc')},'south':(95,66,290),'north':(95,66,60)}),
        ('sanctum',480,480,70,(480,66,417) if north else (425,66,480),{'guardian':pts['guardian']})]:
        tile=Tile(world,x,z,r)
        paths=tile.route(start,targets)
        results[tag]=(tile,paths)
    if north:
        route=[(95,290),(95,370),(195,370),(295,370),(395,370),(480,370),(480,417)]
        for idx,((x,z),(u,v)) in enumerate(zip(route,route[1:])):
            tile=Tile(world,(x+u)//2,(z+v)//2,52)
            paths=tile.route((x,66,z),{'next':(u,66,v)})
            results[f'road{idx}']=(tile,paths)
    for line in (world/'datapacks/survey/lairs.txt').read_text().splitlines():
        name,x,y,z=line.split()
        x,z=int(x),int(z)
        tile=Tile(world,x,z,26)
        results[name]=(tile,tile.route((x,66,z-25),{name:pts[name]}))
    return results

if __name__=='__main__':
    data=measure(Path(sys.argv[1]))
    for label,(tile,paths) in data.items():
        print(label,{k:len(v)-1 if v else None for k,v in paths.items()})
