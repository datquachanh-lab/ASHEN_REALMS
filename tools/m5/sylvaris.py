"""Aethelgard to Firefly Glade, isolated M5 slice at V4 coordinates."""
from pathlib import Path
import sys,struct,json,random,math,zipfile,hashlib
import numpy as np
import lyra,sylvan_tree,sylvan_forge,schematic
from walk_roads import walk,BASE
from PIL import Image,ImageDraw
X,Y,Z=-96,42,-320
W,H,D=272,108,368

def source(number=2):
    d=json.loads(Path('review/m4/grade-book.json').read_bytes())['floors'][number-1]
    cfg=Path('src/main/resources/config')
    data=[q for q in json.loads((cfg/'terrain_v4.json').read_bytes()) if q['floor']==number]
    assert len(data)==len(d['zones'])==6
    models={m:int(f) for f,m,_ in (s.split() for s in (cfg/'mob_models.sha256').read_text().splitlines() if s and not s.startswith('#'))}
    for r,a in zip(data,d['zones']):
        assert all(a[k]==v for k,v in r.items()) and all(models[m]==number for m in a['normal']+[a['elite']])
    return d

def make(d,out):
    rng=random.Random(42102)
    ids={'air':0}
    def key(m):return ids.setdefault(m,len(ids))
    vox=np.zeros((H,D,W),dtype=np.uint16)
    x,z=np.meshgrid(np.arange(X,X+W),np.arange(Z,Z+D))
    mask=np.zeros((D,W),bool)
    for j,a,b,h,n,mode in d['cross_sections']:
        if Z<=j<Z+D and b>=X and a<X+W:
            assert h==70
            mask[j-Z,max(a-X,0):min(b-X+1,W)]=True
    road=np.full((D,W),1000.)
    for pts in d['roads_xz']+[a['via'] for a in d['npc']]+[[[i,-18],[i,-36]] for i in (-32,32)]:
        for (a,b),(u,v) in zip(pts,pts[1:]):
            dx,dz=u-a,v-b
            t=np.clip(((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz),0,1)
            road=np.minimum(road,np.hypot(x-a-t*dx,z-b-t*dz))
    radius=np.hypot(x,z)
    glade=np.hypot(x-70,z+228)
    flat=mask|(road<5)|(radius<26)|((abs(x)<50)&(z>=-51)&(z<-12))|(glade<50)
    apron=flat.copy()
    weight=np.zeros_like(road)
    for i in range(18):
        weight+=~apron
        pad=np.pad(apron,1,mode='edge')
        apron=np.logical_or.reduce([pad[j:j+D,k:k+W] for j in range(3) for k in range(3)])
    relief=6+6*np.cos(x/12+z/22)+5*np.sin(z/11)+3*np.cos(x/7-z/6)
    stream=abs(z+81-7*np.sin(x/18))
    heights=69+np.rint(weight*relief/18).astype(int)
    heights=np.where((stream<10)&~flat,63+(stream*.43).astype(int),heights)
    heights=np.where((stream<10)&(abs(x-9)<14)&~mask,63,heights)
    for k in range(Y,int(heights.max())+1):
        row=vox[k-Y]
        row[heights>k]=key('stone')
        row[(heights>k)&(heights<k+4)]=key('rooted_dirt')
        row[heights==k]=key('grass_block')
        if k<=65:row[heights<k]=key('water')
    def put(i,j,k,m):
        assert X<=i<X+W and Z<=k<Z+D and Y<=j<Y+H,(i,j,k,m)
        vox[j-Y,k-Z,i-X]=key(m)
    for b,a in np.argwhere((road<3.6)|(radius<22)):
        i,k=a+X,b+Z
        t=road[b,a]
        r=radius[b,a]
        if r<22:
            ring=int(r)
            m='calcite' if ring in (6,15,21) else 'birch_planks' if ring in (7,16) or abs(abs(i)-abs(k))<1 else 'spruce_planks'
            if ring in (5,14,20):m='dark_oak_planks'
        elif stream[b,a]<11:
            m='dark_oak_planks' if t>2 else 'oak_planks'
        elif t<2.1:m=rng.choice(['packed_mud','rooted_dirt','coarse_dirt','packed_mud','rooted_dirt'])
        elif t<2.8:m='mossy_stone_bricks' if k%7 else 'chiseled_stone_bricks'
        else:m=rng.choice(['grass_block','moss_block','grass_block'])
        put(i,69,k,m)
    put(0,69,0,'gold_block')
    lyra.build(put)
    sylvan_forge.build(lambda a,h,b,m:put(a,h,b-5,m))
    def post(i,k,h,cap):
        for y in range(70,70+h):put(i,y,k,'dark_oak_wood')
        put(i,70+h,k,cap)
    # Close-set wooden piles and shallow suspended handrails follow the sloping centreline.
    for sign in [-1,1]:
        for k in range(-96,-69):
            i=round(-k*14/120)+sign*4
            if mask[k-Z,i-X]:continue
            if k in (-94,-72):
                for h in range(60,78):put(i,h,k,'dark_oak_log')
                put(i,78,k,'sea_lantern')
            elif -94<k<-72:
                h=71+round(5*((k+83)/11)**2)
                put(i,h,k,'spruce_planks')
                for j in range(70,h):put(i,j,k,'dark_oak_fence' if k%3==0 or j==70 else 'air')
            put(i,69,k,'dark_oak_planks')
    # Boughs curve over the processional road. The glowing seed is the wayfinding motif.
    for a,b,h in [(4,-34,18)]:
        for sign in (-1,1):
            for j in range(h+1):
                off=round(11*(1-(j/h)**3))
                for u in range(-1,2):
                    for v in range(-1,2):
                        i,k=a+sign*(off+u),b+v
                        m='dark_oak_wood' if v!=1 else ['smooth_quartz','waxed_oxidized_copper','dark_prismarine'][u+1]
                        if not j:
                            for t in range(59,70):put(i,t,k,'dark_oak_log')
                        put(i,70+j,k,m)
            for j in range(5):
                for u in range(-2,3):
                    for v in range(-2,3):
                        if u*u+v*v<=(5-j):
                            put(a+sign*11+u,70+j,b+v,'stone_bricks' if j<3 else 'dark_prismarine')
        for j in range(h-3,h+1):put(a,70+j,b,'chain')
        for y in range(-3,4):
            for dx in range(-2,3):
                if abs(dx)+abs(y)*.67<=2.1:
                    put(a+dx,65+h+y,b,'sea_lantern' if abs(dx)+abs(y)*.67<1.25 else 'gold_block')
    # A pair of raised wings, visible over the glade from the southern fork.
    for sign in (-1,1):
        for i in range(18):
            for j in range(2,31):
                u=i/17
                rim=(u-.48)**2/.25+(j-14-i*.72)**2/61
                tail=(u-.38)**2/.17+(j-11+i*.32)**2/23
                if min(rim,tail)>1:continue
                mat='dark_prismarine' if min(rim,tail)>.75 else 'waxed_oxidized_copper'
                if (i-10)**2+(j-21)**2<10:mat='verdant_froglight'
                if abs(j-14-i*.72)<.65 or abs(j-11+i*.32)<.55:mat='gold_block'
                for k in range(i//4,(i+1)//4+1):put(95+i*sign,70+j,-281+k,mat)
    for j in range(60,95):
        for a in range(-1,2):
            for b in range(-1,2):put(95+a,j,-281+b,'ochre_froglight' if j>88 else 'dark_oak_wood')
    for i in range(6):
        for sign in (-1,1):
            put(95+sign*i,94+i,-281,'gold_block')
            put(95+sign*i,95+i,-281,'gold_block' if i<5 else 'sea_lantern')
    for j in range(165):
        angle=rng.random()*math.tau
        r=rng.uniform(48,57)
        a,b=round(70+r*math.cos(angle)),round(-228+r*math.sin(angle))
        if mask[b-Z,a-X] or road[b-Z,a-X]<6:continue
        level=int(heights[b-Z,a-X])
        for t in range(rng.randrange(1,4)):put(a,level+1+t,b,'moss_block')
        put(a,level+t+2,b,'ochre_froglight' if j%5==0 else 'flowering_azalea_leaves[persistent=true]')
    for b,a in np.argwhere((glade<47)&(road>4)):
        i,k=a+X,b+Z
        if math.cos(i*.33)+math.sin(k*.31)+math.sin(i*.12+k*.2)>1.05:
            put(i,69,k,'moss_block')
    anchors=[(-18,-55,1.13),(25,-57,1.22),(-14,-95,1.18),(33,-103,1.15),(9,-164,.94),(69,-148,1.1),(-6,-229,1.12),(133,-230,1.06),(46,-275,1.08),(136,-268,1.09)]
    for _ in range(490):
        i=rng.randint(X+22,X+W-23);k=rng.randint(Z+22,Z+D-23)
        if math.hypot(i,k)<55 or (-67<k<0 and abs(i)<55) or math.hypot(i-70,k+228)<55 or stream[k-Z,i-X]<10 or road[k-Z,i-X]<12:continue
        if math.hypot(i-95,k+281)<35:continue
        if min(math.hypot(i-u,k-v) for u,v,s in anchors)>23:anchors.append((i,k,rng.uniform(.58,1)))
    for n,(i,k,s) in enumerate(anchors):
        def plant(a,h,b,m):
            if mask[b-Z,a-X] and h<77 or road[b-Z,a-X]<5 or glade[b-Z,a-X]<47:return
            if h>=70 and vox[h-Y,b-Z,a-X] and m!='dark_oak_wood':return
            put(a,h,b,m)
        sylvan_tree.tree(plant,i,int(heights[k-Z,i-X])+1,k,n+874,s)
    for i,k in [(-17,-10),(17,-10),(-17,10),(17,10),(-24,-19),(24,-19),(0,-57),(19,-58),(2,-100),(22,-99),(35,-153),(23,-156)]:
        if mask[k-Z,i-X]:continue
        for y in range(65,70):put(i,y,k,'stone_bricks')
        post(i,k,3,'sea_lantern')
        put(i,74,k,'dark_prismarine')
    out.mkdir(exist_ok=False)
    (out/'palette.json').write_text(json.dumps(list(ids),indent=2))
    with (out/'south.bin').open('xb') as f:
        f.write(struct.pack('>6i',X,Y,Z,W,H,D))
        vox.astype('>u2').tofile(f)

def audit(d,out):
    schematic.export(out,out/'tiles',2)
    _,v,p=schematic.load(out)
    def read(x,y,z):return 'minecraft:'+p[v[y-Y,z-Z,x-X]].split('[')[0]
    paths={'glade':[[0,0],[14,-120],[41,-171],[70,-228]]}
    for a in d['npc'][:2]:paths[a['id']]=a['via']+[[a['pos'][0],-32]]
    checked={}
    for name,pts in paths.items():
        row=walk(read,d['city'],pts,70)
        assert row['status']=='WITNESS',(name,row)
        checked[name]=row['steps']
    area=d['zones'][0]
    poly=Image.new('1',(W,D))
    ImageDraw.Draw(poly).polygon([(x-X,z-Z) for x,z in area['polygon']],fill=1)
    eligible=np.asarray(poly).copy()
    for b,a in np.argwhere(eligible):
        eligible[b,a]=read(X+a,69,Z+b) in BASE and not np.any(v[70-Y:74-Y,b,a])
    cx,cz=area['center']
    options=[(a,b) for a in range(cx-44,cx+45) for b in range(cz-44,cz+45)
             if 18**2<=(a-cx)**2+(b-cz)**2<=44**2 and eligible[b-Z-2:b-Z+3,a-X-2:a-X+3].all()]
    assert all(any((a>=cx)==sx and (b>=cz)==sz for a,b in options) for sx in [True,False] for sz in [True,False])
    checked['static_5x5x4_positions']=len(options)
    checked['terrain_sha256']=hashlib.sha256(Path('src/main/resources/config/terrain_v4.json').read_bytes()).hexdigest()
    print(checked)
    (out/'routes.json').write_text(json.dumps(checked,indent=2))
    with zipfile.ZipFile(out/'Sylvaris-Glade.zip','x',zipfile.ZIP_DEFLATED) as zip:
        for f in sorted((out/'tiles').iterdir()):zip.write(f,f.name)
if __name__=='__main__':
    dst=Path(sys.argv[1])
    meta=source()
    make(meta,dst)
    audit(meta,dst)
