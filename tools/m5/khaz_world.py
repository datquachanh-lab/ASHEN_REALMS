"""M5 Ironhearth Hold, three cuttings through a stepped mineral basin."""
import json,math,random,struct,sys,os,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from sylvan_world import field,N,O,Y,H
from sylvaris import source
from clearance import check
import khaz_gate,khaz_hunts,khaz_arenas,iron_colossus,dain,borin
SITES={1:(279,-55),2:(-314,28),3:(-431,-273),4:(424,286),5:(-743,-173),6:(178,-740)}
TRACKS=[[(-130,-120),(-130,204)],[(-312,94),(-130,94)]]

def build(out):
    import khaz_rail,iron_palace,miner_homes,iron_rims,khaz_industry,khaz_depths
    d=source(3)
    assert not out.exists()
    ids={'air':0}
    def key(m):return ids.setdefault(m,len(ids))
    z,x=np.ogrid[-O:O,-O:O]
    x=x.astype('f');z=z.astype('f')
    def radius(a,b):return np.hypot(x-a,z-b)
    keep=np.zeros((N,N),'u1')
    markers=[]
    for j,a,b,h,n,m in d['cross_sections']:
        assert h==62
        keep[O+j,O+a:O+b+1]=n
        if m:markers.extend((i,j,m) for i in range(a,b+1))
    def protected(i,j):return bool(keep[O+j,O+i])
    road=field(d['roads_xz']+[p['via'] for p in d['npc']]+[[[i,-18],[i,-40]] for i in (-32,32)],75)
    rails=field(TRACKS,50)
    quarry=field([d['feature_xz'],[[-36,-142],[83,-385],[151,-589],[178,-672]]],120)
    # Keep rock shelves outside the full combat pad. Cut a walkable loop around each landmark.
    flat=np.minimum(road-8,rails-8)
    flat=np.minimum(flat,np.maximum(abs(x)-102,abs(z+5)-62))
    flat=np.minimum(flat,np.maximum(abs(x)-54,abs(z+95)-30))
    flat=np.minimum(flat,np.maximum(abs(x-5)-16,abs(z+125)-17))
    flat=np.minimum(flat,radius(0,0)-83)
    flat=np.minimum(flat,np.maximum(abs(x)-24,abs(z-85)-10))
    paths=[]
    for a in d['zones']:
        i,j=a['center'];u,v=SITES[a['zone']]
        flat=np.minimum(flat,radius(i,j)-55)
        flat=np.minimum(flat,radius(u,v)-25)
        paths.append([(round(u+21*math.cos(t)),round(v+21*math.sin(t))) for t in np.linspace(0,math.tau,53)])
        dist=math.hypot(i-u,j-v)
        paths.append([(i,j),(round(u+(i-u)*21/dist),round(v+(j-v)*21/dist))])
    spur=field(paths,12)
    for a in d['grades']:
        flat=np.minimum(flat,radius(a['x'],a['z'])-(108 if a['key']!='G' else 72))
    flat=np.minimum(flat,np.maximum(abs(x)-60,abs(z-942)-23))
    flat[keep>0]=0
    edge=field([d['border_xz'][0]+d['border_xz'][0][:1]],110)
    contour=Image.new('L',(N,N))
    ImageDraw.Draw(contour).polygon([(a+O,b+O) for a,b in d['border_xz'][0]],fill=255)
    edge[np.asarray(contour)==0]*=-1
    ripple=2.8*np.cos(x/12+z/19)+4.6*np.sin(z/17-x/14)+1.2*np.cos(x/4-z/7)
    mountain=21+18*np.cos(x/96+z/50)+16*np.sin(z/76-x/45)+6*np.cos(x/31)+ripple
    mountain+=np.clip(1-abs(edge-12)/100,0,1)*(39+12*np.sin(x/65+z/37))
    mountain=np.minimum(mountain,quarry*.82-13+ripple)
    mountain=np.minimum(mountain,road*.94+10+ripple)
    mountain=np.where(edge<0,np.maximum(-14,mountain+edge*.83),mountain)
    strength=np.clip(flat/26,0,1)
    g=61+np.rint(strength*np.clip(np.floor(mountain/4)*4+np.sin(x/10+z/12),-14,86)).astype('i2')
    g[(keep>0)|(spur<4)]=61
    v=np.zeros((H,N,N),dtype='u1')
    def put(i,h,j,m):
        assert -O<=i<O and -O<=j<O and Y<=h<Y+H,(i,h,j,m)
        v[h-Y,j+O,i+O]=key(m)
    rock=key('stone');water=key('water')
    for k in range(Y,int(g.max())+1):
        layer=v[k-Y]
        layer[g>=k]=rock
        if k<61 or k%11<4:layer[g>=k]=key('deepslate')
        if k in (59,68,87,105,106,129):layer[g>=k]=key('tuff')
        if k in (69,88,107):layer[g>=k]=key('granite')
        if k<=52:layer[g<k]=water
    t=np.where(ripple<-2,key('tuff'),key('andesite')).astype('u1')
    t[(g>95)&(ripple>2.9)]=key('calcite')
    t[(g<57)&(ripple>2.5)]=key('smooth_basalt')
    # Distinct floor mosaics are all full, non-harmful blocks.
    for a,base,band in zip(d['zones'],['granite','calcite','polished_andesite','blackstone','deepslate_bricks','andesite'],['bricks','quartz_block','stone_bricks','polished_deepslate','chiseled_deepslate','deepslate_tiles']):
        i,j=a['center'];r=radius(i,j)
        t[r<54]=key(base)
        t[(r<54)&(np.sin(x/5+z/7)+np.cos(z/4-x/9)>1.24)]=key(band)
        t[(r>45)&(r<47)]=key('polished_blackstone_bricks')
    t[(keep>0)&(g==61)&(t==ids['tuff'])]=rock
    route=np.minimum(road,spur)
    t[route<4.6]=key('deepslate_tiles')
    t[route<3.4]=key('stone_bricks')
    t[route<2.2]=key('polished_andesite')
    t[(route<3.3)&((x.astype(int)+z.astype(int))%17==0)]=key('chiseled_stone_bricks')
    city=radius(0,0)
    t[city<24]=key('polished_deepslate')
    t[(city<24)&(np.maximum(abs(x),abs(z))%7<1)]=key('polished_andesite')
    t[(city<23)&(abs(abs(x)-abs(z))<1)]=key('gold_block')
    t[city<5]=key('stone_bricks')
    for a in d['grades']:
        i,j=a['x'],a['z'];p=a['pad'];r=radius(i,j)
        phase=np.arctan2(z-j,x-i)
        main=r<p+3
        t[main]=key('polished_andesite')
        t[main&((r%13<1)|(r>p))]=key('deepslate_tiles')
        teeth={'B1':12,'B2':6,'B3':8,'B4':4,'G':16}[a['key']]
        gear=p*(.64+.1*(np.cos(phase*teeth)>0))
        t[main&(abs(r-gear)<1.1)]=key('polished_blackstone_bricks')
        t[main&(abs(r-gear+3)<.75)]=key('quartz_block')
        t[main&(np.cos(phase*teeth)>.93)&(abs(r-p*.83)<2)]=key('gold_block')
    v[g-Y,np.arange(N)[:,None],np.arange(N)]=t
    print('height',g.min(),g.max(),flush=True)
    dain.build(put);borin.build(put);khaz_gate.build(put)
    iron_colossus.build(put)
    khaz_arenas.build(put,d)
    for n,(i,j) in SITES.items():khaz_hunts.build(put,n,i,j)
    khaz_rail.build(put,protected)
    def guarded(i,h,j,m):
        if h<73 and h>=62 and protected(i,j):return
        put(i,h,j,m)
    iron_palace.build(guarded)
    miner_homes.build(put,protected)
    iron_rims.build(guarded,d)
    khaz_industry.build(put,d,SITES,lambda i,j:protected(i,j) or route[O+j,O+i]<4.8,g,O)
    khaz_depths.sink(put,protected)
    # Mine galleries use a lintel at least 13 blocks over foot level, with a skylight every third bay.
    galleries=[]
    for p,q in [((-36,-142),(83,-385)),((134,286),(134,444)),((-216,-139),(-390,-120))]:
        dx=q[0]-p[0];dz=q[1]-p[1];length=math.hypot(dx,dz)
        dx,dz=dx/length,dz/length
        for step in range(45,round(length)-35,15):
            i,j=round(p[0]+dx*step),round(p[1]+dz*step)
            if rails[j+O,i+O]<16 or min(radius0(i,j,*a['center']) for a in d['zones'])<72:continue
            for s in (-1,1):
                for h in range(62,78):
                    w=11-max(0,h-71)
                    a,b=round(i-dz*s*w),round(j+dx*s*w)
                    for aa in range(a-1,a+2):
                        for bb in range(b-1,b+2):
                            if h<70 and protected(aa,bb):continue
                            put(aa,h,bb,'waxed_cut_copper' if h in (64,70,74) else 'dark_oak_log')
                for ra in range(-12,13):
                    for off in range(-1,2):
                        a,b=round(i-dz*ra)+off,round(j+dx*ra)
                        put(a,78,b,'polished_blackstone_bricks')
            for h in (77,76,75):put(i,h,j,'chain')
            put(i,74,j,'ochre_froglight')
            galleries.append([i,j])
    # Clustered quartz and sulphur veins around the mine mouths.
    rng=random.Random(318)
    for n,zone in enumerate(d['zones'],1):
        cx,cz=zone['center']
        for _ in range(48):
            phi=rng.uniform(0,math.tau);dist=rng.randint(51,64)
            a,b=round(cx+dist*math.sin(phi)),round(cz+dist*math.cos(phi))
            if route[b+O,a+O]<8 or rails[b+O,a+O]<12 or radius0(a,b,*SITES[n])<26 or keep[O+b-3:O+b+4,O+a-3:O+a+4].any():continue
            material=['granite','amethyst_block','waxed_exposed_cut_copper','smooth_basalt','polished_blackstone_bricks','tuff_bricks'][n-1]
            height=rng.randint(3,12)
            for i in range(a-2,a+3):
                for j in range(b-2,b+3):
                    h=int(g[O+j,O+i])
                    size=height-(abs(i-a)+abs(j-b))*3
                    for y in range(h+1,h+1+size):
                        put(i,y,j,'sea_lantern' if n==2 and y==h+size else 'shroomlight' if n in (1,4) and y==h+size else material)
    lamps=[]
    for pts in d['roads_xz']:
        for (a,b),(i,j) in zip(pts,pts[1:]):
            l=radius0(a,b,i,j)
            for k in range(17,int(l),31):
                for s in (-1,1):
                    x1=round(a+((i-a)*k-s*(j-b)*9)/l);z1=round(b+((j-b)*k+s*(i-a)*9)/l)
                    ix,iz=x1+O,z1+O
                    if protected(x1,z1) or rails[iz,ix]<8 or flat[iz,ix]<0 or not 58<=g[iz,ix]<=65:continue
                    if any(radius0(x1,z1,u,w)<18 for u,w in lamps):continue
                    if v[62-Y:,iz,ix].any():continue
                    for k1,m in enumerate(['deepslate_bricks','polished_basalt','waxed_cut_copper','shroomlight','polished_blackstone_bricks']):
                        put(x1,int(g[iz,ix])+1+k1,z1,m)
                    lamps.append((x1,z1));break
    for i,j,m in markers:put(i,61,j,'gold_block' if m==2 else 'crying_obsidian')
    # Recessed verge markers avoid the flat spawn pads and the centre of every walkway.
    margin=(route>=3.5)&(route<5.5)&(g==61)&(keep==0)&(v[62-Y]==0)
    lightmask=margin&(((2*x+z)%13==0)|((2*z-x)%19==0))
    v[61-Y][lightmask]=key('ochre_froglight')
    top=np.zeros((N,N),np.uint8)
    for i,layer in enumerate(v):top[layer!=0]=i
    cut=v[top,np.arange(N)[:,None],np.arange(N)]
    import khaz_stoping
    khaz_stoping.carve(v,put,protected,key)
    ceiling,roof=khaz_depths.shell(v,key,g,d,road,rails,spur,x,z,edge,keep,put)
    print('palette',len(ids),'lights',len(lamps),'trusses',len(galleries),flush=True)
    assert len(ids)<255
    out.mkdir(exist_ok=False)
    if os.name=='nt':subprocess.run(['compact.exe','/C','/Q',str(out.resolve())],check=True)
    np.savez_compressed(out/'cutaway.npz',top=top,block=cut,ceiling=ceiling,roof=roof)
    (out/'palette.json').write_text(json.dumps(list(ids),indent=2))
    (out/'features.json').write_text(json.dumps(dict(sites=SITES,rails=TRACKS,lamps=lamps,arches=galleries),indent=2))
    with (out/'south.bin').open('xb') as f:
        f.write(struct.pack('>6i',-O,Y,-O,N,H,N))
        for plane in v:plane.astype('>u2').tofile(f)
    check(out,3)

def radius0(i,j,a,b):return math.hypot(i-a,j-b)
if __name__=='__main__':build(Path(sys.argv[1]))
