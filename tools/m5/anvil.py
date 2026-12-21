"""Export a new Anvil region directory only. Never open or modify a server save."""
import sys,struct,zlib,json
from functools import lru_cache
from pathlib import Path
import numpy as np
from clearance import load
from schematic import compound,number,tag
from portal_check import read_chunk,block
from walk_roads import survey,book

def string(s):
    data=s.encode()
    return struct.pack('>H',len(data))+data
def text(key,s):return tag(8,key,string(s))
def sequence(name,kind,values):
    return tag(9,name,struct.pack('>Bi',kind,len(values))+b''.join(values))
def state(s):
    name,_,props=s.partition('[')
    m=text('Name','minecraft:'+name)
    if props:m+=compound('Properties',*(text(*item.split('=')) for item in props[:-1].split(',')))
    return m+b'\0'
def storage(ids,packed=b''):
    return compound('block_states',sequence('palette',10,[keys[i] for i in ids]),packed)
@lru_cache(None)
def single(n):return storage([n])
def compress(data):
    vals=data.ravel()
    ids=np.flatnonzero(np.bincount(vals))
    if len(ids)==1:return single(ids[0])
    bits=max(4,(len(ids)-1).bit_length())
    per=64//bits
    lut=np.zeros(len(keys),dtype=np.uint64)
    lut[ids]=np.arange(len(ids))
    part=np.zeros((4096+per-1)//per*per,dtype=np.uint64)
    part[:4096]=lut[vals]
    shifted=part.reshape(-1,per)<<(np.arange(per,dtype=np.uint64)*bits)
    arr=np.bitwise_or.reduce(shifted,axis=1).astype('>u8')
    return storage(ids,tag(12,'data',struct.pack('>i',len(arr))+arr.tobytes()))

@lru_cache(None)
def biomes(name):
    return compound('biomes',sequence('palette',8,[string('minecraft:'+name)]))

def chunk(cx,cz):
    ax,az=cx*16,cz*16
    a,b=max(x,ax),max(z,az)
    c,d=min(x+w,ax+16),min(z+w,az+16)
    biome='snowy_taiga' if az<-448 or (ax<-384 and az<-80) else 'taiga'
    tile=np.zeros((128,16,16),dtype='u1')
    tile[:10]=rock
    tile[10:,b-az:d-az,a-ax:c-ax]=v[:,b-z:d-z,a-x:c-x]
    if np.all(tile[29]==water):biome='cold_ocean'
    if index==2:
        # Continue the shore to the full chunk edge, sealing the outer rim.
        if a!=ax or b!=az or c!=ax+16 or d!=az+16:
            tile[:33]=rock
            tile[33:35]=pal.index('grass_block')
            tile[10:,b-az:d-az,a-ax:c-ax]=v[:,b-z:d-z,a-x:c-x]
        biome='flower_forest' if ax>=0 and az<0 else 'dark_forest'
        if (ax-350)**2+(az-178)**2<145**2:biome='swamp'
        elif az<-460:biome='old_growth_birch_forest'
    if index==3:
        if a!=ax or b!=az or c!=ax+16 or d!=az+16:
            tile[:26]=rock
            tile[10:,b-az:d-az,a-ax:c-ax]=v[:,b-z:d-z,a-x:c-x]
        biome='stony_peaks' if max(abs(ax),abs(az))>=760 else 'dripstone_caves'
        if (ax+232)**2+(az-28)**2<142**2:biome='lush_caves'
        if (ax-371)**2+(az-216)**2<135**2:biome='eroded_badlands'
    if index==4:
        if a!=ax or b!=az or c!=ax+16 or d!=az+16:
            tile[:20]=rock
            tile[10:,b-az:d-az,a-ax:c-ax]=v[:,b-z:d-z,a-x:c-x]
        biome='eroded_badlands' if ax<0 else 'badlands'
        if abs(ax)<90:biome='river'
        elif abs(az)>700:biome='desert'
    if index==5:
        if a!=ax or b!=az or c!=ax+16 or d!=az+16:
            tile[:27]=rock
            tile[10:,b-az:d-az,a-ax:c-ax]=v[:,b-z:d-z,a-x:c-x]
        biome='swamp' if max(abs(ax),abs(az))>820 else 'taiga' if az<-450 else 'forest' if ax>350 else 'dark_forest'
    if index in (6,7):
        if a!=ax or b!=az or c!=ax+16 or d!=az+16:
            tile[:30 if index==6 else 18]=rock
            tile[10:,b-az:d-az,a-ax:c-ax]=v[:,b-z:d-z,a-x:c-x]
        biome='frozen_peaks' if ax<-120 and az<10 else 'jagged_peaks' if az<-420 else 'windswept_hills' if ax>380 else 'stony_peaks'
        if index==7:biome='deep_ocean' if max(abs(ax),abs(az))>900 else 'sunflower_plains' if ax<0 else 'meadow' if az<0 else 'plains'
    sections=[]
    for k in range(-4,20):
        if k==-4:s=base
        elif k<2:s=single(rock)
        elif k>=10:s=single(0)
        else:s=compress(tile[(k-2)*16:(k-1)*16])
        sections.append(tag(1,'Y',struct.pack('b',k))+s+biomes(biome)+b'\0')
    entities=[]
    if np.isin(tile,banners).any():
        for dy,dz,dx in np.argwhere(np.isin(tile,banners)):
            entities.append(text('id','minecraft:banner')+number('x',dx+ax)+number('y',dy+32)+number('z',dz+az)+b'\0')
    for idx,entity in functional.items():
        for dy,dz,dx in np.argwhere(tile==idx):
            entities.append(text('id','minecraft:'+entity)+number('x',dx+ax)+number('y',dy+32)+number('z',dz+az)+b'\0')
    blob=compound('',number('DataVersion',4189),number('xPos',cx),number('zPos',cz),
        number('yPos',-4),text('Status','minecraft:full'),tag(4,'LastUpdate',bytes(8)),
        tag(4,'InhabitedTime',bytes(8)),tag(1,'isLightOn',bytes(1)),sequence('sections',10,sections),
        sequence('block_entities',10,entities),sequence('block_ticks',10,[]),sequence('fluid_ticks',10,[]),
        compound('structures',compound('starts'),compound('References')))
    return zlib.compress(blob,3)

if __name__=='__main__':
    folder=Path(sys.argv[1]).resolve(strict=True)
    (x,y,z),v,pal=load(folder)
    assert (x,y,z)==(-1250,42,-1250) and v.shape==(118,2500,2500)
    w=2500
    root=folder/'anvil'
    index=int(sys.argv[2]) if len(sys.argv)>2 else 1
    assert index in (1,2,3,4,5,6,7)
    plan=book()[index-1]
    world=root/plan['world']
    assert len(pal)<255
    region=world/'region'
    region.mkdir(parents=True,exist_ok=False)
    keys=[state(p) for p in pal+['bedrock']]
    rock=pal.index('stone')
    water=pal.index('water')
    functional={i:s.split('[')[0] for i,s in enumerate(pal) if s.split('[')[0] in ('bell','lectern','beacon','chiseled_bookshelf')}
    banners=[i for i,s in enumerate(pal) if s.startswith('cyan_wall_banner')]
    floor=np.full((16,16,16),rock,dtype='u1')
    floor[0]=len(pal)
    base=compress(floor)
    total=0
    for rz in range(-3,3):
        for rx in range(-3,3):
            header=bytearray(8192)
            with (region/f'r.{rx}.{rz}.mca').open('xb') as file:
                file.write(header)
                for cz in range(max(-79,rz*32),min(79,rz*32+32)):
                    for cx in range(max(-79,rx*32),min(79,rx*32+32)):
                        raw=chunk(cx,cz)
                        n=(len(raw)+5+4095)//4096
                        assert 0<n<256
                        struct.pack_into('>I',header,(cz%32*32+cx%32)*4,file.tell()//4096*256+n)
                        file.write(struct.pack('>IB',len(raw)+1,2)+raw+bytes(4096*n-5-len(raw)))
                        total+=1
                file.seek(0)
                file.write(header)
        print('region row',rz,'chunks',total,flush=True)
    assert total==158**2
    results=survey(root,plan)
    (root/'routes.json').write_text(json.dumps(results,indent=2),encoding='utf8')
    print({name:row['status'] for name,row in results.items()})
    assert all(row['status']=='WITNESS' for row in results.values())
