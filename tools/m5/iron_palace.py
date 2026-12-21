"""Ironhearth's Hall of Measures. The forge wheel faces south."""
from math import atan2, cos, hypot


def build(put):
    stone = "deepslate_bricks"
    edge = "polished_blackstone_bricks"
    dark = "deepslate_tiles"
    bronze = "waxed_exposed_cut_copper"
    copper = "waxed_cut_copper"
    teal = "waxed_oxidized_cut_copper"
    gold = "gold_block"
    heat = "shroomlight"
    fire = "ochre_froglight"
    iron = "iron_block"
    vox = {}

    def box(a,b,y0,y1,z0,z1,m):
        for x in range(a,b+1):
            for y in range(y0,y1+1):
                for z in range(z0,z1+1):
                    vox[x,y,z] = vox[-x,y,z] = m

    # Hollow stepped campaniles. Only the two piers occupy the street level.
    for y in range(61,146):
        r = (10 if y<=72 else 11 if y<80 else 13 if y<88 else
             12 if y<117 else 14 if y<123 else 10 if y<136 else 9-(y-136)//2)
        band = y in (63,72,79,87,101,116,122,135,145)
        mat = bronze if band else teal if y>=136 or 117<=y<122 else stone
        for i in range(-r,r+1):
            d = r+2-max(0,abs(i)-r+3)
            if band or y in (61,80,117,123,136) or abs(i)>=r-1:
                box(38+i,38+i,y,y,-94-d,-94+d,mat)
            else:
                for side in (-1,1):
                    z = -94+side*d
                    box(38+i,38+i,y,y,z-1,z+1,mat)
            if abs(i) in (r-2,r-1):
                box(38+i,38+i,y,y,-94+d,-92+d,gold if band else copper)
            elif band:
                box(38+i,38+i,y,y,-93+d,-93+d,gold if i%4==0 else bronze)

    # Glowing furnace slits, folded copper pilasters and chevrons.
    for y0,y1,w,z in [(65,71,6,-79),(81,115,9,-76),(124,134,6,-79)]:
        for i in range(-w,w+1):
            x = 38+i
            box(x,x,y0,y1,z-5,z-2,dark)
            if i%4==0:
                box(x,x,y0+1,y1-1,z-1,z-1,heat)
            if abs(i)==w:
                box(x,x,y0,y1,z-2,z,teal)
                box(x,x,y0,y1,z+1,z+1,gold)
            if y1-y0>12:
                for y in (83,108):
                    h = y+abs(i)//2
                    box(x,x,h,h+2,z-1,z+1,teal)
                    box(x,x,h,h,z+2,z+2,gold)
    for i in (-1,1):
        x=38+12*i
        box(x-2,x+2,115,132,-97,-91,edge)
        box(x-1,x+1,129,136,-96,-92,copper)
        box(x,x,131,135,-91,-90,fire)
        box(x,x,137,139,-95,-93,gold)

    def anvil(cx,y,z,surface):
        # Overhung heel, narrow waist and a long horn pointing outwards.
        for j,(a,b) in enumerate([(-6,6),(-5,5),(-3,3),(-3,3),(-4,4),
                                  (-5,6),(-8,8),(-8,10),(-8,12),(-8,13)]):
            box(cx+a,cx+b,y+j,y+j,z-6,z,surface if j!=9 else iron)
            if j in (1,5):
                box(cx+a,cx+b,y+j,y+j,z+1,z+1,gold)
        box(cx-1,cx+1,y+2,y+5,z+1,z+1,copper)

    box(34,42,146,147,-99,-89,teal)
    anvil(38,148,-91,edge)
    box(28,48,90,106,-80,-75,teal)
    box(28,48,90,91,-74,-72,bronze)
    anvil(38,92,-70,edge)

    # Deep faceted barrel vault with repeated lit coffers.
    for x in range(31):
        low = max(74,94-max(0,x-6))
        box(x,x,low,102,-105,-85,stone)
        for z in (-105,-97,-89,-83):
            box(x,x,low-1,low+1,z,z+2,bronze)
            box(x,x,low-1,low-1,z+1,z+1,fire if x%5==0 else gold)
        box(x,x,low,low+3,-84,-81,teal)
        box(x,x,low+3,low+4,-82,-80,gold)
        box(x,x,low+5,102,-84,-83,edge)
        box(x,x,101,103,-104,-82,bronze)
        if x%4==0:
            box(x,x,100,101,-81,-81,iron)
    for i in range(12):
        x = 19+i
        box(x,x,101+i,105+i,-101,-89,teal)
        box(x,x,102+i,103+i,-88,-88,gold)

    # Sixteen forged teeth with eight open spokes and a backlit axle.
    for x in range(24):
        for j in range(-23,24):
            r = hypot(x,j)
            theta = atan2(j,x)
            y = 122+j
            if r>23 or (r>19 and cos(16*theta)<0):
                continue
            if 8<r<15 and cos(8*theta)<0.45:
                continue
            box(x,x,y,y,-97,-81,edge)
            box(x,x,y,y,-80,-78,bronze if r<19 else copper)
            if r>=19:
                box(x,x,y,y,-77,-77,gold if r>21.7 else teal)
            elif r>=15:
                box(x,x,y,y,-77,-76,fire if 16<=r<17.5 else gold)
            elif r>8:
                box(x,x,y,y,-77,-77,heat if cos(8*theta)>.93 else teal)
            else:
                m = gold if r>=7 else dark if r>=6 else heat if x+abs(j)>4 else fire
                box(x,x,y,y,-77,-73,m)
    for pos,m in vox.items():
        put(*pos,m)
