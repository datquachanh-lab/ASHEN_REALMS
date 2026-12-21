"""The Bound Thunderer. Northern face of the Drak'Gor fossil."""
from math import sqrt


def build(put):
    bone = "bone_block"
    ivory = "smooth_sandstone"
    tip = "calcite"
    aged = "dripstone_block"
    rust = "brown_terracotta"
    socket = "polished_blackstone"
    red = "red_terracotta"
    scarlet = "red_concrete"
    ochre = "yellow_terracotta"
    flame = "shroomlight"
    glow = "ochre_froglight"
    bronze = "waxed_exposed_cut_copper"
    wood = "dark_oak_wood"
    vox = {}

    def pair(x,y,z,m):
        if y >= 65:
            vox[x,y,z] = vox[-x,y,z] = m

    def sweep(m,*nodes):
        for a,b in zip(nodes,nodes[1:]):
            n = max(abs(u-v) for u,v in zip(a,b))
            last = a
            for i in range(n+1):
                x,y,z,r = (round(u+(v-u)*i/n) for u,v in zip(a,b))
                if r==0:
                    pair(x,last[1],last[2],m)
                    pair(x,y,last[2],m)
                last = x,y,z
                for u in range(-r,r+1):
                    for v in range(-r,r+1):
                        h = min(r,2*r-abs(u)-abs(v))
                        for t in range(-h,h+1):
                            pair(x+u,y+v,z+t,m)

    # Vertebrae and the high hooked ribs rising from the shoulder blades.
    sweep(rust,(0,65,950,10),(0,110,950,9))
    for i in range(6):
        sweep(aged,(0,67+i*5,948,4),(12,68+i*5,949,3),(20,75+i*5,950,2))
    for i in range(3):
        x = 24+10*i
        y = 109+16*i
        sweep(aged,(8,66,954,4),(x-4,74,953,3),(x,85,953,3))
        sweep(ivory,(x,82,953,3),(x+6,94+8*i,954,2),(x+8,y-6,953,2),
              (x+6,y,951,1),(x+2,y+4,950,0))
    sweep(bone,(1,69,937,3),(8,80,940,4),(18,90,945,3),(30,94,947,1))
    # Flared cranial shield with alternating painted quills.
    for i in range(4):
        x = 4+i*7
        y = 156-i*5
        sweep(aged,(x//2,117,950,5),(x,132-i*2,951,4),
              (x+i*3,y-6,950,2),(x+i*3+1,y,949,0))
        sweep(ivory,(x//2,123,945,3),(x,134-i*2,947,3),
              (x+i*3,y-5,949,1),(x+i*3+1,y,949,0))
        sweep(red,(x,133-i*2,944,2),(x+i*2,y-8,946,1))
        sweep(ochre,(x,133-i*2,941,1),(x+i*2,y-9,944,0))

    # Domed cranial vault, narrowing into a massive upper jaw.
    for y in range(97,143):
        w = round(24*sqrt(1-((y-119)/24)**2))
        for x in range(w+1):
            h = round(15*sqrt(max(0,1-(x/(w+1))**2-0.0007*(y-119)**2)))
            for z in range(948-h,949+h):
                pair(x,y,z,ivory if z<=941 else bone if z<=946 else aged)
    sweep(aged,(8,110,941,6),(6,100,938,5),(0,99,937,4))
    sweep(socket,(0,96,936,5),(12,98,938,4),(18,106,941,3))
    sweep(ivory,(0,90,936,3),(11,92,936,3),(18,100,942,3))
    for x in (1,5,9,13):
        sweep(bone,(x,101+x//6,932,1),(x,97+x//6,932,1),(x,95+x//6,932,0))
        sweep(tip,(x+1,91+x//6,932,1),(x+1,94+x//6,932,0))
    sweep(bone,(0,118,934,4),(0,105,932,5),(9,104,934,3))
    sweep(socket,(2,110,928,1),(4,105,927,2))
    sweep(ivory,(1,111,927,0),(1,103,927,1))
    # Hooded sockets with vertical slit pupils and war paint.
    sweep(bone,(19,121,942,4),(17,111,938,4),(13,105,936,2))
    sweep(socket,(7,115,934,4),(15,118,936,5),(20,123,941,2))
    for x in range(6,18):
        y = 114+(x-6)//3
        h = 2 if 8<=x<=15 else 1
        for j in range(-h,h+1):
            for z in range(929,936):
                pair(x,y+j,z,socket if x==11 and abs(j)<2 else
                     glow if abs(j)<h and 8<=x<=14 else flame)
    sweep(bone,(4,119,932,2),(15,125,932,3),(25,130,937,1))
    sweep(red,(4,121,929,1),(15,127,929,2),(23,131,935,0))
    sweep(ochre,(6,120,928,0),(16,125,927,0),(23,129,934,0))
    sweep(red,(17,112,933,1),(15,106,932,1),(16,101,934,0))
    sweep(ochre,(20,114,936,1),(18,108,934,0))
    for y in range(119,142):
        width = min(7,1+(y-119)//2,142-y)
        for x in range(width+1):
            for z in range(930+(y-119)//5,943):
                pair(x,y,z,scarlet if x==width else ochre if x==0 else red)

    # Continuous recurved tusks, chased bronze collars and polished tips.
    sweep(bone,(13,103,936,4),(18,94,933,4),(23,87,931,3),
          (31,86,931,3),(39,92,931,3),(41,103,932,2),
          (38,114,932,2),(32,119,931,1),(28,119,931,0))
    sweep(tip,(39,111,931,1),(37,115,931,1),(32,119,931,1),(28,119,931,0))
    sweep(bronze,(16,98,933,5),(17,96,933,5))
    sweep(ochre,(17,97,928,1),(20,94,928,1))
    sweep(red,(41,100,932,3),(41,102,932,3))

    # Taut lashings to the fire posts; ceremonial pendant below the chin.
    sweep(wood,(49,65,933,3),(49,97,933,2))
    sweep(bronze,(49,88,933,3),(49,90,933,3))
    for y in (81,85):
        sweep(rust,(49,y,933,1),(33,y+8,939,1),(19,y+24,939,1))
    sweep(socket,(49,96,933,3),(49,98,933,4))
    sweep(flame,(49,100,933,3),(48,104,933,1),(49,108,933,0))
    sweep(glow,(49,100,930,1),(48,104,931,0))
    sweep(flame,(52,100,933,1),(53,105,933,0))
    sweep(bronze,(11,91,934,1),(7,84,931,0),(0,81,930,1))
    sweep(ivory,(0,79,931,3),(0,76,931,3),(0,73,931,1))
    sweep(socket,(1,78,928,0),(2,78,928,0))
    sweep(ochre,(0,80,928,0),(0,82,929,0))
    for pos,m in vox.items():
        put(*pos,m)

