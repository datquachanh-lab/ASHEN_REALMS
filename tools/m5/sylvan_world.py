"""Assemble Sylvaris in a fresh output directory, without touching a server save."""
import sys,struct,json,math,random
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw
import sylvaris as district, sylvan_tree
from clearance import load,check
N=2500
O=1250
Y=42
H=118
def field(points,margin):
    dist=np.full((N,N),margin,np.float32)
    for pts in points:
        for (x,z),(u,v) in zip(pts,pts[1:]):
            if (u,v)==(x,z):continue
            x1,x2=sorted([u,x]);z1,z2=sorted([v,z])
            ys=slice(z1-margin+O,z2+margin+O+1);xs=slice(x1-margin+O,x2+margin+O+1)
            assert min(ys.start,xs.start)>=0 and max(ys.stop,xs.stop)<=N
            b,a=np.ogrid[ys,xs]
            a=a-O-x;b=b-O-z
            t=np.clip((a*(u-x)+b*(v-z))/((u-x)**2+(v-z)**2),0,1)
            dist[ys,xs]=np.minimum(dist[ys,xs],np.hypot(a-t*(u-x),b-t*(v-z)))
    return dist

def build(out):
    import sylvan_arenas,sylvan_warden,sylvan_hunts
    data=district.source()
    out.mkdir(exist_ok=False)
    district.make(data,out/'core')
    (u,y,v),core,palette=load(out/'core')
    ids={m:i for i,m in enumerate(palette)}
    def key(m):return ids.setdefault(m,len(ids))
    blocks=np.zeros((H,N,N),dtype=np.uint8)
    def put(x,h,z,mat):
        assert -O<=x<O and -O<=z<O and Y<=h<Y+H,(x,h,z,mat)
        blocks[h-Y,z+O,x+O]=key(mat)
    road=field(data['roads_xz']+[p['via'] for p in data['npc']],40)
    river=field([data['feature_xz']],49)
    z,x=np.ogrid[-O:O,-O:O]
    x=x.astype('f');z=z.astype('f')
    def r(a,b):return np.hypot(x-a,z-b)
    protected=np.zeros((N,N),np.uint8)
    markers=[]
    for j,a,b,h,n,m in data['cross_sections']:
        protected[j+O,a+O:b+O+1]=h-1
        if m:markers.extend((i,h-1,j,m) for i in range(a,b+1))
    # Paths to the five outlying monuments end at the forecourt, away from spawn centres.
    sites={2:(286,-96),3:(413,206),4:(-355,308),5:(-205,-688),6:(638,-401)}
    spurs=field([[a['center'],list(sites[a['zone']])] for a in data['zones'][1:]],40)
    # Split the path around solid roots, giving the player two routes back.
    for n,(a,b) in sites.items():
        if n==5:continue
        cx,cz=data['zones'][n-1]['center']
        dist=math.hypot(cx-a,cz-b)
        dx=(cx-a)/dist;dz=(cz-b)/dist
        loop=[(round(a+16*math.cos(t)),round(b+16*math.sin(t))) for t in np.linspace(0,math.tau,41)]
        forks=[[(round(a+32*dx),round(b+32*dz)),(round(a+18*dx-s*14*dz),round(b+18*dz+s*14*dx)),(round(a+9*dx-s*13*dz),round(b+9*dz+s*13*dx))] for s in (-1,1)]
        spurs[r(a,b)<31]=12
        spurs=np.minimum(spurs,field([loop]+forks,12))
    road=np.minimum(road,np.where(spurs<12,spurs,40))
    flat=np.minimum(road-6,r(0,0)-53)
    for a in data['zones']:flat=np.minimum(flat,r(*a['center'])-53)
    for a,b in sites.values():flat=np.minimum(flat,r(a,b)-22)
    for a in data['grades']:flat=np.minimum(flat,r(a['x'],a['z'])-(96 if a['key']!='G' else 66))
    flat=np.minimum(flat,np.maximum(abs(x)-54,abs(z-925)-26))
    flat[protected>0]=0
    # Scalloped cliff rim following the approved border, with a lake beyond.
    outline=Image.new('L',(N,N))
    ImageDraw.Draw(outline).polygon([(a+O,b+O) for a,b in data['border_xz'][0]],fill=255)
    edge=field([data['border_xz'][0]+data['border_xz'][0][:1]],110)
    edge[np.array(outline)==0]*=-1
    ridges=9+7*np.cos(x/50+z/43)+6*np.sin(z/29)+3*np.sin(x/18-z/13)+1.4*np.cos(z/6+x/7)
    ridges+=np.clip(1-abs(edge-14)/80,0,1)*(27+11*np.cos(x/37)+8*np.cos(z/22))
    ridges=np.where(edge<0,np.maximum(-17,ridges+edge*.96),ridges)
    ridges=np.minimum(ridges,river*1.1-10+1.4*np.sin(x/7))
    ridges=np.minimum(ridges,(r(350,178)-62)*.64-5+3*np.sin(z/9))
    g=69+np.rint(ridges*np.clip(flat/18,0,1)).astype('i2')
    g[(abs(x)<=54)&(abs(z-925)<=24)]=71
    g[protected>0]=protected[protected>0]
    # Blend the first district into the larger forest under its perimeter.
    h,d,w=core.shape
    surface=np.zeros((d,w),np.int16)
    good=np.array([s in ('grass_block','stone','rooted_dirt','coarse_dirt','moss_block','packed_mud','water','mossy_stone_bricks','oak_planks','dark_oak_planks','chiseled_stone_bricks') for s in palette])
    for k,plane in enumerate(core):surface[good[plane]]=k+Y
    i=np.clip(x.astype(int)-u,0,w-1);j=np.clip(z.astype(int)-v,0,d-1)
    gap=np.maximum(np.maximum(u-x,x-(u+w-1)),np.maximum(v-z,z-(v+d-1)))
    blend=np.clip(1-gap/21,0,1)*np.clip(flat/5,0,1)
    g=np.rint(g+(surface[j,i].clip(66,102)-g)*blend).astype('i2')
    # Match exposed district faces before blending into outside slopes. Keep V4 pads intact.
    shoulder=(gap>0)&(gap<14)&(protected==0)
    target=surface[j,i].clip(65,102)
    diff=np.maximum(0,gap-1)*.75
    g[shoulder]=np.clip(g,target-diff,target+diff).round()[shoulder].astype('i2')
    wet=shoulder&(target==65)&(gap<6+2*np.sin((x+z)*.45))
    g[wet]=63
    assert g.min()>=Y and g.max()<Y+H
    print('terrain',g.min(),g.max(),flush=True)
    stone=key('stone')
    for k in range(Y,int(g.max())+1):
        layer=blocks[k-Y]
        layer[g>k]=stone
        layer[(g>k)&(g<k+4)]=key('rooted_dirt')
        layer[g==k]=key('grass_block')
        if k<=64:layer[g<k]=key('water')
    top=np.full_like(g,key('grass_block'))
    top[g<65]=key('gravel')
    top[(g>=65)&(np.cos(x/4+z/5)+np.sin(x/11-z/8)>1.12)]=key('moss_block')
    top[(g>=99)&(np.cos(z/7)+np.sin(x/8)>-.65)]=key('andesite')
    top[road<3.4]=key('mossy_stone_bricks')
    top[road<2.5]=key('packed_mud')
    top[(road<2.3)&(np.sin(x*4+z*7)>.25)]=key('rooted_dirt')
    top[(road<3)&(river<18)]=key('dark_oak_planks')
    top[(road<1.7)&(river<18)]=key('oak_planks')
    for a in data['grades']:
        dx=x-a['x'];dz=z-a['z'];radius=np.hypot(dx,dz);theta=np.arctan2(dx,dz)
        pad=a['pad'];window=radius<=pad
        top[window]=key('stone_bricks')
        top[window&(np.sin(dx*19+dz*13)>.6)]=key('mossy_stone_bricks')
        top[window&((radius>pad-2)|(abs(radius-pad*.57)<.7)|(radius<5))]=key('deepslate_tiles')
        petals={'B1':6,'B2':5,'B3':3,'B4':4,'G':8}[a['key']]
        top[window&(abs(radius-pad*(.46+.33*np.cos(theta*petals)))<.86)]=key('quartz_block')
        top[window&(np.cos(theta*petals)>.992)&(abs(radius-pad*.84)<2)]=key('gold_block')
    blocks[g-Y,np.arange(N)[:,None],np.arange(N)]=top
    blocks[65-Y,wet]=key("water")
    blocks[:h,O+v:O+v+d,O+u:O+u+w]=core
    for a,k,b,m in markers:put(a,k,b,'gold_block' if m==2 else 'crying_obsidian')
    def backdrop(i,h,j,m):
        q=min(data['minis'],key=lambda a:math.hypot(a['boss'][0]-i,a['boss'][2]-j))
        bx,_,bz=q['boss']
        sx,_,sz=q['stand']
        scale=30/math.hypot(bx-sx,bz-sz)
        put(i+round((bx-sx)*scale),h,j+round((bz-sz)*scale),m)
    sylvan_arenas.build(backdrop,data)
    sylvan_warden.build(lambda a,k,b,m:put(a,k,b+7,m))
    for n,(a,b) in sites.items():sylvan_hunts.build(put,n,a,b)
    # Low clusters signal each district without compromising the fight envelope.
    for n,(a,b) in sites.items():
        cx,cz=data['zones'][n-1]['center']
        angle=math.atan2(b-cz,a-cx)
        for side in (-1,1):
            for t in range(5):
                phi=angle+side*(.48+.31*t)
                i=round(cx+52*math.cos(phi));j=round(cz+52*math.sin(phi))
                if protected[j+O-4:j+O+5,i+O-4:i+O+5].any() or road[j+O,i+O]<6 or math.hypot(i-a,j-b)<21:continue
                for da in range(-2,3):
                    for db in range(-2,3):
                        if da**2+db**2>5:continue
                        k=int(g[j+db+O,i+da+O])
                        if n==3:
                            for y1 in range(k+1,74+t%2):put(i,y1,j,'birch_planks')
                            put(i+da,74+t%2,j+db,'verdant_froglight' if abs(da)+abs(db)==1 else 'warped_wart_block')
                        elif n==2:
                            put(i+da,k+1,j+db,'cherry_leaves[persistent=true]' if abs(da+db)<2 else 'azalea_leaves[persistent=true]')
                        elif n==4:
                            for y1 in range(k+1,71+(da+2)//2):put(i+da,y1,j+db,'dark_oak_wood')
                        else:
                            for y1 in range(k+1,71+(da*db)%3):put(i+da,y1,j+db,'mossy_stone_bricks' if (da+db)%2 else 'stone_bricks')
                put(i,71,j,'ochre_froglight')
        for t in (0.65,0.95,1.35,1.85,2.35):
            for s in (-1,1):
                i=round(a+20*math.cos(angle+s*t));j=round(b+20*math.sin(angle+s*t))
                if protected[j+O,i+O] or road[j+O,i+O]<3.5:continue
                for k,m in enumerate(['mossy_stone_bricks','dark_oak_log','ochre_froglight','dark_prismarine']):put(i,70+k,j,m)
    # South gate: paired, tapering pillars flank the true 3x3 return zone.
    for s in (-1,1):
        for k in range(-6,24):
            for a in range(-1,2):
                for b in range(-1,2):
                    i=s*(14-max(0,k-10))+a
                    mat='gold_block' if k in (2,10,16) else 'dark_prismarine' if b!= -1 else 'quartz_block'
                    if a==0 and b==-1 and 3<=k<=9:mat='sea_lantern'
                    assert k>=3 or not protected[O+84+b,O+i]
                    put(i,70+k,84+b,mat)
    for a in (-8,0,8):
        for k in range(79,94-abs(a)):put(a,k,84,'chain')
        for da in range(-2,3):
            for dh in range(-3,4):
                q=abs(da)+abs(dh)*.66
                if q<=2:put(a+da,78+dh,84,'gold_block' if q>1.2 else 'sea_lantern')
    print('monuments',len(ids),flush=True)
    rng=random.Random(2048)
    lamp=[]
    for pts in data['roads_xz']:
        for (a,b),(c,f) in zip(pts,pts[1:]):
            length=math.hypot(c-a,f-b)
            for s in range(19,int(length),37):
                side=1 if s%2 else -1
                for shift in [8,10,12]:
                    i=round(a+((c-a)*s-side*(f-b)*shift)/length)
                    j=round(b+((f-b)*s+side*(c-a)*shift)/length)
                    if protected[j+O,i+O] or flat[j+O,i+O]<0 or gap[j+O,i+O]<1:continue
                    t=int(g[j+O,i+O])
                    if t<65 or t>73 or any(math.hypot(i-p,j-q)<20 for p,q in lamp):continue
                    for k,m in enumerate(['stone_bricks','dark_oak_log','dark_oak_log','gold_block','sea_lantern','dark_prismarine']):put(i,t+1+k,j,m)
                    lamp.append((i,j));break
    rng=random.Random(2377)
    @lru_cache(None)
    def prefab(seed):
        buf=[]
        scale=(.48,.58,.68,.76,.93,1.04)[seed%6]
        sylvan_tree.tree(lambda a,k,b,m:buf.append((a,k,b,key(m))),0,0,0,seed+127,scale)
        return np.array(buf,dtype='i4').T
    woods=0
    for j in range(-1120,1120,23):
        for i in range(-1120,1120,23):
            a=i+rng.randrange(14);b=j+rng.randrange(14)
            ix=a+O;iz=b+O
            if gap[iz,ix]<19 or flat[iz,ix]<11 or edge[iz,ix]<-14 or g[iz,ix]<66 or protected[iz-14:iz+15,ix-14:ix+15].any():continue
            if rng.random()>.77+.18*math.cos(a/64-b/55):continue
            t=int(g[iz,ix]);seed=rng.randrange(60)
            if t>107:seed=seed//6*6
            da,k,db,block=prefab(seed)
            if b<0 and a>140 and b>-250 and rng.random()<.7:
                block=np.where((block==ids['oak_leaves[persistent=true]'])|(block==ids['flowering_azalea_leaves[persistent=true]']),key('cherry_leaves[persistent=true]'),block)
            blocks[t+1+k-Y,db+iz,da+ix]=block
            woods+=1
    print('trees',woods,'lamps',len(lamp),'palette',len(ids),flush=True)
    assert len(ids)<255
    (out/'features.json').write_text(json.dumps(dict(trees=woods,guide_lights=lamp,sites=sites),indent=2))
    (out/'palette.json').write_text(json.dumps(list(ids),indent=2))
    with (out/'south.bin').open('xb') as f:
        f.write(struct.pack('>6i',-O,Y,-O,N,H,N))
        for plane in blocks:plane.astype('>u2').tofile(f)
    check(out,2)
if __name__=='__main__':build(Path(sys.argv[1]))
