"""Khazrund gate. The colossus straddles the sealed furnace doors."""


def build(put):
    vox = {}
    steel = "polished_deepslate"
    dark = "polished_blackstone_bricks"
    iron = "iron_block"
    brass = "waxed_exposed_cut_copper"
    copper = "waxed_cut_copper"
    jade = "waxed_oxidized_cut_copper"
    light = "shroomlight"
    coal = "coal_block"
    gold = "gold_block"

    def box(x, y, z, w, h, d, m, mirror=True):
        for i in range(x, x+w):
            for j in range(y, y+h):
                for k in range(z, z+d):
                    vox[i,j,k] = m
                    if mirror:
                        vox[-i,j,k] = m

    def wheel(x, y, z, r, teeth):
        for u in range(-r-2,r+3):
            for v in range(-r-2,r+3):
                a, b = sorted((abs(u),abs(v)))
                distance = max(b, (a+b)*0.72)
                if distance > r:
                    if not teeth or distance > r+2 or min(a,b-a)>1:
                        continue
                    material = copper
                elif distance <= 2:
                    material = iron
                elif distance <= 4:
                    material = jade
                elif distance >= r-1:
                    material = brass
                else:
                    material = steel if a == 0 or a == b else coal
                box(x+u,y+v,z,1,1,3,material)

    # Recessed double gate between massive heels.
    box(0,60,952,23,39,6,dark)
    for x in range(1,12,3):
        box(x,62,950,2,27,2,"chiseled_polished_blackstone")
    for y in (65,74,83):
        box(1,y,948,12,2,2,brass)
        for x in (2,8):
            box(x,y,947,1,1,1,iron)
    box(0,62,950,1,27,2,light)
    wheel(0,75,944,6,False)
    for y in range(58,65):
        inset = max(0,y-61)
        box(8+inset,y,931+inset,23-2*inset,1,29-inset,dark)
    box(13,65,936,15,25,20,steel)
    box(11,65,931,18,6,22,jade)
    box(11,65,930,18,2,2,brass)
    for x in (12,17,22):
        box(x,67,930,4,3,2,steel)
    box(14,71,934,11,15,3,brass)
    box(16,72,933,7,13,3,jade)
    wheel(20,82,930,6,False)

    # Broad stepped cuirass with a bright crucible.
    for y in range(86,120):
        width = min(28,19+(y-86)//2,26+119-y)
        box(0,y,935,width,1,24,dark)
        box(width-5,y,933,6,1,4,jade)
    for y in (87,91):
        box(0,y,932,23,2,4,brass)
        for x in range(3,23,5):
            box(x,y,931,1,1,1,iron)
    for i in range(12):
        box(10+i,95+i,932,3,5,4,steel)
        box(10+i,96+i,931,2,2,1,brass)
    wheel(0,99,930,10,True)
    for x in range(7):
        for y in range(-6,7):
            distance = max(x, abs(y), (x+abs(y))*0.72)
            if distance <= 6:
                box(x,99+y,929,1,1,3,
                    "ochre_froglight" if distance <= 2 else light if distance<=4 else "orange_concrete")
    # Shoulder gears, paired piston shafts and gauntlets.
    box(22,106,938,18,13,18,steel)
    box(24,117,936,16,5,20,jade)
    box(26,122,937,12,2,16,brass)
    wheel(32,113,935,9,True)
    for x in (30,37):
        box(x,88,940,4,20,8,iron)
        for y in (91,101):
            box(x-1,y,939,6,3,10,brass)
    box(28,79,931,15,13,19,dark)
    box(27,88,930,17,4,20,jade)
    box(27,87,929,17,2,5,brass)
    for x in (28,32,36,40):
        box(x,79,928,3,8,5,steel)
        box(x,83,927,3,2,1,iron)
    box(26,82,927,4,5,8,jade)

    # One long-handled forge hammer. A chamfered poll balances the striking face.
    box(33,64,930,5,60,5,"stripped_dark_oak_wood",False)
    for y in (66,75,93,100,107,114,120):
        box(32,y,929,7,2,7,copper,False)
    for x in range(19,56):
        inset = max(0,24-x,x-51)
        box(x,122+inset,925+inset,1,17-2*inset,10-inset,steel,False)
    for x in (24,46):
        box(x,121,924,4,19,12,iron,False)
        box(x+1,122,923,2,17,1,brass,False)
    box(30,122,924,14,17,2,jade,False)
    for i in range(6):
        box(36-i,125+i,923,2,1,1,light,False)
        box(36+i,125+i,923,2,1,1,light,False)
        box(36-i,135-i,923,2,1,1,light,False)
        box(36+i,135-i,923,2,1,1,light,False)

    # Angular helm and stepped diadem.
    box(0,116,933,15,22,22,steel)
    box(0,121,931,13,11,4,coal)
    box(12,119,930,5,17,17,jade)
    box(13,118,929,3,17,2,brass)
    box(0,133,929,17,6,22,jade)
    box(0,135,928,17,2,2,brass)
    for x in (0,6,12):
        h = 14-x//2
        for i in range(h):
            w = min(2,(h-i)//2)
            box(x-w,139+i,930+i//4,w*2+1,1,8,copper)
            if i < h-3:
                box(x,139+i,929+i//4,1,1,1,light)
    for x in range(3,12):
        y = 125+(x-3)//4
        box(x,y,930,1,2,2,light)
        box(x,y+2,928,1,3,4,brass)
    box(0,121,926,3,10,6,iron)
    box(0,120,925,4,3,5,brass)
    # Interlocking square beard plates, descending to the crucible.
    for x,y in ((0,108),(5,111),(10,114)):
        for j in range(y,121):
            offset = ((j-y)//2)%2
            box(x-2,j,928,5,1,7,dark)
            box(x-2+offset,j,927,4,1,2,brass if offset else copper)
        box(x-2,y,926,5,2,4,jade)
        box(x,y,925,1,2,1,gold)
    for i in range(4):
        box(2+3*i,119-i,925,3,3,4,iron)
    for pos, block in vox.items():
        put(*pos, block)

