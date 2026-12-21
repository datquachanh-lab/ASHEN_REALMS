from pathlib import Path
import json,math,os,random,struct,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw
from sylvan_world import field,N,O,Y,H
from sylvaris import source
from clearance import check
import summit_gate
SITES={6:[(195,249),(-193,259),(-337,-89),(286,336),(100,-657),(-631,-392)],
       7:[(-228,-129),(165,-274),(385,-262),(-289,402),(541,524),(-175,-784)]}
def build(out,num):
    assert num in (6,7)
    sky=num==7
    if sky:import sky_palace as palace,sky_arenas as arenas,sky_hunts as hunts,sky_sentinel as guardian
    else:import draco_keep as palace,draco_arenas as arenas,draco_hunts as hunts,crimson_lord as guardian
    sites=dict(enumerate(SITES[num],1))
    d=source(num)
    base=d['city'][1]-1
    assert not out.exists()
    ids={'air':0}
    def key(m):return ids.setdefault(m,len(ids))
    z,x=np.ogrid[-O:O,-O:O]
    x=x.astype('f');z=z.astype('f')
    def radius(a,b):return np.hypot(x-a,z-b)
    keep=np.zeros((N,N),'u1')
    levels=np.zeros_like(keep)
    markers=[]
    for j,a,b,h,n,m in d['cross_sections']:
        levels[O+j,O+a:O+b+1]=h-1
        keep[O+j,O+a:O+b+1]=n
        if m in (2,4):markers.extend((i,j,m) for i in range(a,b+1))
    def protected(i,j):return bool(keep[O+j,O+i])
    road=field(d['roads_xz']+[p['via'] for p in d['npc']],52)
    flat=np.maximum(abs(x)-69,abs(z+59)-65)
    flat=np.minimum(flat,np.maximum(abs(x)-42,abs(z-46)-60))
    paths=[]
    # The two citadels have their own residential terraces and four cross streets.
    flat=np.minimum(flat,np.maximum(abs(x)-161,abs(z+6)-144))
    for j in (-123,6,62,121):paths.append([(-117,j),(117,j)])
    for i in (-124,-67,67,124):paths.append([(i,-118),(i,106)])
    for r in (29,):paths.append([(round(r*math.cos(t)),round(r*math.sin(t))) for t in np.linspace(0,math.tau,84)])
    for area in d['zones']:
        a,b=area['center'];i,j=sites[area['zone']]
        flat=np.minimum(flat,radius(a,b)-85)
        flat=np.minimum(flat,radius(i,j)-35)
        length=math.hypot(a-i,b-j)
        paths.append([(a,b),(round(i+(a-i)*28/length),round(j+(b-j)*28/length))])
        paths.append([(round(i+28*math.cos(t)),round(j+28*math.sin(t))) for t in np.linspace(0,math.tau,56)])
    for a in d['grades']:
        flat=np.minimum(flat,radius(a['x'],a['z'])-(107 if a['key']!='G' else 73))
    flat=np.minimum(flat,np.maximum(abs(x)-78,abs(z-987)-35))
    route=np.minimum(road,field(paths,48))
    stone=key('stone');wet=key('water')
    noise=np.sin(x/21-z/13)*4+np.cos(x/8+z/15)*2+np.sin(z/4+x/6)
    inner=np.maximum(abs(x),abs(z))
    cold=(x<-120)&(z<10)
    if sky:
        shape=Image.new('L',(N,N))
        for poly in d['border_xz']:
            ImageDraw.Draw(shape).polygon([(i+O,j+O) for i,j in poly],fill=255)
        mass=np.array(shape)>0
        for j,a,b in d['support_z_x1_x2']:mass[j+O,a+O:b+O+1]=1
        mass|=flat<=0
        land=mass|(route<=5)|(keep>0)
        g=np.full((N,N),base,'i2')
        # Erode the footprint inward in four directions to taper the floating islands.
        inside=mass.copy()
        depth=np.zeros_like(keep)
        for _ in range(46):
            inside[1:-1,1:-1]=inside[1:-1,1:-1]&inside[2:,1:-1]&inside[:-2,1:-1]&inside[1:-1,:-2]&inside[1:-1,2:]
            depth+=inside
        lo=np.where(mass,base-5-np.clip(depth.astype('i2')+np.rint(noise).astype('i2'),0,46),base-2)
        g[~land]=50
    else:
        spine=field([d['feature_xz']],160)
        shape=Image.new('L',(N,N))
        ImageDraw.Draw(shape).polygon([(i+O,j+O) for i,j in d['border_xz'][0]],fill=255)
        relief=21+np.sin(x/33+z/43)*13+np.cos(z/24-x/74)*10+noise*1.7
        relief+=np.maximum(0,82-spine)*.91
        relief=np.where(np.array(shape)>0,relief,-24)
        g=base+np.rint(np.clip(relief,-24,77)*np.clip(flat/19,0,1)*np.clip((route-8)/20,0,1)).astype('i2')
    g[keep>0]=levels[keep>0]
    v=np.zeros((H,N,N),dtype='u1')
    def put(i,h,j,m):
        assert -O<=i<O and -O<=j<O and Y<=h<Y+H,(i,h,j,m)
        v[h-Y,j+O,i+O]=key(m)
    for h in range(Y,int(g.max())+1):
        layer=v[h-Y]
        if sky:
            if h<=50:layer[:]=wet if h>45 else stone
            layer[(h>=lo)&(h<=g)]=key('calcite' if h%9<3 else 'diorite')
        else:
            layer[h<=g]=key('smooth_basalt' if h%17<6 else 'deepslate' if h%17<11 else 'tuff')
            if h<=62:layer[g<h]=wet
    if sky:
        t=np.where(noise<3,key('grass_block'),key('moss_block')).astype('u1')
        t[~land]=wet
        t[land&~mass]=key('polished_andesite')
        t[land&~mass&(route>4)]=key('gold_block')
    else:
        t=np.where(noise>0,key('smooth_basalt'),key('blackstone')).astype('u1')
        t[cold]=key('packed_ice')
        t[cold&(g>104)]=key('snow_block')
        t[(noise>5.4)&(g>82)&~cold]=key('orange_terracotta')
        t[(noise>6.2)&(g>82)&~cold]=key('shroomlight')
    t[(keep>0)|(route<4)]=key('polished_andesite' if sky else 'deepslate_tiles')
    t[route<3]=key('stone_bricks' if sky else 'polished_deepslate')
    t[(route<.85)&(noise>1.2)]=key('chiseled_stone_bricks')
    for n,a in enumerate(d['zones']):
        r=radius(*a['center'])
        mats=['stone_bricks','grass_block','polished_andesite','chiseled_stone_bricks','stone_bricks','deepslate_tiles'] if sky else ['cracked_deepslate_tiles','coarse_dirt','polished_andesite','chiseled_deepslate','deepslate_bricks','stone_bricks']
        t[(r<53)&(route>=4)]=key(mats[n])
    for a in d['grades']:
        i,j=a['x'],a['z'];p=a['pad'];r=radius(i,j)
        angle=np.arctan2(z-j,x-i)
        t[r<=p+7]=key('stone_bricks' if sky else 'deepslate_tiles')
        t[(r<p+3)&((abs(r-p*.88)<1)|(abs(r-p*(.59+.16*np.cos((12 if sky else 5)*angle)))<.9))]=key('gold_block')
        t[(r<p)&(abs(r-p*.43)<2)&(np.cos(10*angle)>.82)]=key('polished_andesite')
    r=radius(0,0)
    t[r<26]=key('stone_bricks' if sky else 'polished_deepslate')
    t[(r<26)&((abs(r-23)<.8)|(abs(r-14-6*np.cos((8 if sky else 5)*np.arctan2(z,x)))<.9))]=key('gold_block')
    v[g-Y,np.arange(N)[:,None],np.arange(N)]=t
    palace.build(put,protected)
    summit_gate.build(put,sky)
    arenas.build(put,d)
    guardian.build(put)
    for a in d['zones']:
        n=a['zone'];hunts.build(put,n,*sites[n],a['center'])
    if sky:
        # Copper ribs and crystal keels under long suspended spans.
        for j,i in np.argwhere(land&~mass&(route<=5)):
            a,b=int(i)-O,int(j)-O
            u=(a+2*b)%23
            if u<2 or route[j,i]>=4:
                put(a,105,b,'waxed_oxidized_cut_copper')
                if u==0 and route[j,i]<2:put(a,104,b,'sea_lantern')
    import summit_districts,heritage_build
    extras=summit_districts.decorate(d,v,put,key,g,keep,route,sites,mass if sky else None)
    _,quest,delta,conflict,_,_=heritage_build.scheme(num,(v,list(ids)))
    assert not conflict
    for (a,h,c),m in delta.items():put(a,h,c,m)
    for a,h,c,m in quest:assert list(ids)[v[h-Y,c+O,a+O]].split('[')[0]==m
    print('districts',len(extras['lots']),len(extras['pillars']),extras['nature'],[sum(q[2]==n for q in extras['groups']) for n in range(1,7)],flush=True)
    lamps=[]
    for j,i in np.argwhere((route>4.3)&(route<=5)&(keep==0)&(g==base)&(inner>34)&(flat>1)):
        a,b=int(i)-O,int(j)-O
        if v[base-Y+1:,j-1:j+2,i-1:i+2].any():continue
        if any((a-u)**2+(b-w)**2<22**2 for u,w in lamps):continue
        lamps.append((a,b))
        mats=['quartz_block','gold_block','sea_lantern'] if sky else ['polished_blackstone_bricks','polished_basalt','waxed_cut_copper','shroomlight']
        for k,m in enumerate(mats):put(a,k+base+1,b,m)
    for i,j,m in markers:put(i,int(g[j+O,i+O]),j,'gold_block' if m==2 else 'crying_obsidian')
    print('blocks',len(ids),'lamps',len(lamps),g.min(),g.max(),flush=True)
    assert len(ids)<128
    out.mkdir(exist_ok=False)
    if os.name=='nt':subprocess.run(['compact.exe','/C','/Q',str(out.resolve())],check=True)
    (out/'palette.json').write_text(json.dumps(list(ids),indent=2))
    (out/'features.json').write_text(json.dumps(dict(sites=sites,lamps=lamps,quest=quest,**extras),indent=2))
    with (out/'south.bin').open('xb') as f:
        f.write(struct.pack('>6i',-O,Y,-O,N,H,N))
        for plane in v:plane.astype('>u2').tofile(f)
    check(out,num)
if __name__=='__main__':build(Path(sys.argv[1]),int(sys.argv[2]))
