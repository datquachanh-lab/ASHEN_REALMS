"""Drak'Gor. Two banks, a tribal camp on rock spurs and a high spine of wooden bridges."""
from pathlib import Path
import json,math,os,random,struct,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw
from sylvan_world import field,N,O,Y,H
from sylvaris import source
from clearance import check
import drak_hunts,bloodhorn,behemoth,drak_arenas,blood_gate

SITES={1:(-283,47),2:(224,-263),3:(-460,283),4:(440,-327),5:(-620,551),6:(587,-494)}

def build(out):
    d=source(4)
    assert not out.exists()
    ids={'air':0}
    def key(m):return ids.setdefault(m,len(ids))
    z,x=np.ogrid[-O:O,-O:O]
    x=x.astype('f');z=z.astype('f')
    def radius(a,b):return np.hypot(x-a,z-b)
    keep=np.zeros((N,N),'u1')
    markers=[]
    for j,a,b,h,n,m in d['cross_sections']:
        assert h==66
        keep[O+j,O+a:O+b+1]=n
        if m in (3,4):markers.extend((i,j,m) for i in range(a,b+1))
    def protected(i,j):return bool(keep[O+j,O+i])
    road=field(d['roads_xz']+[p['via'] for p in d['npc']],52)
    water=field([d['feature_xz']],107)
    rim=field([d['border_xz'][0]+d['border_xz'][0][:1]],126)
    outline=Image.new('L',(N,N))
    ImageDraw.Draw(outline).polygon([(a+O,b+O) for a,b in d['border_xz'][0]],fill=255)
    rim[np.array(outline)==0]*=-1
    flat=np.maximum(abs(x)-62,abs(z+9)-55)
    flat=np.minimum(flat,np.maximum(abs(x)-24,abs(z-87)-12))
    spur=[]
    for area in d['zones']:
        a,b=area['center'];i,j=SITES[area['zone']]
        flat=np.minimum(flat,radius(a,b)-55)
        flat=np.minimum(flat,radius(i,j)-31)
        if area['zone']==2:spur.append([(i,j+28),(i,j+17)])
        length=math.hypot(a-i,b-j)
        spur.append([(a,b),(round(i+(a-i)*28/length),round(j+(b-j)*28/length))])
        spur.append([(round(i+28*math.cos(t)),round(j+28*math.sin(t))) for t in np.linspace(0,math.tau,55)])
    for a in d['grades']:
        flat=np.minimum(flat,radius(a['x'],a['z'])-(107 if a['key']!='G' else 72))
    flat=np.minimum(flat,np.maximum(abs(x)-57,abs(z-944)-22))
    route=np.minimum(road,field(spur,32))
    stone=key('stone')
    wet=key('water')
    ripple=np.sin(x/21-z/13)*4+np.cos(x/8+z/15)*2+np.sin(z/4+x/6)
    vein=water-d['ravine_width']*.5+ripple
    cliff=np.floor((21+16*np.sin(x/57+z/133)+17*np.cos(x/96-z/44)+ripple+np.maximum(0,80-rim)*.47)/6)*6
    ridge=np.clip((1-np.minimum(abs(vein-27)/24,1))*(17+13*np.sin(z/19)),0,33)
    cap=np.minimum(np.clip(cliff+ridge,-4,82),np.maximum(0,route-8)*1.68)
    land=65+np.minimum(cap,np.clip(vein*2,-21,84))
    land=np.where(rim<-1,65+np.maximum(-20,(land-65)+rim*2),land)
    land=65+np.rint((land-65)*np.clip(flat/10,0,1))
    deck=((route<6.5)|(keep>0))&(land<62)
    g=np.where(((route<6.5)|(keep>0))&~deck,65,land).astype('i2')
    v=np.zeros((H,N,N),dtype='u1')
    def put(i,h,j,m):
        assert -O<=i<O and -O<=j<O and Y<=h<Y+H
        v[h-Y,j+O,i+O]=key(m)
    bands=['red_terracotta']*5+['orange_terracotta']*4+['terracotta']*5+['yellow_terracotta','smooth_sandstone','terracotta','brown_terracotta']
    for h in range(Y,int(g.max())+1):
        layer=v[h-Y]
        layer[g>=h]=stone if h<46 else key(bands[h%len(bands)])
        if h<=48:layer[g<h]=wet
    t=np.where(ripple>1.4,key('red_sandstone'),key('terracotta')).astype('u1')
    t[(g>85)&(ripple>1)]=key('smooth_sandstone')
    t[g<49]=key('stone')
    t[(keep>0)|(route<7)]=key('sandstone')
    t[(route<4.3)]=key('dark_oak_planks')
    t[(route<3.3)]=key('packed_mud')
    t[(route<2.7)&(ripple>1.4)]=key('coarse_dirt')
    for area,base,alt in zip(d['zones'],('sandstone','smooth_sandstone','packed_mud','coarse_dirt','stone_bricks','bricks'),('smooth_sandstone','calcite','coarse_dirt','packed_mud','polished_blackstone_bricks','granite')):
        a,b=area['center'];r=radius(a,b)
        edge=(r<52)&(route>4.5)
        t[edge]=key(base)
        t[edge&(np.sin(x*.34+z*.1)+np.cos(z*.2+ripple)>1.12)]=key(alt)
    for a in d['grades']:
        i,j=a['x'],a['z'];p=a['pad'];r=radius(i,j)
        theta=np.arctan2(z-j,x-i)
        inside=r<p+2
        t[inside]=key('coarse_dirt')
        teeth={'G':12,'B1':6,'B2':7,'B3':4,'B4':8}[a['key']]
        spikes=r/p+.12*np.cos(teeth*theta)
        t[inside&((r>p-1)|(abs(spikes-.78)<.042))]=key('polished_blackstone_bricks')
        t[inside&(abs(spikes-.71)<.023)]=key('quartz_block')
        t[inside&(np.cos(teeth*theta)>.91)&(abs(r-p*.48)<3)]=key('gold_block')
    r=radius(0,0)
    t[r<22]=key('dark_oak_planks')
    teeth=r-3*np.cos(10*np.arctan2(z,x))
    t[(r<22)&(teeth<16)]=key('bricks')
    t[(abs(teeth-16)<.65)|(abs(r-20)<.65)]=key('calcite')
    t[r<8]=key('polished_blackstone_bricks')
    t[abs(x)+abs(z)<6]=key('smooth_sandstone')
    v[g-Y,np.arange(N)[:,None],np.arange(N)]=t
    # Stone footings pierce the water. Open spaces between piers show the river below.
    deck[(z>=46)&(z<=75)&(x>=-10)&(x<=14)]=True
    for j,i in np.argwhere(deck):
        a,b=int(i)-O,int(j)-O
        cross=(a%16 in (0,1) or b%16 in (0,1))
        put(a,65,b,'dark_oak_planks' if cross or route[j,i]>5 else 'spruce_planks')
        put(a,64,b,'dark_oak_wood' if cross else 'oak_planks')
        if cross:put(a,63,b,'dark_oak_wood')
        if a%8 in (0,1) and b%8 in (0,1):
            for h in range(int(g[j,i])+1,64):put(a,h,b,'stone_bricks' if h<51 else 'dark_oak_wood')
    def guarded(i,h,j,m):
        if 66<=h<=76 and protected(i,j):return
        put(i,h,j,m)
    import drak_safety
    bloodhorn.build(put,protected)
    drak_safety.shrine(guarded)
    blood_gate.build(put,protected)
    behemoth.build(put)
    drak_arenas.build(guarded,d)
    for n,(i,j) in SITES.items():drak_hunts.build(put,n,i,j,d['zones'][n-1]['center'])
    rng=random.Random(451)
    # Eroded spires alternate with stepped mesas and dry brush.
    for _ in range(4200):
        a,b=rng.randint(-1020,1020),rng.randint(-950,980)
        i,j=a+O,b+O
        if min(flat[j,i],route[j,i],rim[j,i])<14 or g[j,i]<60 or keep[j-8:j+9,i-8:i+9].any():continue
        tall=rng.random()<.16
        w=rng.randint(3,8) if tall else rng.randint(1,3)
        height=min(156,int(g[j,i])+rng.randint(12,38) if tall else int(g[j,i])+rng.randint(2,6))
        for u in range(-w,w+1):
            for q in range(-w,w+1):
                r=math.hypot(u,q)/w
                if r>1:continue
                y1=height-round(w*r)-int(r>.66)*((height-int(g[j,i]))//2)
                for h in range(int(g[j+q,i+u])+1,y1+1):
                    put(a+u,h,b+q,bands[h%len(bands)] if tall else 'red_sandstone')
    lamps=[]
    for j,i in np.argwhere((route>5.7)&(route<=6.5)&(flat>3)&(keep==0)&(g==65)):
        a,b=int(i)-O,int(j)-O
        if any((a-u)**2+(b-w)**2<18**2 for u,w in lamps):continue
        if v[66-Y:,j,i].any():continue
        lamps.append((a,b))
        for k,m in enumerate(('dark_oak_wood','dark_oak_wood','red_wool','shroomlight','bone_block')):put(a,k+66,b,m)
    for i,j,m in markers:put(i,65,j,'gold_block' if m==3 else 'crying_obsidian')
    # The eastern rail alone separates the pool from the town deck.
    for b in (58,59,60):
        assert not protected(14,b)
        for h in range(66,72):put(14,h,b,'air')
    exits=drak_safety.crossing(v,ids,deck,keep,put,O)
    assert (14,59,1,0) in exits
    print('blocks',len(ids),'lights',len(lamps),'bridge',int(deck.sum()),'height',g.min(),g.max(),flush=True)
    assert len(ids)<128
    out.mkdir(exist_ok=False)
    if os.name=='nt':subprocess.run(['compact.exe','/C','/Q',str(out.resolve())],check=True)
    (out/'palette.json').write_text(json.dumps(list(ids),indent=2))
    (out/'features.json').write_text(json.dumps(dict(sites=SITES,lamps=lamps,exits=exits,bridge=int(deck.sum())),indent=2))
    with (out/'south.bin').open('xb') as f:
        f.write(struct.pack('>6i',-O,Y,-O,N,H,N))
        for plane in v:plane.astype('>u2').tofile(f)
    check(out,4)
if __name__=='__main__':build(Path(sys.argv[1]))
