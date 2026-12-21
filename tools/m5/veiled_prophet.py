"""The Veiled Prophet. Ritual dais at the far end of the Noctharis arena."""
from math import hypot, atan2, cos


def build(put):
    blocks = {}
    jet = "black_concrete"
    cloak = "blackstone"
    hem = "polished_blackstone"
    violet = "purple_concrete"
    dusk = "blue_terracotta"
    gem = "amethyst_block"
    silver = "iron_block"
    bone = "calcite"
    pale = "light_gray_concrete"
    teal = "cyan_concrete"
    aqua = "sea_lantern"

    def pair(x,y,z,m):
        blocks[x,y,z] = blocks[-x,y,z] = m

    def line(m,*nodes):
        for a,b in zip(nodes,nodes[1:]):
            n = max(abs(u-v) for u,v in zip(a,b))
            prev = a
            for k in range(n+1):
                x,y,z,r = (round(u+(v-u)*k/n) for u,v in zip(a,b))
                if r==0:
                    pair(x,prev[1],prev[2],m)
                    pair(x,y,prev[2],m)
                prev = x,y,z
                for dx in range(-r,r+1):
                    for dy in range(-r,r+1):
                        h = min(r,2*r-abs(dx)-abs(dy))
                        for dz in range(-h,h+1):
                            pair(x+dx,y+dy,z+dz,m)

    # Ruined pointed windows. Fins and split mullions are deliberately unequal.
    for x,h in ((34,112),(50,132)):
        line("deepslate_bricks",(x,72,959,3),(x,h-12,959,3),(x,h,959,1))
        for y in (75,96,h-9):
            line(hem,(x,y,959,4),(x,y+1,959,4))
            line(gem,(x,y,954,0),(x,y+1,954,0))
        line(pale,(x,77,955,0),(x,h-4,955,0),(x,h-2,958,0))
    line(hem,(35,94,959,2),(38,104,959,2),(42,108,959,1),
         (47,104,959,2),(50,94,959,2))
    line(hem,(50,105,959,2),(47,114,959,1),(43,119,959,1))
    line(hem,(34,101,959,1),(35,111,959,1),(37,114,959,0))
    line(pale,(42,83,959,0),(42,108,959,0))
    line(hem,(34,71,959,2),(42,86,959,2),(50,72,959,2))
    for y in range(85,104):
        pair(42,y,958,aqua if y%6==0 else gem)

    # Thin annulus and a second fractured orbit with radial silver sunbursts.
    for x in range(36):
        for dy in range(-34,35):
            r = hypot(x,dy)
            phase = cos(16*atan2(dy,x))
            if 26<=r<=29 or (29<r<=34 and phase>0.86) or (30<=r<=31.5 and phase<0.45) or (28<=r<=31 and phase<-.94):
                for z in range(950,953):
                    pair(x,124+dy,z,aqua if 26.6<=r<=28 or phase>.98 else silver)
    line(gem,(30,112,951,1),(33,112,951,1),(34,108,958,1))

    # Drapery sweep. Silver stitching follows the purple inner folds.
    for y in range(69,113):
        width = min(30,21+abs(90-y)//2,36-(y-93))
        for x in range(width+1):
            front = 938+round(2*cos(x*0.8+(y-69)*0.08))+x//6
            for z in range(front,957):
                pair(x,y,z,cloak if z>front+1 else dusk if x%7<4 else hem)
    line(dusk,(13,107,945,6),(25,100,945,7),(32,89,945,7),(35,75,945,6))
    line(violet,(9,110,937,2),(20,99,936,2),(27,88,936,2),(32,72,937,2))
    line(silver,(10,109,934,0),(20,98,933,0),(27,88,933,0),(31,71,934,0))
    line(hem,(13,109,938,3),(8,93,934,2),(5,70,932,3))
    line(gem,(12,108,934,1),(7,92,931,1),(4,70,929,1))
    # Pointed cowl surrounding a recess of absolute darkness.
    for y in range(103,141):
        w = min(17,10+(y-103)//2,1+round((140-y)*1.1))
        for x in range(w+1):
            front = 934+x//6+max(0,y-134)//2
            for z in range(front,948):
                pair(x,y,z,dusk if x>=w-3 else jet)
    line(violet,(3,103,934,2),(14,113,934,2),(14,127,934,2),
         (8,137,935,2),(0,140,939,1))
    line(gem,(4,104,931,0),(12,114,931,0),(12,127,931,0),
         (7,136,932,0),(0,139,937,0))
    line(silver,(0,139,936,0),(0,134,932,0),(3,130,932,0),(0,127,932,0))
    # Pleated veil and beaded drops.
    for x in range(13):
        top = 114+x//3
        for y in range(100+x//2,top+1):
            for z in range(931+x%3,937):
                pair(x,y,z,hem if x%3 else dusk)
        pair(x,top,930,pale)
        pair(x,top,931,pale)
        pair(x,top,932,pale)
        if x%3==0:
            for y in range(97+x//2,100+x//2):
                pair(x,y,931,aqua if y==97+x//2 else silver)
    # Single almond eye and a narrow vertical pupil.
    for x in range(10):
        h = round(3*(1-(x/9)**1.45))
        for k in range(-h,h+1):
            for z in range(931,936):
                pair(x,122+k,z,jet if x==0 and abs(k)<3 else
                     teal if abs(k)==h and x<8 else aqua)

    # Skeletal hands tilt up and inwards, exposing each joint.
    line(hem,(31,85,944,6),(27,80,935,5),(21,80,932,4))
    line(violet,(24,80,932,4),(23,80,932,4))
    line(silver,(22,80,932,4),(21,80,932,4))
    line(pale,(21,80,932,3),(17,82,932,3),(14,85,932,2))
    for i in range(4):
        x = 11+4*i
        y = (91,95,94,91)[i]
        z = 930+i
        line(bone,(x+1,83,z,1),(x,y-4,z,1),(x-2,y,z,1),(x-4,y+1,z,0))
        pair(x,y-4,z-1,silver)
    line(bone,(16,81,928,1),(11,81,928,1),(8,84,928,1),(7,87,928,0))
    # Faceted soul crystal in a lancet reliquary.
    line(silver,(0,74,932,1),(10,87,932,0),(0,100,932,1))
    line(gem,(0,76,932,1),(0,69,932,2))
    for y in range(79,96):
        r = (8-abs(y-87))//2
        for x in range(r+1):
            for z in range(930-r+x,933+r-x):
                pair(x,y,z,aqua if x<2 or x==r else teal)
    for pos,m in blocks.items():
        if pos[1] >= 69:
            put(*pos,m)
