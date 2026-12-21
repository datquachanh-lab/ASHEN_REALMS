"""Noctharis. Pilgrim ring streets, the inner belfry and a flooded outer ditch."""
from pathlib import Path
import json,math,os,random,struct,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw
from sylvan_world import field,N,O,Y,H
from sylvaris import source
from clearance import check
import noct_arenas,noct_clock,noct_gate,noct_hunts,noct_service,noct_street,veiled_prophet

SITES={1:(287,-84),2:(71,-327),3:(-444,221),4:(-453,-266),5:(215,-737),6:(-163,-815)}

def build(out):
    d=source(5)
    assert not out.exists()
    ids={'air':0}
    def key(m):return ids.setdefault(m,len(ids))
    z,x=np.ogrid[-O:O,-O:O]
    x=x.astype('f');z=z.astype('f')
    def radius(a,b):return np.hypot(x-a,z-b)
    keep=np.zeros((N,N),'u1')
    markers=[]
    for j,a,b,h,n,m in d['cross_sections']:
        assert h==70
        keep[O+j,O+a:O+b+1]=n
        if m in (2,4):markers.extend((i,j,m) for i in range(a,b+1))
    def protected(i,j):return bool(keep[O+j,O+i])
    road=field(d['roads_xz']+[p['via'] for p in d['npc']],52)
    rim=field([d['border_xz'][0]+d['border_xz'][0][:1]],126)
    outline=Image.new('L',(N,N))
    ImageDraw.Draw(outline).polygon([(a+O,b+O) for a,b in d['border_xz'][0]],fill=255)
    rim[np.array(outline)==0]*=-1
    flat=np.maximum(abs(x),abs(z))-419
    paths=[d['feature_xz']]
    for r in (91,183,275,367):
        s=r-46
        paths.append([(s,r),(-s,r),(-r,s),(-r,-s),(-s,-r),(s,-r),(r,-s),(r,s),(s,r)])
    for k in range(-276,277,92):
        paths.extend([[(-375,k),(375,k)],[(k,-375),(k,375)]])
    for area in d['zones']:
        a,b=area['center'];i,j=SITES[area['zone']]
        flat=np.minimum(flat,radius(a,b)-63)
        flat=np.minimum(flat,radius(i,j)-35)
        length=math.hypot(a-i,b-j)
        paths.append([(a,b),(round(i+(a-i)*28/length),round(j+(b-j)*28/length))])
        paths.append([(round(i+28*math.cos(t)),round(j+28*math.sin(t))) for t in np.linspace(0,math.tau,56)])
    for a in d['grades']:
        flat=np.minimum(flat,radius(a['x'],a['z'])-(107 if a['key']!='G' else 73))
    flat=np.minimum(flat,np.maximum(abs(x)-57,abs(z-944)-24))
    route=np.minimum(road,field(paths,42))
    stone=key('stone');wet=key('water')
    noise=np.sin(x/21-z/13)*4+np.cos(x/8+z/15)*2+np.sin(z/4+x/6)
    hill=14+11*np.cos(x/47+z/66)+10*np.sin(z/39)+noise
    rise=np.where(rim<6,-14,np.where(rim<37,-np.minimum(14,37-rim),hill))
    g=(69+np.rint(rise*np.clip(flat/18,0,1)*np.clip((route-8)/21,0,1))).astype('i2')
    g[keep>0]=69
    v=np.zeros((H,N,N),dtype='u1')
    def put(i,h,j,m):
        assert -O<=i<O and -O<=j<O and Y<=h<Y+H,(i,h,j,m)
        v[h-Y,j+O,i+O]=key(m)
    for h in range(Y,int(g.max())+1):
        layer=v[h-Y]
        layer[g>=h]=stone if h<56 else key('deepslate' if h%8<3 else 'tuff')
        if h<=63:layer[g<h]=wet
    t=np.where(noise>1.3,key('coarse_dirt'),key('grass_block')).astype('u1')
    t[g<64]=stone
    inner=np.maximum(abs(x),abs(z))
    t[(inner<380)&(noise<3)]=key('mossy_stone_bricks')
    t[(route<6)|(keep>0)]=key('deepslate_tiles')
    t[(route<4)]=key('stone_bricks')
    t[(route<3)&(noise>1.4)]=key('cracked_stone_bricks')
    t[(route<.8)&(inner<373)]=key('polished_andesite')
    for area,base in zip(d['zones'],('mossy_cobblestone','cracked_stone_bricks','polished_andesite','deepslate_bricks','stone_bricks','deepslate_tiles')):
        i,j=area['center'];r=radius(i,j)
        t[(r<49)&(route>5)]=key(base)
        t[(abs(r-42)<1)&(route>5)]=key('chiseled_stone_bricks')
    for a in d['grades']:
        i,j=a['x'],a['z'];p=a['pad'];r=radius(i,j)
        angle=np.arctan2(z-j,x-i)
        t[r<p+2]=key('deepslate_tiles')
        t[(r<p)&((abs(r-p*.87)<1)|(abs(r-p*(.61+.13*np.cos(8*angle)))<.9))]=key('polished_andesite')
        t[(r<p)&(abs(r-p*.4)<2)&(np.cos(8*angle)>.82)]=key('gold_block')
    r=radius(0,0)
    t[r<24]=key('deepslate_tiles')
    t[(r<24)&((abs(r-21)<.75)|(abs(r-14-4*np.cos(8*np.arctan2(z,x)))<.8))]=key('polished_andesite')
    v[g-Y,np.arange(N)[:,None],np.arange(N)]=t
    noct_clock.build(put,protected)
    noct_gate.build(put,protected)
    noct_service.build(put,protected)
    noct_arenas.build(put,d)
    veiled_prophet.build(put)
    for a in d['zones']:
        n=a['zone'];noct_hunts.build(put,n,*SITES[n],a['center'])
    blocked=(route<5.6)|(keep>0)|(g!=69)|(inner<25)|(v[70-Y:].any(axis=0))
    blocked|=(abs(x)<59)&(z>-112)&(z<105)
    for a in d['zones']:
        blocked|=radius(*a['center'])<54
        blocked|=radius(*SITES[a['zone']])<30
    for a in d['grades']:blocked|=radius(a['x'],a['z'])<109
    blocked|=(abs(x)<62)&(abs(z-945)<32)
    rng=random.Random(5781)
    lots=[]
    for i in range(-365,366,92):
        for j in range(-365,366,92):
            for side in range(4):
                for u in (19,43,67):
                    a,b=[(i+u,j+69),(i+17,j+u),(i+u,j+17),(i+69,j+u)][side]
                    if blocked[b+O-11:b+O+12,a+O-11:a+O+12].any():continue
                    k=rng.choices(range(6),[4,4,3,2,2,2])[0]
                    if (a,b)==(138,72):
                        blocked[b+O-11:b+O+12,a+O-11:a+O+12]=True
                        continue
                    noct_street.build(put,a,b,side,k)
                    blocked[b+O-11:b+O+12,a+O-11:a+O+12]=True
                    lots.append((a,b,side,k))
    lamps=[]
    for j,i in np.argwhere((route>4.6)&(route<=5.3)&(keep==0)&(g==69)&(inner>31)):
        a,b=int(i)-O,int(j)-O
        if v[70-Y:,j-1:j+2,i-1:i+2].any() or abs(b-850)<120 and abs(a)<75:continue
        if any((a-u)**2+(b-w)**2<19**2 for u,w in lamps):continue
        lamps.append((a,b))
        for k,m in enumerate(('polished_blackstone_bricks','polished_basalt','polished_basalt','waxed_cut_copper','ochre_froglight','deepslate_tiles')):put(a,k+70,b,m)
    for _ in range(63000):
        a,b=rng.randint(-910,910),rng.randint(-973,959)
        i,j=a+O,b+O
        if rim[j,i]<39 or (blocked[j,i] and flat[j,i]<3) or route[j,i]<9 or g[j,i]<65:continue
        if flat[j,i]<=0 and max(abs(a),abs(b))>419:continue
        h=int(g[j,i])
        if keep[j-2:j+3,i-2:i+3].any():continue
        if v[h-Y+1:,j-3:j+4,i-3:i+4].any():continue
        height=rng.randrange(6,18)
        for u in range(1,height+1):
            put(a,h+u,b,'dark_oak_wood')
            if u<4:continue
            w=min(2,(height-u)//4)
            for dx in range(-w,w+1):
                for dz in range(-w,w+1):
                    if 0<abs(dx)+abs(dz)<=w and rng.random()<.91:put(a+dx,h+u,b+dz,'green_terracotta')
    import umbrakin
    # Cool materials belong to the map itself, independent of client shaders.
    old=list(ids)
    dye={'gold_block':'amethyst_block','waxed_cut_copper':'polished_blackstone','waxed_exposed_cut_copper':'crying_obsidian','waxed_oxidized_cut_copper':'purple_concrete','ochre_froglight':'pearlescent_froglight','shroomlight':'sea_lantern','calcite':'polished_deepslate','spruce_planks':'blackstone','cyan_stained_glass':'purple_stained_glass','grass_block':'coarse_dirt'}
    lut=np.array([key(dye.get(m,m)) for m in old],dtype='u1')
    for layer in v:layer[:]=lut[layer]
    stairs=umbrakin.build(put,protected)
    for i,h,j in stairs:
        assert v[h-Y-1,j+O,i+O] and not v[h-Y:h-Y+3,j+O,i+O].any(),(i,h,j)
    assert not v[70-Y:73-Y,81+O:93+O,132+O].any()
    for i,j,m in markers:put(i,69,j,'gold_block' if m==2 else 'crying_obsidian')
    print('blocks',len(ids),'lights',len(lamps),'lots',len(lots),'height',g.min(),g.max(),flush=True)
    assert len(ids)<128
    out.mkdir(exist_ok=False)
    if os.name=='nt':subprocess.run(['compact.exe','/C','/Q',str(out.resolve())],check=True)
    (out/'palette.json').write_text(json.dumps(list(ids),indent=2))
    (out/'features.json').write_text(json.dumps(dict(sites=SITES,lamps=lamps,lots=lots,stairs=stairs),indent=2))
    with (out/'south.bin').open('xb') as f:
        f.write(struct.pack('>6i',-O,Y,-O,N,H,N))
        for plane in v:plane.astype('>u2').tofile(f)
    check(out,5)
if __name__=='__main__':build(Path(sys.argv[1]))
