"""Noctharis north belfry. Both dials read ten past ten."""
from math import hypot, sin, cos, pi


def build(put, protected):
    vox = {}
    stone = "deepslate_bricks"
    edge = "polished_blackstone_bricks"
    shadow = "black_concrete"
    rib = "polished_deepslate"
    gold = "gold_block"
    brass = "waxed_exposed_cut_copper"
    teal = "waxed_oxidized_cut_copper"
    purple = "purple_concrete"
    roof = "blue_terracotta"
    pearl = "smooth_quartz"
    light = "sea_lantern"
    lamp = "ochre_froglight"
    jewel = "amethyst_block"

    def pair(x,y,z,m):
        vox[x,y,z] = vox[-x,y,z] = m

    def box(a,b,lo,hi,back,front,m):
        for x in range(a,b+1):
            for y in range(lo,hi+1):
                for z in range(back,front+1):
                    pair(x,y,z,m)

    def pendant(x,y,z,n):
        box(x,x,y-n,y,z,z,brass)
        box(x-1,x+1,y-n-1,y-n-1,z-1,z+1,gold)
        box(x,x,y-n-3,y-n-2,z,z,light)
        pair(x,y-n-4,z,gold)

    # The two deep piers and the ribs of the central ogive.
    box(15,23,69,98,-97,-77,stone)
    for y in (70,80,94):
        box(14,24,y,y+1,-98,-76,edge)
        box(14,24,y+1,y+1,-76,-76,brass)
    for x in (16,22):
        box(x,x,70,94,-76,-75,rib)
        box(x,x,82,94,-74,-74,gold)
    for x in range(15):
        base = 96-x
        box(x,x,base,101,-96,-78,stone)
        for z in (-97,-89,-80,-77):
            box(x,x,base,base+2,z,z+1,edge)
            box(x,x,base+1,base+1,z+1,z+1,gold)
            if x%4==0:
                pair(x,base,z,lamp)
    for x in (0,7):
        pendant(x,96-x,-77,5 if x==0 else 3)

    # Lantern windows. Luminous backing gives the actual glass a coloured edge.
    def window(x,y,z,h,w):
        for i in range(-w,w+1):
            top = y+h-abs(i)*2
            u=x+i
            box(u,u,y,top,z-1,z-1,light if i%2 else lamp)
            box(u,u,y,top,z,z,"purple_stained_glass" if i%2 else "cyan_stained_glass")
            box(u,u,top+1,top+2,z,z+1,brass)
        box(x,x,y,y+h,z+1,z+1,jewel)

    window(19,82,-76,10,2)
    box(0,15,99,133,-98,-76,stone)
    for y in (98,101,130,133):
        box(0,16,y,y+1,-99,-75,edge)
        box(0,16,y+1,y+1,-75,-74,brass)
    for x in (14,16):
        box(x,x,98,134,-98,-75,rib)
        box(x,x,102,130,-74,-74,brass)
    for x in (7,11):
        window(x,130,-74,6,1)

    # Two open-sided bell cages. The bells are stepped brass shells with clappers.
    for x in (15,25):
        box(x,x,95,118,-94,-80,stone)
        box(x,x,96,118,-79,-78,brass)
    box(14,26,96,98,-96,-75,edge)
    box(14,26,116,118,-96,-75,edge)
    box(14,26,117,117,-75,-74,gold)
    box(20,20,101,116,-87,-85,brass)
    box(19,21,100,101,-87,-85,lamp)
    for y in range(103,114):
        r = 4 if y<=104 else 3 if y<=107 else 2 if y<=112 else 1
        box(20-r,20+r,y,y,-86-r,-86+r,gold if y in (104,110) else brass)
    for x in (17,23):
        pendant(x,116,-76,4)
    for x in (16,24):
        pendant(x,96,-76,5)

    def spire(cx,base,radius,height):
        for j in range(height):
            r = round(radius*(1-j/height)**1.65)
            for i in range(-r,r+1):
                d = r-max(0,abs(i)-r*2//3)
                for z in range(-d,d+1):
                    m = edge if j%5==0 else roof if abs(i)%4 else purple
                    if abs(i)==r or (abs(z)==d and abs(i)==r*2//3):
                        m = brass
                    pair(cx+i,base+j,-86+z,m)
        box(cx,cx,base+height,base+height+2,-86,-86,gold)
        pair(cx,base+height+1,-86,light)

    spire(20,119,6,18)
    spire(0,134,15,23)
    # Reverse dial is mirrored in world coordinates to retain the same time.
    for face,sign in ((-75,1),(-99,-1)):
        for x in range(-14,15):
            for dy in range(-14,15):
                r = hypot(x,dy)
                if r>14:
                    continue
                m = (gold if r>13 else brass if r>12 else lamp if r>11
                     else shadow if r>10 else pearl)
                for depth in range(3):
                    vox[x,116+dy,face+depth*sign] = m
        for k in range(12):
            a = pi*k/6
            for r in range(8 if k%3==0 else 9,12):
                x,y = round(sin(a)*r),116+round(cos(a)*r)
                vox[x,y,face+3*sign] = gold if k%3 else lamp
        for angle,length in ((-55,7),(60,10)):
            a = angle*pi/180
            for step in range(length*3+1):
                x=round(sign*step*sin(a)/3)
                y=116+round(step*cos(a)/3)
                for j in (-1,0,1):
                    vox[x,y+j,face+3*sign] = teal if j==0 else "dark_prismarine"
                vox[x,y,face+4*sign] = teal
        for x in range(-1,2):
            for dy in range(-1,2):
                vox[x,116+dy,face+4*sign] = light if x==dy==0 else gold

    for (x,y,z),m in vox.items():
        if 70<=y<=81 and protected(x,z):
            continue
        put(x,y,z,m)

