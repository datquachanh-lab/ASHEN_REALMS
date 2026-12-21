"""Valthera south slice. Absolute coordinates, Y is block height. No server/save IO."""
import json, math, struct, random, sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import bridge,tide_tower,wharf

X0,Z0,Y0=-448,112,42
W,D,H=592,592,90
DATA=Path("review/m4")
geo=json.loads((DATA/'valthera-build.json').read_bytes())
grade=json.loads((DATA/'grade-book.json').read_bytes())['floors'][0]
assert geo['world']==grade['world']=='floor_01_valthera'
Z,X=np.mgrid[Z0:Z0+D,X0:X0+W]
def polygon(points):
    im=Image.new('L',(W,D))
    ImageDraw.Draw(im).polygon([(x-X0,z-Z0) for x,z in points],fill=1)
    return np.asarray(im,dtype=bool)
def distance(path,limit=None):
    nearest=np.full(X.shape,1.e5,dtype=np.float32)
    for (a,b),(c,d) in zip(path,path[1:]):
        u,v=c-a,d-b
        if max(a,c)<X0-90 or min(a,c)>X0+W+90 or min(b,d)>Z0+D+90:continue
        rect=np.s_[:,:] if limit is None else np.s_[max(0,min(b,d)-Z0-limit):max(0,max(b,d)-Z0+limit+1),max(0,min(a,c)-X0-limit):max(0,max(a,c)-X0+limit+1)]
        tx,tz=X[rect]-a,Z[rect]-b
        t=np.clip((tx*u+tz*v)/(u*u+v*v),0,1)
        np.minimum(nearest[rect],np.hypot(tx-t*u,tz-t*v),out=nearest[rect])
    return nearest
def ramp(v):
    t=np.clip(v,0,1)
    return t*t*(3-2*t)
