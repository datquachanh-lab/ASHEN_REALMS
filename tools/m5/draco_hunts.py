"""Draconis hunt landmarks. Positive local Z looks into the hunting ground."""
from math import atan2, cos, hypot, pi, sin


def build(put,n,cx,cz,target):
    turn = round(atan2(cx-target[0],target[1]-cz)*2/pi)%4
    basalt = "smooth_basalt"
    ash = "polished_deepslate"
    rock = "blackstone"
    coal = "black_concrete"
    red = "red_concrete"
    rust = "red_terracotta"
    bronze = "waxed_exposed_cut_copper"
    gold = "gold_block"
    heat = "shroomlight"
    fire = "ochre_froglight"
    cold = "sea_lantern"
    ice = "blue_ice"
    frost = "packed_ice"
    pearl = "calcite"
    bone = "bone_block"
    violet = "amethyst_block"
    teal = "waxed_oxidized_cut_copper"
    vox = {}

    def disk(x,y,z,r,m):
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                if i*i+j*j<=r*r+r//2:
                    vox[x+i,y,z+j]=m

    def sweep(m,*nodes):
        for a,b in zip(nodes,nodes[1:]):
            count=max(abs(p-q) for p,q in zip(a,b))
            prev=a
            for k in range(count+1):
                x,y,z,r=(round(p+(q-p)*k/count) for p,q in zip(a,b))
                if r==0:
                    vox[x,prev[1],prev[2]]=vox[x,y,prev[2]]=m
                prev=x,y,z
                for dy in range(-r,r+1):
                    if y+dy>=0:
                        disk(x,y+dy,z,r-abs(dy)//2,m)

    def spire(x,z,r,h,m,trim):
        for y in range(h):
            d=round(r*(1-y/h)**.6)
            disk(x,y,z,d,trim if y%11==3 else m)
            vox[x,y,z+d]=trim
        vox[x,h,z]=trim

    if n==1:
        # Solidified lava spilling from a split caldera.
        for x in range(-22,23):
            for z in range(-22,23):
                r=hypot(x,z)
                if r>22:
                    continue
                angle=atan2(x,z)
                lip=round(39+4*sin(3*angle)+2*cos(7*angle)-9*max(0,cos(angle))**6)
                top=round(31+r*.55) if r<6 else round(lip*((22-r)/16)**1.35)
                channel=abs(sin(3*angle+.4*sin(r*.5)))<.2 and r>=6
                for y in range(top+1):
                    m=rock if y%9<6 else basalt
                    if y>=top-4:
                        if r<6 or channel:
                            m=heat if y>=top-3 else red
                        elif r<8 or abs(sin(3*angle+.4*sin(r*.5)))<.43:
                            m=rust
                    vox[x,y,z]=m
        sweep(heat,(0,31,6,1),(1,24,9,1),(-1,16,13,1),(2,8,17,1),(0,0,22,1))
        for s in (-1,1):
            sweep(rock,(s*13,5,-7,5),(s*12,29,-7,4),(s*17,48,-8,0))
            sweep(red,(s*11,28,-4,1),(s*14,39,-5,0),(s*17,47,-7,0))
            sweep(heat,(s*2,33,-2,2),(s*4,42,-4,1),(s*2,46,-4,0))
        sweep(fire,(0,31,0,2),(0,44,0,1),(-2,51,-1,0))

    elif n==2:
        # Ash basin and the half-submerged remains of an ancient wyrm.
        for r,m in ((24,rock),(22,ash),(18,basalt),(15,coal),(11,ash),(9,coal)):
            disk(0,0,0,r,m)
        for j in range(6):
            z=-15+5*j
            h=29-j*3
            w=11+round(4*sin(j*.8))
            sweep(ash,(0,1,z,3),(0,h,-1+z,2))
            for s in (-1,1):
                sweep(bone,(0,h,z,2),(s*(w-5),h-2,z,1),(s*w,h-10,z,1),
                      (s*(w-1),4,z,1),(s*(w-4),0,z,0))
                sweep(rust,(s*w,2,z,1),(s*(w+2),6,z,0))
        sweep(pearl,(0,9,10,5),(0,7,17,4),(0,5,21,2))
        for s in (-1,1):
            sweep(bone,(s*4,11,12,2),(s*10,15,9,1),(s*13,22,5,0))
            sweep(rock,(s*3,10,15,1),(s*5,11,13,1))
            vox[s*3,10,17]=heat
            for i in range(3):
                sweep(pearl,(s*3,5,16+i*2,1),(s*3,2,16+i*2,0))

    elif n==3:
        # Jagged glacial wall enclosing a blue crystal shrine.
        for x,h in [(-19,29),(-13,47),(-6,57),(0,49),(6,40),(13,53),(19,34)]:
            z=-8+abs(x)//2
            sweep(ice,(x,3,z,4),(x,h-12,z-2,4),(x+2,h,z-3,0))
            sweep(frost,(x-2,0,z+4,1),(x-2,h-10,z+2,1),(x+2,h,z-3,0))
            sweep(cold,(x+1,h//3,z+5,0),(x+1,h-13,z+3,0))
        for s in (-1,1):
            sweep(frost,(s*17,0,7,3),(s*14,19,7,2),(s*8,26,7,1),(0,31,7,1))
            for x in (4,8,12):
                sweep(ice,(s*x,31-x,7,1),(s*x,21-x,7,0))
        sweep(cold,(0,0,10,2),(0,13,10,5),(0,25,10,0))
        sweep(frost,(0,2,12,1),(0,13,15,1),(0,25,10,0))

    elif n==4:
        # Forked lightning trapped between copper conductors.
        spire(0,-4,7,45,ash,bronze)
        for y in (4,28,41):
            disk(0,y,-4,7,teal)
            disk(0,y+1,-4,7,gold)
        for s in (-1,1):
            spire(s*17,1,4,35,rock,teal)
            sweep(bronze,(s*17,28,1,2),(s*19,41,1,1),(s*16,46,1,1))
            sweep(cold,(s*16,47,1,0),(s*9,51,1,0),(s*12,54,0,0),(0,59,-3,0))
        sweep(violet,(0,40,-4,3),(0,50,-4,2),(0,59,-4,3))
        sweep(cold,(-1,42,0,1),(7,55,0,1),(-5,54,0,1),(4,74,0,0))
        sweep(pearl,(4,74,0,0),(-3,67,0,0),(-8,68,0,0),(-12,64,0,0))

    elif n==5:
        # A great phoenix of embers above the fire valley.
        for s in (-1,1):
            spire(s*16,-4,6,26,rock,rust)
            sweep(rust,(s*17,0,6,3),(s*12,11,6,2),(0,17,6,2))
            for i in range(5):
                x=s*(20-i*3)
                h=35+5*i
                sweep(red,(0,26,1,3),(s*(14-i*2),31+i*3,0,2),(x,h,-4,1),
                      (x+s*3,h+5,-5,0))
                sweep(heat,(0,27,4,1),(s*(14-i*2),31+i*3,2,1),(x,h,-3,0))
            sweep(gold,(0,14,4,1),(s*6,9,7,1),(s*4,0,10,0))
        sweep(heat,(0,16,5,2),(0,27,4,4),(0,40,4,2),(4,47,1,0))
        sweep(fire,(0,16,7,1),(0,31,8,2),(0,42,6,0))
        sweep(gold,(0,38,6,1),(0,36,12,0))
        for s in (-1,1):
            vox[s*2,39,6]=coal

    else:
        # Storm summit with a tilted vortex winding around the needle.
        spire(0,0,15,67,basalt,ash)
        for i in range(7):
            a=i*2*pi/7
            spire(round(17*cos(a)),round(17*sin(a)),4,16+i*4,rock,ash)
        for i in range(2):
            path=[]
            for j in range(61):
                a=j*pi/23+i*pi
                r=8+j//5
                y=21+round(j*.8)+round(3*cos(a))
                path.append((round(r*cos(a)),y,round(r*sin(a)),2 if j%9<6 else 1))
            sweep(teal if i else violet,*path)
            sweep(cold,*[(x,y+1,z+r,0) for x,y,z,r in path])
        sweep(cold,(0,50,0,1),(0,69,0,2),(0,77,0,0))
        for s in (-1,1):
            sweep(pearl,(0,68,0,1),(s*10,57,0,0),(s*7,57,0,0),(s*17,44,0,0))

    for (x,y,z),m in vox.items():
        for _ in range(turn):
            x,z=-z,x
        put(cx+x,80+y,cz+z,m)

