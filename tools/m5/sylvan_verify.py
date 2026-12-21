"""Check exported Sylvaris biome IDs and waypoints independently of the world generator."""
import json,sys,struct,zlib,hashlib
from pathlib import Path
from collections import Counter
from PIL import Image,ImageDraw
import numpy as np
from sylvaris import source
from portal_check import Nbt
from walk_roads import reader,walk,book,BASE
from arena_check import evaluate

def biomes(world,number=2):
    cnt=Counter()
    for p in sorted((world/'region').glob('*.mca')):
        data=p.read_bytes()
        for offset in struct.unpack_from('>1024I',data):
            if offset==0:continue
            base=(offset>>8)*4096
            n,typ=struct.unpack_from('>IB',data,base)
            assert typ==2
            chunk=Nbt(zlib.decompress(data[base+5:base+4+n])).root()
            x=chunk['xPos']*16;z=chunk['zPos']*16
            if (x-350)**2+(z-178)**2<145**2:exp='swamp'
            elif z<-460:exp='old_growth_birch_forest'
            elif x>=0 and z<0:exp='flower_forest'
            else:exp='dark_forest'
            if number==3:
                exp='dripstone_caves' if -760<x<760 and -760<z<760 else 'stony_peaks'
                if (x+232)**2+(z-28)**2<142**2:exp='lush_caves'
                if (x-371)**2+(z-216)**2<135**2:exp='eroded_badlands'
            if number==4:
                exp='river' if abs(x)<90 else 'desert' if abs(z)>700 else 'eroded_badlands' if x<0 else 'badlands'
            if number==5:exp='swamp' if max(abs(x),abs(z))>820 else 'taiga' if z<-450 else 'forest' if x>350 else 'dark_forest'
            if number==6:exp='frozen_peaks' if x<-120 and z<10 else 'jagged_peaks' if z<-420 else 'windswept_hills' if x>380 else 'stony_peaks'
            if number==7:exp='deep_ocean' if max(abs(x),abs(z))>900 else 'sunflower_plains' if x<0 else 'meadow' if z<0 else 'plains'
            assert len(chunk['sections'])==24
            assert all(s['biomes']=={'palette':['minecraft:'+exp]} for s in chunk['sections']),(x,z,exp)
            cnt[exp]+=1
    assert sum(cnt.values())==24964 and len(cnt)==4
    print(cnt,flush=True)
    return cnt

def audit(root,saved=None,number=2):
    assert __debug__
    d=source(number)
    feet=d['city'][1]
    assert number in (2,3,4,5,6,7)
    world=(saved if saved else root/'anvil')/d['world']
    raw=reader(world)
    bx,by,bz=d['back']
    def at(a,h,b):return 'portal' if abs(a-bx)<=1 and abs(b-bz)<=1 and h==by else raw(a,h,b)
    assert all(raw(bx+i,by-1,bz+j)=='minecraft:gold_block' for i in range(-1,2) for j in range(-1,2))
    if number==2:assert at(14,74,83)=='minecraft:sea_lantern' and at(-14,74,83)=='minecraft:sea_lantern'
    if number>=6:assert all(at(x,feet+46,84)==('minecraft:shroomlight' if number==6 else 'minecraft:sea_lantern') for x in (-19,19))
    if number==5:assert at(0,111,84)=='minecraft:black_concrete' and at(-5,111,84)=='minecraft:pearlescent_froglight'
    if number==3:assert all(at(i,67,83)=='minecraft:ochre_froglight' for i in (-14,14))
    if number==4:
        assert at(-6,100,77)=='minecraft:ochre_froglight' and at(8,93,79)=='minecraft:waxed_exposed_cut_copper'
        exits=json.loads((root/'features.json').read_bytes())['exits']
        assert len(exits)>=5
        for x,z,dx,dz in exits:
            for t in (-1,0,1):
                for k in range(18):
                    a,b=x+dx*k-t*dz,z+dz*k+t*dx
                    assert raw(a,65-k,b) in BASE|{'minecraft:ochre_froglight'},(a,b,k,raw(a,65-k,b))
                    assert all(raw(a,h,b)=='minecraft:air' for h in range(66-k,69-k))
            # A river can meet the 3-wide bottom tread on the side or at the front.
            entries=[(x+dx*k-t*dz,z+dz*k+t*dx) for k,t in [(18,0),(17,2),(17,-2)]]
            assert any(raw(i,48,j)=='minecraft:water' and all(raw(i,h,j)=='minecraft:air' for h in (49,50,51)) for i,j in entries)
    rows={}
    def trace(name,start,pts,end,read=at):
        check=walk(read,start,pts,end)
        assert check['status']=='WITNESS',(name,check)
        rows[name]=check['steps']
    for pair,pts in book()[number-1]['paths'].items():
        i,j=map(int,pair.split('-'))
        x,z=d['zones'][i-1]['center'] if i else d['city'][::2]
        trace(pair,[x,feet,z],pts,d['guardian']['rally'][1] if j==11 else feet)
    assert len(rows)==65
    trace('return',d['city'],d['roads_xz'][-1],feet,raw)
    for a in d['npc']:trace(a['id'],d['city'],a['via'],feet)
    for a in d['zones']:trace(a['name'],[a['gate'][0],feet,a['gate'][1]],[a['gate'],a['center']],feet)
    print('walks',len(rows),flush=True)
    g=d['guardian']
    guardian=evaluate(number,d['world'],g['id'],g['center'],raw,True)
    assert guardian['status']=='OK' and all(guardian['flanks']),guardian
    pads={}
    for q in d['zones']:
        cx,cz=q['center']
        p=Image.new('1',(101,101))
        ImageDraw.Draw(p).polygon([(x-cx+50,z-cz+50) for x,z in q['polygon']],fill=1)
        cells=np.asarray(p).copy()
        h=max(q['spawn_air'],q['elite_air'])
        r=max(q['spawn_width'],q['elite_width'])//2
        for j,i in np.argwhere(cells):
            x=cx+int(i)-50;z=cz+int(j)-50
            cells[j,i]=raw(x,feet-1,z) in BASE and all(raw(x,k,z)=='minecraft:air' for k in range(feet,feet+h))
        count=sum(int(cells[j-r:j+r+1,i-r:i+r+1].all()) for i in range(6,95) for j in range(6,95) if 18**2<=(i-50)**2+(j-50)**2<=44**2)
        assert count>0
        pads[q['name']]=dict(count=count,width=r*2+1,clear=h)
    print(pads,flush=True)
    if saved:return dict(paths=rows,guardian=guardian,static_sites=pads)
    proof={'paths':rows,'guardian':guardian,'static_sites':pads,'biomes':biomes(world,number),'regions_zip':hashlib.sha256((root/'anvil'/(d['name']+'-Regions.zip')).read_bytes()).hexdigest()}
    with (root/(d['name'].lower()+'-qa.json')).open('x',encoding='utf8') as f:json.dump(proof,f,indent=2,ensure_ascii=False)
if __name__=='__main__':audit(Path(sys.argv[1]).resolve(strict=True),number=int(sys.argv[2]) if len(sys.argv)>2 else 2)