def noise(step,rng):
    a=Image.fromarray(rng.random((D//step+2,W//step+2),dtype=np.float32))
    return np.asarray(a.resize((W,D),Image.Resampling.BICUBIC))*2-1
def box(x1,x2,z1,z2):
    return (X>=x1)&(X<=x2)&(Z>=z1)&(Z<=z2)
def assemble(extra=()):
    rng=np.random.default_rng(1939)
    pine=random.Random(4189)
    full=W==2500
    bay=distance(geo['proposed_bay_axis_xz'],140)
    shore=geo['proposed_coast_xz']
    coast=distance(shore+[shore[0]],140)*np.where(polygon(shore),np.float32(1),np.float32(-1))
    rough=noise(19,rng)
    wet=np.minimum(bay-26,coast)+2.5*rough
    port=box(-150,-76,570,596)|box(-61,-20,479,543)|box(-59,-41,453,470)
    wet=np.where(port,np.maximum(wet,10),wet)
    wet=np.where(box(-148,-77,597,671),np.minimum(wet,596-Z),wet)
    depth=(50+15*ramp((wet+23)/35))
    hill=10+18*noise(72,rng)+5*rough+2*noise(7,rng)
    height=depth+ramp((wet-10)/40)*hill.clip(-1,28)
    roads=grade['roads_xz']+[[[-113,520],[-113,596]],[[-113,576],[-80,563],[-63,531],[-63,498],[-45,498]]]
    track=np.full(X.shape,1.e5,dtype=np.float32)
    for path in roads:np.minimum(track,distance(path,30),out=track)
    if full:
        ridges=distance([[-860,-255],[-530,-476],[-254,-653],[16,-709],[292,-573],[600,-365],[754,-41]],300)
        crest=1-ramp((ridges+rough*21)/235)
        height+=crest*(33+22*noise(54,rng)+rough*5)*ramp((wet-30)/50)
        height=np.minimum(height,130)
    protected=np.zeros(X.shape,dtype=bool)
    legal=np.zeros_like(protected)
    for z,a,b,y,_,mode in grade['cross_sections']:
        if not Z0<=z<Z0+D or b<X0 or a>=X0+W:continue
        part=np.s_[z-Z0,max(a-X0,0):min(b-X0+1,W)]
        protected[part]=True
        if mode!=1:legal[part]=True
    zone=polygon(geo['zones'][3]['polygon'])
    boss=np.hypot(X+340,Z-260)
    # Smooth buffer to avoid vertical cuts against spawn flats, keep a serrated coast.
    town=box(22,168,116,251) if any(m.__name__=="dawnwatch" for m in extra) else np.zeros_like(legal)
    margin=town|legal|port|zone|(distance(roads[-1])<6)|(distance(roads[-2])<6)|(boss<=65)|box(-354,-326,326,337)
    if full:
        district=np.zeros(X.shape,dtype=np.uint8)
        for i,item in enumerate(grade['zones'],1):district[polygon(item['polygon'])]=i
        margin|=district>0
    influence=margin.copy()
    for j in range(1,26):
        pad=np.pad(influence,1)
        grown=influence|pad[1:-1,:-2]|pad[1:-1,2:]|pad[:-2,1:-1]|pad[2:,1:-1]
        ring=grown&~influence
        height[ring]=65+(height[ring]-65)*ramp(j/np.where(wet[ring]<0,6,25))
        influence=grown
    height[margin]=65
    # Limit abrupt slopes between dry adjoining blocks at the waterfront.
    for _ in range(14):
        p=np.pad(height,1,mode='edge')
        lo=np.minimum.reduce([p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]])
        height=np.where(margin,height,np.minimum(height,np.maximum(lo+1,65)))
    basin=box(-148,-77,597,671)
    shore_dist=np.minimum.reduce([X+148,-77-X,671-Z])
    height[basin]=np.minimum(height[basin],(59-9*ramp((shore_dist[basin]+rough[basin]*3)/9)))
    height[protected&~legal]=np.minimum(65,height[protected&~legal])
    for z,a,b,y,_,mode in grade['cross_sections']:
        if mode!=1 and Z0<=z<Z0+D and b>=X0 and a<X0+W:
            height[z-Z0,max(a-X0,0):min(b-X0+1,W)]=y-1
    if full:
        import hunts
        hunts.grade_sites(height,X,Z,protected,district,ramp)
    height=np.rint(height).astype(np.int32)
    del influence,ring,pad,grown,lo,p,coast,depth,hill,bay,basin,shore_dist
    ids={'air':0}
    def idx(b):
        i=ids.setdefault(b,len(ids))
        if i>255:raise ValueError('palette overflow')
        return i
    vox=np.zeros((H,D,W),dtype=np.uint8)
    def put(x,y,z,b):
        if not (X0<=x<X0+W and Z0<=z<Z0+D and Y0<=y<Y0+H):raise ValueError((x,y,z,b))
        vox[y-Y0,z-Z0,x-X0]=idx(b)
    def ground(x,z):return int(height[z-Z0,x-X0])
    for i,layer in enumerate(vox):
        y=Y0+i
        if y<=61:layer[:]=idx('water')
        layer[y<=height]=idx('stone')
        layer[(y<=height)&(y>=height-2)&(height>62)]=idx('dirt')
    surface=np.full(X.shape,idx('grass_block'),dtype=np.uint8)
    mix=rng.random(X.shape,dtype=np.float32)
    surface[height<=63]=idx('gravel')
    surface[(height<=63)&(rough>-.2)]=idx('sand')
    surface[(height>63)&(rough>.52)]=idx('moss_block')
    surface[zone&(rough>.25)]=idx('coarse_dirt')
    surface[zone&(rough>.36)&(mix<.56)]=idx('gravel')
    surface[zone&(rough>.55)]=idx('cobblestone')
    if full:
        melt=noise(52,rng)*52+rough*9
        ice=((X < -375+melt)&(Z<-78+melt))|(Z<-436+melt)|(district==5)|(district==6)
        surface[(height>85)&(rough>0.05)]=idx('andesite')
        surface[((ice&(height>=65))|(height>105))&(rough>-.53)]=idx('snow_block')
        surface[(district==2)&(rough>.16)]=idx('mossy_cobblestone')
        surface[(district==3)&(rough>.12)]=idx('coarse_dirt')
        surface[(district==6)&(mix<.26)]=idx('tuff')
        surface[(district==5)&(mix<.12)]=idx('stone')
    surface[port]=idx('stone_bricks')
    surface[port&(mix<.3)]=idx('andesite')
    for threshold,b in [(1,'coarse_dirt'),(.73,'gravel'),(.44,'packed_mud'),(.21,'rooted_dirt')]:
        surface[(mix<=threshold)&(track<3.2+.65*rough)]=idx(b)
    surface[(track>=3.2)&(track<3.9)&(mix>.18)]=idx('cobblestone')
    vox[height-Y0,Z-Z0,X-X0]=surface
    # Cover the full survey footprint on all three crossings before placing parapets.
    for z,x in np.argwhere(protected&~legal&(height<65)):
        i,j=x+X0,z+Z0
        def along(a,b,u,v):
            return ((i-a)*u+(j-b)*v)/math.hypot(u,v)
        axis=(-200,56,-122,178) if j<300 else (-67,452,298,-120)
        a,b,u,v=axis
        s=along(*axis)
        side=abs(along(a,b,-v,u))
        pitch=abs((s+5)%10-5)
        put(i,65,j,'stripped_spruce_log[axis=z]' if side>4.6 else 'spruce_planks')
        put(i,64,j,'dark_oak_log[axis=x]' if pitch<1 else 'stripped_dark_oak_log[axis=z]')
        if pitch<1 or 3.2<side<5:
            for y in range(max(ground(i,j)+1,59),64):
                if pitch<=1 or abs(63-y+pitch-4)<1:put(i,y,j,'spruce_log')
        if pitch<=1 and (3.2<side<5 or side<1):
            for y in range(ground(i,j)+1,60):put(i,y,j,'tuff_bricks')
    for z,x in np.argwhere(protected&~legal&(height==65)):
        if track[z,x]>3.8:put(x+X0,65,z+Z0,'cobblestone')
    for z,x in np.argwhere(legal):
        if (x+X0-95)**2<=1 and (abs(z+Z0-212)<=1 or abs(z+Z0-175)<=1):
            put(x+X0,65,z+Z0,'gold_block')





    trees=(height>=65)&~protected&~port&(track>7)&(boss>82)&(np.abs(wet)>4)
    trees&=~box(-155,-72,564,665)&~box(-65,-19,449,548)
    trees&=~zone&~town
    if full:
        trees&=district==0
        for item in grade['zones']:
            if item['zone']==4:continue
            a,b=item['center']
            trees&=(X-a)**2+(Z-b)**2>105**2
        for arena in grade['minis']+[grade['guardian']]:
            a,_,b=arena.get('boss') or arena['center']
            trees&=(X-a)**2+(Z-b)**2>(95 if 'center' in arena else 81)**2
        trees&=~(box(419,541,553,591)|box(-324,-236,-410,-368)|box(399,430,-322,-238)|box(321,350,271,369))
        for a,b,u,v,y,w,d in hunts.sites:
            wx,wz=(w,d) if u else (d,w)
            trees&=~box(a-wx-2,a+wx+2,b-wz-2,b+wz+2)
        del ridges,crest,ice
    taken=np.zeros_like(trees)
    for _ in range(85000 if full else 6000):
        x,z=pine.randrange(5,W-5),pine.randrange(5,D-5)
        if taken[z,x] or not trees[z-4:z+5,x-4:x+5].all() or rough[z,x]<-.48:continue
        taken[z-5:z+6,x-5:x+6]=True
        h=pine.randint(8,19)
        y=height[z,x]+1-Y0
        for k in range(3,h+1):
            r=max(0,round(3.4*(1-(k-3)/(h-2))+.45-(k%3)*.45))
            for dz in range(-r,r+1):
                for dx in range(-r,r+1):
                    if abs(dx)+abs(dz)<=r+1 and (abs(dx)+abs(dz)<r or pine.random()>.14):
                        vox[y+k,z+dz,x+dx]=idx('spruce_leaves[persistent=true]')
        vox[y:y+h,z,x]=idx('spruce_log')
        vox[y+h,z,x]=idx('spruce_leaves[persistent=true]')
    for module in (bridge,wharf,tide_tower,*extra):
        if module.__name__=='warhound':module.build(put,ground)
        else:module.build(put)
    if full:
        import outer
        outer.build(put,ground,grade)
        hunts.build(put,ground,{(i,j) for j,a,b,*_ in grade['cross_sections'] for i in range(a,b+1)},grade)
        import roads as guideposts
        guideposts.build(put,ground,grade,district,protected,vox,ids,X0,Z0,Y0)
        import verge
        verge.build(put,ground,protected,district,vox,X0,Z0,Y0,grade)
        for i in range(476,485):
            for j in range(471,474):put(i,73,j,'polished_andesite' if j==472 else 'deepslate_tiles')
        put(480,73,472,'crying_obsidian')
        # Use the M4 conservative footing palette on travel lines. Keep copper outside them.
        materials={'waxed_cut_copper':'gold_block','polished_diorite':'quartz_block',
                   'stripped_spruce_log':'spruce_log','stripped_dark_oak_log':'oak_log',
                   'snow_block':'white_concrete','ochre_froglight':'gold_block',
                   'red_terracotta':'bricks','waxed_oxidized_cut_copper':'polished_andesite'}
        for j,a,b,k,air,mode in grade['cross_sections']:
            for i in range(a,b+1):
                if track[j-Z0,i-X0]>2.5:continue
                top=vox[k-1-Y0,j-Z0,i-X0]
                name=tuple(ids)[top]
                m,tail,props=name.partition('[')
                if m in materials:put(i,k-1,j,materials[m]+tail+props)
    return vox, list(ids),height,track
def export(out,extra):
    vox,palette,top,road=assemble(extra)
    out.mkdir(parents=True,exist_ok=False)
    (out/'palette.json').write_text(json.dumps(palette,indent=2),encoding='utf8')
    with (out/'south.bin').open('wb') as fp:
        fp.write(struct.pack(">6i",X0,Y0,Z0,W,H,D))
        for layer in vox:layer.astype('>u2').tofile(fp)
    print('blocks',np.count_nonzero(vox),'states',len(palette))
if __name__=='__main__':
    export(Path(sys.argv[1]),[__import__(name) for name in sys.argv[2:]])
