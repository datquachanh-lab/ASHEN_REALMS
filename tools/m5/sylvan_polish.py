"""An additive pass over the verified Sylvaris 04, isolated output only."""
from pathlib import Path
import sys,struct,json,math,random,subprocess,os
from collections import Counter
import numpy as np
from clearance import load,check
from sylvan_world import field,O,Y,N,H
from sylvaris import source
from sylvan_tree import tree

def build(src,out):
    import moon_palace,canopy_homes,grove_rims
    d=source()
    assert not out.exists() and (src/'paper.json').exists()
    (x0,y0,z0),original,p=load(src)
    assert (x0,y0,z0)==(-O,Y,-O)
    ids={s:i for i,s in enumerate(p)}
    def key(m):return ids.setdefault(m,len(ids))
    v=np.asarray(original,dtype='u1')
    rng=random.Random(58130)
    keep=np.zeros((N,N),dtype='i2')
    for z,a,b,h,n,m in d['cross_sections']:keep[O+z,O+a:O+b+1]=h+n
    routes=field(d['roads_xz']+[a['via'] for a in d['npc']],24)
    def protected(x,z):return bool(keep[z+O,x+O] or routes[z+O,x+O]<5)
    def put(x,y,z,m):
        assert Y<=y<Y+H
        v[y-Y,z+O,x+O]=key(m)
    def get(x,y,z):return int(v[y-Y,z+O,x+O])
    # Reserve the center's older buildings and place the new elevated neighborhoods around them.
    def level(l,r,a,b):
        v[:69-Y,O+a:O+b+1,O+l:O+r+1]=key('stone')
        v[69-Y,O+a:O+b+1,O+l:O+r+1]=key('grass_block')
        v[70-Y:,O+a:O+b+1,O+l:O+r+1]=0
        for x in range(l,r+1):
            for z in range(a,b+1):
                dist=routes[z+O,x+O]
                if dist<4.5:put(x,69,z,'spruce_planks' if dist<3 else 'oak_planks')
    level(-55,55,-110,-70)
    level(-85,-52,-62,47);level(52,85,-62,47)
    moon_palace.build(put)
    canopy_homes.build(put,protected)
    grove_rims.build(put,d)
    # Ivory compass with eight petals inlaid into the plaza. Center is the original M4 landing.
    for i in range(-23,24):
        for j in range(-23,24):
            r=math.hypot(i,j)
            if not 0<r<22:continue
            t=math.atan2(j,i)
            l=math.cos(8*t);rose=6+10*((1+l)/2)**1.6
            mat='spruce_planks'
            if r<18:mat='dark_oak_planks'
            if r<rose:mat='mossy_stone_bricks' if r<6 else 'oak_planks'
            if abs(r-rose)<.8 or abs(r-18)<.65 or abs(r-21)<.7:mat='calcite'
            if (l>.9 and r<12) or abs(r-4)<.6:mat='gold_block'
            if r<2.4:mat='quartz_block'
            put(i,69,j,mat)
    # Reflecting pools sit in continuous stone shells outside the walkway.
    for s in [-1,1]:
        for i in range(13,49):
            for j in range(4,42):
                x=s*i
                r=((i-31)/15)**2+((j-22)/14)**2
                if r>1.25 or protected(x,j):continue
                if get(x,70,j) not in [0,key('grass_block'),key('rooted_dirt'),key('stone')]:continue
                mat='mossy_stone_bricks'
                if r<.83 and not any(protected(x+a,j+b) for a,b in [(1,0),(-1,0),(0,1),(0,-1)]):
                    put(x,68,j,'sea_lantern' if (i+2*j)%14==0 else 'prismarine_bricks')
                    mat='water'
                elif r<1.04:mat='calcite'
                put(x,69,j,mat)
        # Petite four-sided bloom in each pool.
        cx,cz=s*31,22
        for i in range(-6,7):
            for j in range(-6,7):
                r=math.hypot(i,j)
                t=math.atan2(i,j)
                if r>4.9+1.35*math.cos(5*t) or protected(i+cx,j+cz):continue
                for k in range(69,71+round(.09*r*r)):
                    put(cx+i,k,cz+j,'dark_prismarine' if k==69 else 'cherry_planks' if r>3.5 else 'pink_terracotta')
        for k in range(70,77):
            for i,j in [(0,0),(1,0),(-1,0),(0,1),(0,-1)]:
                put(cx+i,k,cz+j,'ochre_froglight' if k>=74 else 'gold_block')
    for x in range(-50,51):
        for z in range(4,42):
            if get(x,69,z)!=key('water'):continue
            for dx,dz in ((-1,0),(1,0),(0,1),(0,-1)):
                if not get(x+dx,69,z+dz):put(x+dx,69,z+dz,'calcite')
    # Retire the small entrance arch and paired trees where the new trunk grows.
    level(-39,46,-69,-40)
    level(-17,21,-39,-29)
    import world_tree
    world_tree.grow(put,get,protected)
















    # Ground relief, shrubs and hanging flower clusters. Skip the gameplay footprint.
    surface=np.zeros((N,N),dtype='i2')
    ground={key(m) for m in ('grass_block','moss_block','stone','rooted_dirt','andesite','coarse_dirt')}
    for k,plane in enumerate(v):
        idx=np.isin(plane,list(ground))
        surface[idx]=Y+k
    def bed(a,b):return int(surface[b+O,a+O])
    def clear(a,b):
        if protected(a,b):return False
        h=bed(a,b)
        return 64<h<126 and get(a,h+1,b)==0
    leaves=['azalea_leaves[persistent=true]','flowering_azalea_leaves[persistent=true]','oak_leaves[persistent=true]','cherry_leaves[persistent=true]']
    def shrub(a,b,size,color):
        for x in range(a-size,a+size+1):
            for z in range(b-size,b+size+1):
                q=(x-a)**2+(z-b)**2
                if q>size*size+rng.random()*2 or not clear(x,z):continue
                y=bed(x,z)+1
                height=max(1,round((size*.75+1)*(1-q/(size*size+1))+.8*rng.random()))
                for h in range(y,y+height):
                    if get(x,h,z):break
                    put(x,h,z,leaves[color if h==y+height-1 and rng.random()<.78 else 0])
    for i in range(6400):
        x=rng.randint(-860,860);z=rng.randint(-825,895)
        if not clear(x,z):continue
        if any(math.hypot(x-a['x'],z-a['z'])<a['extent']+8 for a in d['grades']):continue
        shrub(x,z,rng.choice([1,2,2,3]),rng.choice([0,1,2]))
    # A broken understory edge, higher trees bending in towards the glades.
    features=json.loads((src/'features.json').read_bytes())
    centers=[(a['center'][0],a['center'][1]) for a in d['zones']]
    for n,(cx,cz) in enumerate(centers,1):
        tx,tz=features['sites'].get(str(n),[95,-281])
        bearing=math.atan2(tz-cz,tx-cx)
        for i in range(38):
            phi=bearing+(1 if i%2 else -1)*rng.uniform(.43,2.95)
            r=rng.uniform(50,72)
            x,z=round(cx+r*math.cos(phi)),round(cz+r*math.sin(phi))
            if not clear(x,z) or math.hypot(x-tx,z-tz)<21:continue
            shrub(x,z,rng.randint(2,5),[1,3,0,2,1,2][n-1])
            if i%5:continue
            def plant(a,h,b,m):
                if protected(a,b) or math.hypot(a-cx,b-cz)<47 or math.hypot(a-tx,b-tz)<18:return
                if get(a,h,b) and h>bed(a,b) and m!='dark_oak_wood':return
                if n==2 and 'leaves' in m:m=leaves[3]
                if n==6 and 'leaves' in m:m='spruce_leaves[persistent=true]'
                put(a,h,b,m)
            tree(plant,x,bed(x,z)+1,z,800*n+i,rng.uniform(.68,1.11))
        for a in range(-52,53):
            for b in range(-52,53):
                x,z=cx+a,cz+b
                if a*a+b*b>2601 or get(x,69,z) not in ground:continue
                bands=math.cos((a+2*b)/7)+math.cos((2*a-b)/5)+math.sin(b/2.6+math.sin(a*.3)*2)
                if bands<.32:continue
                put(x,69,z,('moss_block','grass_block','coarse_dirt','rooted_dirt','mossy_stone_bricks','coarse_dirt')[n-1] if bands>1.32 else 'moss_block')
        # A distinct botanical motif beside each hunting road, embedded flush with the ground.
        edge,core,heart,petals=[
            ('smooth_sandstone','birch_planks','gold_block',4),
            ('calcite','granite','smooth_sandstone',5),
            ('mossy_cobblestone','tuff','calcite',3),
            ('rooted_dirt','spruce_planks','oak_planks',6),
            ('calcite','mossy_stone_bricks','gold_block',8),
            ('coarse_dirt','packed_mud','rooted_dirt',3)][n-1]
        for side in (-1,1):
            for step in range(6,44,9):
                dist=side*rng.uniform(6.5,10)
                xx=round(cx+step*math.cos(bearing)-dist*math.sin(bearing))
                zz=round(cz+step*math.sin(bearing)+dist*math.cos(bearing))
                for dx in range(-6,7):
                    for dz in range(-6,7):
                        x,z=xx+dx,zz+dz
                        if get(x,69,z) not in ground or get(x,70,z):continue
                        q=math.hypot(dx,dz)
                        f=3.8+1.6*math.cos(petals*math.atan2(dz,dx)+step)
                        if q<=f:put(x,69,z,heart if q<=1 else edge if q>f-1 else core)
                if not protected(xx,zz) and get(xx,69,zz)==key(heart):
                    put(xx,70,zz,'verdant_froglight' if n%2 else 'ochre_froglight')
                    for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                        if not protected(xx+dx,zz+dz) and not get(xx+dx,70,zz+dz):
                            put(xx+dx,70,zz+dz,leaves[3 if n==2 else 1])
    for i in range(275):
        a=rng.randint(-90,90);b=rng.randint(-65,72)
        if math.hypot(a,b)<25 or -51<=b<=-19 and 19<=abs(a)<=47:continue
        if clear(a,b):shrub(a,b,rng.choice([1,2,3]),rng.choice([3,1,1,0]))
    # Lit, fluted standing stones soften exposed arena slopes, while retaining both flanks.
    for gr in d['grades']:
        cx,cz=gr['x'],gr['z']
        for i in range(60):
            phi=i*math.tau/60
            rr=gr['extent']+rng.uniform(10,23)
            x,z=round(cx+rr*math.cos(phi)),round(cz+rr*math.sin(phi))
            if not clear(x,z):continue
            shrub(x,z,rng.randint(2,4),rng.choice([1,2]))
    # Avoid burying older vines or leaving them suspended at the edge of a cut.
    for z in range(-122,52):
        for x in range(-92,93):
            for h in range(150,69,-1):
                if get(x,h,z) in (ids['cave_vines[age=25,berries=true]'],ids['cave_vines_plant[berries=false]']) and get(x,h+1,z)==0:put(x,h,z,'air')
    # Remove severed tree crowns only. Seed all six faces except the sky, flood using face adjacency.
    city=v[69-Y:,O-135:O+69,O-111:O+112]
    occupied=city!=0
    reached=occupied.copy()
    reached[1:,1:-1,1:-1]=False
    for step in range(330):
        nxt=reached.copy()
        for axis in range(3):
            t=nxt.swapaxes(axis,0)
            r=reached.swapaxes(axis,0)
            t[1:]|=r[:-1]
            t[:-1]|=r[1:]
        nxt&=occupied
        if np.array_equal(nxt,reached):break
        reached=nxt
    else:raise RuntimeError('crown support')
    lost=occupied&~reached
    foliage=[i for m,i in ids.items() if 'leaves' in m or 'vines' in m or m in ('dark_oak_wood','spruce_wood')]
    print('detached',Counter(list(ids)[i] for i in city[lost]))
    city[lost&np.isin(city,foliage)]=0
    print('palette',len(ids),'changed',sum(np.count_nonzero(i!=j) for i,j in zip(v,original)),flush=True)
    assert len(ids)<255
    out.mkdir(exist_ok=False)
    if os.name=='nt':subprocess.run(['compact.exe','/C','/Q',str(out.resolve())],check=True)
    (out/'polish.json').write_text(json.dumps(dict(base='04',changed=sum(int(np.count_nonzero(i!=j)) for i,j in zip(v,original)))))
    (out/'palette.json').write_text(json.dumps(list(ids),indent=2))
    (out/'features.json').write_text(json.dumps(features,indent=2))
    with (out/'south.bin').open('xb') as f:
        f.write(struct.pack('>6i',-O,Y,-O,N,H,N))
        for plane in v:plane.astype('>u2').tofile(f)
    check(out,2)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
