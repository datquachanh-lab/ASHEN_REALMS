"""Carve underground spaces from an overburden layer; preserve all M4 clearances."""
import math,random
import numpy as np

def sink(put,protected):
    # Ore delivery line below the winding wheel, with branch adits on either side.
    wood='dark_oak_wood'
    copper='waxed_cut_copper'
    rim='polished_blackstone_bricks'
    lamp='ochre_froglight'
    for j in range(-134,-25):
        for x in (1,9):
            for i in range(x-2,x+3):
                put(i,61,j,'spruce_planks' if j%2==0 else 'dark_oak_planks')
            assert not protected(x,j),(x,j)
            put(x,62,j,'rail[shape=north_south,waterlogged=false]')
        if j%7==0:
            for x in (-2,12):put(x,61,j,lamp)
    for j in (-126,-115,-104,-93,-82,-71,-60,-49,-38,-27):
        for i in range(-9,20):
            for k in range(-1,2):
                h=76 if j<-68 else 79
                for y in range(h,h+3):put(i,y,j+k,copper if i in (-8,18) else wood)
                if i in (-9,-8,-7,17,18,19):
                    if not protected(i,j+k):
                        for y in range(62,h):put(i,y,j+k,wood if y%6 else rim)
                t=abs(i-5)
                if 6<=t<=12:put(i,h+6-t,j+k,wood)
            if i in (-4,14):
                for y in range(h-4,h):put(i,y,j,'chain')
                put(i,h-5,j,lamp)
    # Loaded industrial carts, open over the tracks. Full blocks, no physics entities.
    for x,j,m in ((9,-31,'iron_ore'),(9,-45,'raw_gold_block'),(1,-57,'coal_ore'),(9,-87,'copper_ore')):
        for i in range(-2,3):
            for k in range(-3,4):
                if abs(i)==1 and abs(k)==2:put(x+i,62,j+k,rim)
                for y in range(63,67):
                    shell=abs(i)==2 or abs(k)==3 or y==63
                    put(x+i,y,j+k,(copper if y==66 else rim if y==63 else 'spruce_planks') if shell else m)
                if abs(i)+abs(k)<3:put(x+i,67,j+k,m)
    # The last four bays sit inside exposed rock, braced by timbers.
    rng=random.Random(748)
    for j in range(-137,-74):
        for i in range(-13,24):
            dist=abs(i-5)
            toe=12+round(1.5*math.sin(j/5+i/4))
            crown=81+round(1.5*math.cos(i*.36+j*.29))-max(0,dist-6)
            for y in range(62,96):
                if dist<=toe and y<crown:continue
                if y<72 and protected(i,j):continue
                m='deepslate' if y%13<4 else 'andesite' if y%13<7 else 'tuff'
                if abs(y-68-3*math.cos(j/5))<=1.5 and rng.random()<.68:m='iron_ore' if i<0 else 'copper_ore'
                if (j+2*i-y)%27<3 and rng.random()<.43:m='coal_ore'
                if dist<13 and y<=78:continue
                put(i,y,j,m)
    for j in (-130,-119,-108,-97,-86):
        for s in (-1,1):
            for t in range(3):
                for y in range(62,62+rng.randint(1,4)):put(5+s*(9+t),y,j,'coal_ore' if s>0 else 'copper_ore')
            put(5+s*8,62,j,'dark_oak_wood')
            put(5+s*8,63,j,lamp)
    # The station ends in a solid, mineral-rich face.
    for x in range(-11,22):
        for z in range(-141,-132):
            for h in range(62,105):
                if z>-136+round(1.8*math.sin(h/4+x*.2)):continue
                m='tuff' if h%11<4 else 'stone'
                if abs(h-67-3*math.sin(x*.33))<1.5 and rng.random()<.6:m='gold_ore'
                if abs(h-79+5*math.cos(x*.35))<1:m='copper_ore'
                put(x,h,z,m)

def shell(v,key,g,d,road,rails,spur,x,z,edge,keep,put):
    # Narrower connecting tunnels open up into different vaulted extraction chambers.
    distance=np.minimum(np.minimum(road,rails),spur+np.where(spur>=12,99,0))
    void=25-1.5*distance
    void=np.maximum(void,39-.9*rails)
    def cavern(a,b,r,h):
        nonlocal void
        t=np.hypot(x-a,z-b)/r
        void=np.maximum(void,h*(1-np.maximum(0,t-.56)**2*2.7))
    cavern(0,-23,135,83)
    cavern(0,-99,58,94)
    cavern(0,84,56,59)
    for a in d['zones']:
        cx,cz=a['center']
        cavern(cx,cz,93,[61,58,66,52,59,74][a['zone']-1])
    for a in d['grades']:
        cavern(a['x'],a['z'],146,83)
    cavern(0,928,118,95)
    # Cover the map with solid stone. Chamfer the perimeter and expose only a few ore shafts.
    crags=3*np.cos(x/7+z/11)+4*np.sin(x/16-z/14)+1.8*np.sin(x/3+z/5)+np.cos(z/1.7)
    ceiling=np.clip(62+void+crags,70,157).astype('i2')
    ceiling[keep>0]=np.maximum(ceiling[keep>0],78)
    # Close the horizontal seam outside playable passages and behind all extraction chambers.
    ceiling=np.where((void+crags<10)&(keep==0)&(distance>9),g+1,np.maximum(ceiling,g+3))
    roof=np.clip(155+3*np.sin(x/36)+2*np.cos(z/15)+np.minimum(edge-10,0)*1.9,52,159).astype('i2')
    shaft=(np.hypot((x-5)*.7,z-17)<14+crags*.4)
    for a in d['zones']:
        i,j=a['center']
        shaft|=np.hypot(x-i+15,z-j-17)<7+crags*.45
    roof[shaft]=0
    for i,layer in enumerate(v):
        h=i+42
        if h<48:continue
        fill=(ceiling<=h)&(roof>=h)&(layer==0)
        layer[fill]=key('deepslate' if h%18<6 else 'stone' if h%18<15 else 'tuff')
        skin=fill&(ceiling+1>=h)
        layer[skin]=key('smooth_basalt' if h%9<3 else 'tuff')
    # Narrow seams of ore in broken pockets. Small crystal drops light their own host rock.
    rng=random.Random(3708)
    for n in range(2800):
        i,j=rng.randint(-880,880),rng.randint(-825,935)
        a,b=i+1250,j+1250
        if ceiling[b,a]+4>roof[b,a] or ceiling[b,a]<85:continue
        ore=rng.choice(['copper_ore','gold_ore','coal_ore','iron_ore','deepslate_redstone_ore'])
        for k in range(rng.randint(4,12)):
            i+=rng.randint(-1,2);j+=rng.randint(-1,1)
            for t in (-1,0,1):
                a,b=i+t+1250,j+1250
                h=int(ceiling[b,a])
                if h>=roof[b,a] or v[h-42,b,a] not in (key('smooth_basalt'),key('tuff')):continue
                put(i+t,h,j,ore)
                if k==2 and t==0 and h>91:
                    for u in range(1,rng.randint(3,10)):
                        if v[h-42-u,b,a]:break
                        put(i+t,h-u,j,'shroomlight' if u==2 else 'amethyst_block')
    return ceiling,roof
