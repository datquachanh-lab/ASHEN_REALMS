"""Build the Nexus and the Council as two independent Java 1.21.4 region sets."""
import sys,math,struct,json,subprocess,hashlib
from pathlib import Path
import numpy as np
import schematic,anvil as av
from portal_check import sites,HUB,END
from heritage_zip import encode
from math import cos,sin,pi,hypot,atan2
G='gold_block'
L='sea_lantern'
A='ochre_froglight'
S='stone_bricks'
Q='smooth_quartz'
D='polished_blackstone_bricks'
T='waxed_oxidized_cut_copper'
C='waxed_cut_copper'
R=160
def altars(final):
    return [(x,-12) for x in range(-9,10,6)] if final else [(x,-24) for x in range(-15,16,6)]+[(x,-32) for x in range(-18,19,6)]
def landscape(final):
    v=np.zeros((118,R*2,R*2),dtype='u1')
    ids={'air':0,'stone':1,'water':2}
    def key(m):return ids.setdefault(m,len(ids))
    def put(x,y,z,m):
        assert 42<=y<160 and -R<=x<R and -R<=z<R,(x,y,z,m)
        v[y-42,z+R,x+R]=key(m)
    def disc(a,y,b,r,m):
        for x in range(-r,r+1):
            for z in range(-r,r+1):
                if x*x+z*z<=r*r:put(a+x,y,b+z,m)
    # Island, vaulted stone buttresses and a continuous double-height coping.
    z,x=np.ogrid[-R:R,-R:R]
    dist=np.maximum(np.maximum(abs(x),abs(z)),(abs(x)+abs(z))*.65)
    r=np.hypot(x,z);ang=np.arctan2(z,x)
    v[:5]=1
    v[5:13]=2
    for y in range(55,99):
        a=v[y-42]
        a[dist<=80-(98-y)*.49+3*np.cos(16*ang)]=key('calcite' if final else 'tuff')
        a[(dist<=85)&((abs(x)%14<4)|(abs(z)%14<4))]=key(Q if final else D)
    surface=v[57]
    inside=dist<=85
    surface[inside]=key('quartz_block' if final else 'polished_andesite')
    surface[inside&((abs(x)%9==0)|(abs(z)%9==0))]=key('polished_diorite' if final else S)
    surface[inside&((abs(x)<6)|(abs(z)<6)|(abs(z-44)<4))]=key('calcite' if final else S)
    for rad,mat in [(14,G),(16,T),(21,'lapis_block'),(75,G),(81,C)]:
        surface[(abs(r-rad)<.55)&inside]=key(mat)
    surface[(abs(r-9-4*np.cos(8*ang))<.72)]=key(G)
    surface[(r<5)&(np.minimum(abs(x),abs(z))<=.27*(6-r))]=key(L)
    for y in (100,101,102):
        v[y-42][(dist>82)&inside]=key(G if y==102 else Q if final else D)
    # Radiant satellite spires along the skyline, well clear of all paths.
    for i in range(32):
        theta=2*pi*i/32
        a,b=round(115*cos(theta)),round(115*sin(theta))
        h=120+int(16*math.cos(5*theta))+i%3*5
        for y in range(55,h+1):
            w=max(1,6-int((y-55)/(h-55)*5))
            if y in (h-13,h-12,h-4):w+=2
            disc(a,y,b,w,G if y in (h-13,h-4) else L if y>=h-3 else Q if final else D)
        for y in range(h+1,h+11):put(a,y,b,A if y==h+10 else G)
    if final:
        import eternal_crown
        eternal_crown.build(put)
        import nexus_garden
        nexus_garden.build(put)
    else:
        import nexus_market,nexus_arch
        nexus_market.build(put)
        nexus_arch.build(put)
        import nexus_walls,nexus_fountain
        nexus_walls.build(put)
        nexus_fountain.build(put)
        for n,digit in enumerate(nexus_arch.DIGITS):
            a=(n-3)*12
            for i in range(-3,4):
                for j in range(34,43):
                    put(a+i,99,j,C if abs(i)==3 or j in (34,42) else D)
            for u,row in enumerate(digit):
                for k,bit in enumerate(row):
                    if bit=='1':put(a+1-k,99,40-u,A)
            for i in (-2,2):
                for j in range(43,49):put(a+i,99,j,G if j%2 else T)
        # The first portal is on the right when facing south from spawn.
        for i in range(36):
            j=18+round(i*13/35)
            for u in (-1,0,1):put(-i,99,j+u,'lapis_block' if u else G)
        for i in (7,17,27):
            for u in range(3):
                for side in (-1,1):put(-i+u,99,18+round(i*13/35)+side*u,A)
        for u in range(-2,3):
            for j in range(31,34):put(-36+u,99,j,G if abs(u)==2 else 'lapis_block')
    if final:
        for i in range(-5,6):
            for k in range(3):
                put(i,99,21-abs(i)+k,'emerald_block' if k==1 else 'lapis_block')
    # Separate terminal doors, never use a Nether portal or trigger block.
    j=24 if final else -50
    for s in (-1,1):
        for y in range(100,140):
            w=3 if y<104 or 120<=y<124 else 2 if y<131 else 1 if y<136 else 0
            disc(10*s,y,j,w,G if y in (103,121,123,130,135) else Q if final else D)
            put(10*s,y,j+(-w if final else w),L if y<121 else G)
        for t in range(11):
            y=121+round(9*math.sqrt(1-(t/10)**2))
            for h in range(-2,4):
                for k in range(-2,3):put(t*s,y+h,j+k,G if h in (-2,3) else T if final else C)
    for i in range(-6,7):
        for k in range(-9,10):
            u=abs(i)*1.5+abs(k)
            if 7<=u<=9 or u<=4:put(i,130+k,j+(-3 if final else 3),L if u<=4 else G)
    # Crest colours, floor inlays and a lantern per council desk.
    colours=['gold_block','emerald_block','red_wool','amethyst_block','waxed_cut_copper','obsidian','lapis_block']
    for a,b in altars(final):
        accent=colours[(a+18)//6]
        for u in range(-2,3):
            for k in range(-1,2):put(a+u,99,b+k,accent if not k else G)
        side=2 if a>=0 else -2
        for h in range(100,103):put(a+side,h,b-1,accent if h==101 else G)
        for i in (-1,1):put(a+i,100,b-1,Q if final else D)
        put(a,100,b-1,accent)
        put(a,101,b-1,G)
        put(a,100,b,'lectern[facing=south,has_book=false,powered=false]')
    if not final:
        # Chronometer hovering over spawn, with an open sightline to the seven doors.
        for h in range(-12,13):
            radius=round(abs(h)*.65)+1
            for i in range(-10,11):
                for k in range(-10,11):
                    t=hypot(i,k)
                    if abs(h)>=11 and t<10:put(i,128+h,k,G if abs(h)==12 else D)
                    elif abs(t-radius)<.56:put(i,128+h,k,'light_blue_stained_glass')
                    elif t<radius and (h< -5 or h>0 and h<8 or t<1):put(i,128+h,k,A)
            for i,k in [(8,0),(-8,0),(0,8),(0,-8)]:put(i,128+h,k,G if h%4 else L)
    for world,dest,(a,h,b),radius in sites(7,True,(95,66,175)):
        if world!=(END if final else HUB):continue
        for i in range(a-radius,a+radius+1):
            for k in range(b-radius,b+radius+1):
                assert not v[58:63,k+R,i+R].any(),(world,i,k)
                put(i,99,k,G)
    put(0,99,0,G)
    if not final:put(0,99,38,G)
    assert len(ids)<128
    return v,list(ids)


def export(path,final):
    v,pal=landscape(final)
    path.mkdir()
    (path/'palette.json').write_text(json.dumps(pal,indent=2))
    with (path/'south.bin').open('xb') as f:
        f.write(struct.pack('>6i',-R,42,-R,R*2,118,R*2))
        v.astype('>u2').tofile(f)
    encode(0,v,pal)
    av.x=av.z=-R
    av.w=R*2
    region=path/'region'
    region.mkdir()
    for rx in (-1,0):
        for rz in (-1,0):
            raw=bytearray(8192)
            for x in range(rx*10,rx*10+10):
                for z in range(rz*10,rz*10+10):
                    payload=av.chunk(x,z)
                    n=(len(payload)+4100)//4096
                    struct.pack_into('>I',raw,4*(x%32+z%32*32),len(raw)//4096*256+n)
                    raw.extend(struct.pack('>IB',len(payload)+1,2)+payload+bytes(4096*n-5-len(payload)))
            (region/f'r.{rx}.{rz}.mca').write_bytes(raw)
    print(path,len(pal))
if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir()
    for name in (HUB,END):export(out/name,name==END)
