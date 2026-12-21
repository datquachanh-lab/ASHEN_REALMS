"""Assemble an isolated quest edition from the seven reviewed terrain exports."""
import sys,json,re,math,hashlib,struct,zlib
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from collections import defaultdict
import numpy as np
import schematic,anvil as av
from walk_roads import BASE,reader,book,walk
ROOT=Path('review/m5')
SRC=Path('src/main/java/com/ashenrealms/rpg/world/valthera/Heritage.java')
inputs=['m5_floor07','sylworld08','khazworld06','drakworld04','noctworld04','dracoworld01','skyworld02']
def read(p):return json.loads(p.read_bytes())
def digest(data):return hashlib.sha256(data).hexdigest()
def refs(n):
    src=re.split(r'\(Race\.',SRC.read_text(encoding='utf8'))[n]
    assert int(src.split(',')[1])==n
    return [(int(x),int(y),int(z),m.lower()) for x,y,z,m in re.findall(r'site\((-?\d+),(\d+),(-?\d+),"([A-Z_]+)"',src)]
def scheme(n,volume=None):
    d=read(Path('review/m4/grade-book.json'))['floors'][n-1]
    path=Path('.runtime_sandbox')/inputs[n-1]
    v=volume[0] if volume else np.memmap(path/'south.bin',offset=24,dtype='>u2',mode='r',shape=(118,2500,2500))
    pal=volume[1] if volume else read(path/'palette.json')
    keep={(i,j):(fy,a) for j,l,r,fy,a,_ in d['cross_sections'] for i in range(l,r+1)}
    delta={}
    def get(x,y,z):return delta.get((x,y,z),pal[v[y-42,z+1250,x+1250]])
    def put(x,y,z,m):
        assert 42<=y<160
        delta[x,y,z]=m
    base=d['city'][1]
    floor,edge,lamp=[
        ('spruce_planks','dark_oak_wood','ochre_froglight'),
        ('dark_oak_planks','spruce_log','verdant_froglight'),
        ('polished_andesite','waxed_cut_copper','ochre_froglight'),
        ('packed_mud','red_sandstone','shroomlight'),
        ('deepslate_tiles','crying_obsidian','sea_lantern'),
        ('polished_deepslate','polished_basalt','shroomlight'),
        ('quartz_block','gold_block','sea_lantern')][n-1]
    def lane(x,y,z,dx,dz,length,end,r=1):
        for t in range(length+1):
            h=y+round((end-y)*t/length)
            for k in range(-r,r+1):
                i,j=x+t*dx+k*dz,z+t*dz-k*dx
                put(i,h-1,j,floor)
                for a in range(4):put(i,h+a,j,'air')
                if (i,j) not in keep:
                    for a in range(h-2,max(h-5,42),-1):
                        if get(i,a,j)!='air':break
                        put(i,a,j,edge)
                if abs(k)==r and t%7==2:put(i,h-1,j,'chiseled_stone_bricks')
    def room(x,y,z,r):
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                u,w=x+i,z+j
                put(u,y-1,w,floor)
                for k in range(5):put(u,y+k,w,'air')
                if abs(i)==abs(j)==r:
                    for k in range(5):put(u,y+k,w,lamp if k==3 else edge)
                if get(u,y+5,w)!='air':put(u,y+5,w,edge if abs(j)==r or abs(i)==r else floor)
    sites=refs(n)
    if n!=5:
        x,y,z,_=sites[0]
        for i in range(-1,2):
            for j in range(-1,2):
                put(x+i,y-1,z+j,floor)
                for h in range(y,y+3):put(x+i,h,z+j,'air')
    if n==1:
        room(-156,70,96,3)
        lane(-155,70,96,0,1,9,70)
        lane(-155,70,105,-1,0,9,70)
        lane(-164,70,105,0,1,7,66)
        lane(-164,66,112,1,0,20,66)
        room(-88,68,122,4)
        lane(-88,68,119,0,-1,28,66)
    if n==2:
        room(144,78,-64,3)
        lane(144,78,-62,-1,0,11,78)
        lane(133,78,-62,0,-1,15,70)
        lane(133,70,-77,1,0,26,70)
        room(196,68,-112,3)
        lane(196,68,-111,0,1,16,70)
    if n==3:
        room(-178,54,54,4)
        lane(-179,54,54,-1,0,17,62)
        room(88,62,36,4)
        lane(88,62,37,0,1,16,62)
        lane(88,62,53,-1,0,52,62)
    if n==6:
        lane(114,80,-46,1,0,33,84)
        room(148,84,-46,3)
        room(218,98,-82,3)
        # Two parallel basalt curbs flank the timed run. Keep both interaction blocks off the tread.
        for t in range(71):
            h=84+t//5
            z=-44-round(36*t/70)
            for k in range(-2,3):
                i,j=148+t,z+k
                put(i,h-1,j,floor)
                put(i,h-2,j,edge)
                for a in range(4):put(i,h+a,j,'air')
                if abs(k)==2:
                    put(i,h-1,j,lamp if t%7==0 else edge)
                    if t%7==0:
                        for a in range(h-3,68,-1):
                            if get(i,a,j)!='air':break
                            put(i,a,j,edge)
    if n==7:
        room(-148,116,-42,3)
        room(-224,128,-74,3)
        lane(-148,116,-40,0,1,14,116)
        lane(-148,116,-26,1,0,16,108)
        lane(-132,108,-26,0,-1,16,108)
        for t in range(77):
            x,z=-148-t,-40-round(t*32/76)
            y=116+round(t*12/76)
            for j in range(-2,3):
                put(x,y-1,z+j,floor if abs(j)<2 else lamp if t%6==0 else edge)
                put(x,y-2,z+j,'calcite')
                for h in range(4):put(x,y+h,z+j,'air')
    states={'lectern':'[facing=east,has_book=false,powered=false]','red_banner':'[rotation=0]','loom':'[facing=north]','water_cauldron':'[level=3]','chiseled_bookshelf':'[facing=west,'+','.join('slot_'+str(i)+'_occupied=false' for i in range(6))+']'}
    if n!=5:
        for x,y,z,m in sites:
            put(x,y,z,m+states.get(m,''))
            if m=='red_banner':put(x,y+1,z,'air')
    delta={pos:m for pos,m in delta.items() if pal[v[pos[1]-42,pos[2]+1250,pos[0]+1250]]!=m}
    conflict=[(x,y,z,m) for (x,y,z),m in delta.items() if (x,z) in keep and keep[x,z][0]<=y<sum(keep[x,z]) and m!='air']
    return d,sites,delta,conflict,v,pal
if __name__=='__main__':
    for n in range(1,8):
        d,sites,delta,conflict,v,pal=scheme(n)
        print(n,len(delta),len(conflict),conflict[:6])
