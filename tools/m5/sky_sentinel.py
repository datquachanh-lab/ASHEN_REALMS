"""The Astrolabe Knight of the seventh firmament, facing north."""
from math import sin, cos, pi


def build(put):
    vox = {}
    pearl = "smooth_quartz"
    silver = "iron_block"
    shade = "light_gray_concrete"
    gold = "gold_block"
    brass = "waxed_exposed_cut_copper"
    light = "sea_lantern"
    sun = "ochre_froglight"
    blue = "blue_concrete"
    teal = "cyan_concrete"
    deep = "dark_prismarine"
    midnight = "black_concrete"

    def pair(x,y,z,m):
        if y>=108:
            vox[x,y,z] = vox[-x,y,z] = m

    def beam(m,*path):
        for a,b in zip(path,path[1:]):
            n=max(abs(p-q) for p,q in zip(a,b))
            prev=a
            for k in range(n+1):
                x,y,z,r=(round(p+(q-p)*k/n) for p,q in zip(a,b))
                if not r:
                    pair(x,prev[1],prev[2],m)
                    pair(x,y,prev[2],m)
                prev=x,y,z
                for i in range(-r,r+1):
                    for j in range(-r,r+1):
                        d=min(r,2*r-abs(i)-abs(j))
                        for t in range(-d,d+1):
                            pair(x+i,y+j,z+t,m)

    # Astronomical orbits before and behind the wings. The ascending and
    # descending nodes carry bright star-cut jewels instead of a head halo.
    for j in range(2):
        path=[]
        for k in range(65):
            a=pi*k/32
            x=round(42+26*cos(a))
            y=round(133+11*sin(a)+(1-2*j)*8*cos(a))
            z=round(1011+5*sin(a)) if j else round(991+3*sin(a))
            if not path or path[-1][:3]!=(x,y,z):
                path.append((x,y,z,0))
        beam(gold,*path)
        for x,y,z,r in path[::16]:
            beam(sun,(x,y-2,z,0),(x,y,z,1),(x,y+2,z,0))
    # Eight blades per wing. Stepped taper and open slots separate the rays.
    beam(deep,(10,128,1007,5),(22,135,1007,4),(31,143,1006,2))
    beam(brass,(12,130,1002,2),(24,138,1003,2),(32,145,1004,1))
    for i,(x,y) in enumerate([(38,158),(55,158),(68,156),(74,147),
                              (72,133),(66,119),(54,111),(40,109)]):
        u=23+min(i,7-i)*2
        v=142-2*i
        a=round((u+x)/2)
        b=round((v+y)/2)+2
        z=1002-i
        beam(silver,(17,132,1005,2),(u,v,z,2),(a,b,z,2),(x,y,z,0))
        beam(pearl,(u,v,z-2,1),(a,b,z-2,1),(x,y,z,0))
        beam(light if i%2==0 else sun,(u,v,z-3,0),(a,b,z-3,0),(x,y,z-1,0))
        beam(gold,(u,v-2,z-2,0),(a,b-2,z-2,0))
    beam(gold,(16,129,997,2),(26,133,993,2),(32,142,993,1),(33,149,994,0))
    beam(teal,(21,127,995,1),(26,132,990,1),(31,139,991,0))
    for x,y in ((26,133),(32,142)):
        beam(sun,(x,y-2,990,0),(x,y,990,1),(x,y+2,990,0))

    # Cuirass, segmented skirt and the pauldrons supporting the wing mechanism.
    beam(deep,(0,109,1002,11),(0,123,1001,10),(0,132,1002,9))
    beam(blue,(11,109,1003,5),(15,123,1005,4),(12,133,1005,4))
    for i in range(3):
        y=109+i*5
        beam(silver,(1,y,993,2),(12,y+3,995,2))
        beam(gold,(1,y-1,991,0),(12,y+2,993,0))
    beam(pearl,(0,120,993,3),(10,126,995,4),(15,131,998,4))
    beam(gold,(0,123,989,1),(10,129,991,1),(16,133,993,1))
    beam(teal,(0,125,990,1),(9,131,992,1),(15,135,995,1))
    beam(silver,(12,131,998,4),(19,132,998,4),(25,129,998,2))
    beam(pearl,(11,134,997,2),(18,135,997,2),(26,132,997,1))
    beam(gold,(13,130,994,1),(19,131,993,1),(26,129,995,0))
    # Arms bend inward to hold the hilt of the dawn sword.
    beam(deep,(19,128,999,4),(20,115,998,4),(7,119,992,3))
    beam(silver,(19,125,997,3),(21,115,996,3),(7,118,990,2))
    beam(pearl,(19,116,992,1),(9,119,988,1))
    for i in range(3):
        beam(brass,(9+3*i,115-i,991+i,1),(10+3*i,121-i,990+i,1))
    for x in (3,5,7):
        beam(silver,(x,116,989,1),(x,121,989,1))
        pair(x,120,987,pearl)

    # Sun helm with a T visor, sweeping wing crests and a high golden comb.
    beam(deep,(0,134,1000,5),(0,143,1000,6))
    beam(pearl,(0,142,998,6),(0,146,999,4))
    beam(silver,(5,134,995,2),(8,143,996,2),(14,151,1000,1),(19,154,1002,0))
    beam(gold,(6,134,993,1),(9,144,994,1),(16,152,1000,0))
    beam(midnight,(0,133,992,1),(0,141,992,1),(6,143,993,1))
    beam(light,(1,141,990,0),(6,143,991,0))
    beam(pearl,(3,133,992,1),(5,139,992,1))
    beam(gold,(0,142,990,1),(0,149,993,2),(0,158,1001,0))
    beam(sun,(0,145,989,0),(0,151,992,0),(0,157,1000,0))
    beam(gold,(1,144,990,0),(8,146,993,0),(14,152,998,0))

    # A faceted eight-point star, then the downward-pointing blade.
    beam(gold,(0,114,989,1),(0,125,989,1))
    beam(gold,(0,115,988,1),(9,112,989,1),(13,114,990,0))
    beam(pearl,(0,108,988,1),(0,114,988,2))
    beam(light,(0,108,986,0),(0,114,986,0))
    for x in range(9):
        for y in range(-8,9):
            u,v=sorted((x,abs(y)))
            if 3*u+v<=8 or (v-u<=1 and v<=4):
                for z in range(985,991):
                    pair(x,126+y,z,light if u+v<=3 else sun if u==0 else gold)
    for pos,m in vox.items():
        put(*pos,m)

