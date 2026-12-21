"""Ironhearth hunt landmarks. Local heights are measured from the standing plane."""
from math import atan2, cos, hypot, sin, tau
from random import Random

IRON = 'polished_blackstone_bricks'
SLATE = 'deepslate_tiles'
EDGE = 'polished_andesite'
BRASS = 'waxed_cut_copper'
PATINA = 'waxed_weathered_copper'
GOLD = 'gold_block'
LAMP = 'ochre_froglight'
ICE = 'sea_lantern'
HEAT = 'shroomlight'


def build(put, index, x, z):
    blocks = {}
    rng = Random(3377 + index)

    def dot(a, h, b, m, turn=0):
        for _ in range(turn):
            a,b = -b,a
        blocks[a,h,b] = m

    def box(a,h,b,u,y,v,m,turn=0):
        for j in range(h,y+1):
            for i in range(a,u+1):
                for k in range(b,v+1):
                    dot(i,j,k,m,turn)

    def drum(a,h,b,r,m,inside=0):
        for i in range(-r,r+1):
            for k in range(-r,r+1):
                d = max(abs(i),abs(k),(abs(i)+abs(k))*.7)
                if inside <= d <= r:
                    dot(a+i,h,b+k,m)

    def gear(a,h,b,r,t=0,light=LAMP):
        # A continuous rim, eight spokes, twelve broad teeth and a capped hub.
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                d = hypot(i,j)
                angle = atan2(i,j)
                hub = d <= r*.29
                rim = r*.64 <= d <= r-.12*r
                tooth = r*.8 <= d <= r+.25 and cos(12*angle)>.08
                spoke = d<r*.75 and abs(sin(4*angle))*d < 3.6
                if rim or tooth or spoke or hub:
                    thick = 3 if hub else 2 if rim or tooth else 1
                    for k in range(-thick,thick+1):
                        mat = BRASS if rim or tooth else IRON
                        if abs(k)==thick:
                            if hub:
                                mat = light if d<=r*.14 else GOLD
                            elif rim:
                                mat = GOLD if d<r*.72 else BRASS
                            elif spoke or tooth:
                                mat = EDGE
                        dot(a+i,h+j,b+k,mat,t)

    def stack(a,b,top,r):
        for j in range(top+1):
            lip = j in (0,1,top,top-3) or j%10==3
            drum(a,j,b,r+lip,BRASS if lip else HEAT if j>=top-2 else IRON)
            if not lip and j<top-3:
                for t in range(4):
                    u,v = [(r,0),(0,r),(-r,0),(0,-r)][t]
                    dot(a+u,j,b+v,LAMP if j%10 in (6,7) else SLATE)

    if index == 1:
        # Thermal bore. Four elbows feed a necked furnace with an open crown.
        for j in range(37):
            r = 11 if j<4 else 9 if j<16 else max(5,9-(j-16)//2)
            collar = j in (2,3,15,16,24,25,32,35,36)
            drum(0,j,0,r+collar,BRASS if collar else IRON)
            if 5<=j<=13 or 26<=j<=31:
                for t in range(4):
                    width = min(4,j-4,14-j) if j<15 else 2
                    for i in range(-width,width+1):
                        dot(i,j,r,SLATE if i%2 else HEAT,t)
        for t in range(4):
            box(-2,0,12,2,19,15,PATINA,t)
            box(-2,18,6,2,21,15,PATINA,t)
            for j in (1,6,16,20):
                box(-3,j,11,3,j+1,16,BRASS,t)
            box(-1,37,4,1,41,5,IRON,t)
            box(-1,42,4,1,42,5,GOLD,t)
        drum(0,37,0,4,HEAT)
        for i,k,h in [(-11,-11,46),(11,-11,32),(11,11,40),(-11,11,27)]:
            stack(i,k,h,2)

    elif index == 2:
        # Crystal extraction cradle with four canted satellites and brass jaws.
        for j in range(11):
            drum(0,j,0,12-j//3,BRASS if j in (2,8,10) else SLATE)
        for t in range(4):
            for j in range(21):
                a = min(12,8+j//2) - max(0,j-16)
                box(a-1,j,-2,a+1,j,2,EDGE if j in (3,12,13) else IRON,t)
                box(a+2,j,-1,a+2,j,1,ICE if j in (5,6,17) else PATINA,t)
        for u,v,top in [(1,1,33),(-1,1,24),(1,-1,28),(-1,-1,38),(0,0,48)]:
            big = u==0
            for j in range(9,top+1):
                s = 4+(min(j,top-4)-9)//4
                r = min(6 if big else 3,(top-j)//2)
                for i in range(-r,r+1):
                    for k in range(-r,r+1):
                        d = abs(i)+abs(k)
                        if d>r: continue
                        m = 'amethyst_block' if i*k>=0 else 'purple_stained_glass'
                        if i*k==0:
                            m = ICE if j%9<3 or r<=1 else 'light_blue_stained_glass'
                        dot(u*s+i,j,v*s+k,m)

    elif index == 3:
        # Cross-shaft gear train carried by two bolted bearing blocks.
        for t in (0,2):
            for j in range(27):
                w = max(2,8-j//3)
                box(-w,j,6,w,j,10,BRASS if j in (2,14,24) else IRON,t)
            box(-2,23,0,2,27,13,EDGE,t)
            gear(0,25,13,8,t,ICE)
            for s in (-1,1):
                box(s*10-1,0,5,s*10+1,12,9,SLATE,t)
                gear(s*7,11,7,9,t)
        gear(0,26,0,16)
        for t in (1,3):
            box(-1,0,12,1,9,14,IRON,t)
            gear(0,10,13,8,t,ICE)

    elif index == 4:
        # Slag foundry. A hot crucible hangs between two gantry towers.
        for t in (0,2):
            for j in range(35):
                w = 4 if j<5 or j in (12,28,33) else 3
                box(-w,j,12-w,w,j,12+w,BRASS if w==4 else SLATE,t)
                dot(0,j,12+w,HEAT if j%8 in (1,2,3) else EDGE,t)
            box(-2,29,0,2,32,12,IRON,t)
            box(-1,33,0,1,33,12,BRASS,t)
            for a in (-2,2):
                box(a,16,7,a,29,7,'chain',t)
            gear(11,30,-6,5,(t+1)%4)
            box(3,29,11,6,31,13,EDGE,t)
        for j in range(5,18):
            r = min(8,4+(j-5)//2)
            drum(0,j,0,r,HEAT if j==17 else IRON)
            if j in (6,7,14,16,17):
                drum(0,j,0,r+1,BRASS,r)
            for t in range(4):
                if 8<=j<=13:
                    box(-1,j,r,1,j,r,LAMP,t)
        for j in range(6):
            drum(0,j,0,3-j//3,HEAT)
        drum(0,0,0,6,BRASS,4)

    elif index == 5:
        # Four faces of the vault key repeat the same luminous engraving.
        for j in range(50):
            r = 10 if j<5 else 7 if j<36 else 7-(j-36)//2
            drum(0,j,0,r,IRON if j<36 else PATINA)
            if j in (3,6,7,33,34,36,43,48):
                drum(0,j,0,r+1,GOLD if j in (7,34,48) else BRASS)
        for t in range(4):
            box(-6,8,4,6,32,7,SLATE,t)
            for j in range(9,33):
                d = abs(20-j)
                for s in (-1,1):
                    i = 5-abs(5-d) if d<=10 else 0
                    dot(i*s,j,8,ICE,t)
                    dot(6*s,j,6,BRASS,t)
                dot(0,j,8,ICE if d>3 else PATINA,t)
                if d<=2:
                    dot(0,j,9,GOLD,t)
            for j in range(24):
                a = 10+min(3,j//4)-max(0,j-17)
                box(a-1,j,-1,a+1,j,1,BRASS if j%6==0 else SLATE,t)
                dot(a+2,j,0,ICE,t)
            gear(0,9,13,6,t,ICE)

    elif index == 6:
        # Bastion automaton with twin exhausts and a raised forging hammer.
        for j in range(26):
            r = 10 if j<5 or j>=17 else 8
            drum(0,j,0,r,BRASS if j in (3,14,17,24) else SLATE)
        for s in (-1,1):
            stack(11*s,-10,45,3)
            for j in range(15,30):
                drum(11*s,j,0,5 if j<27 else 4,BRASS if j%5 else EDGE)
            gear(0,22,13,7,1 if s==1 else 3)
            box(s*11-3,12,2,s*11+3,19,12,IRON)
            box(s*11-4,13,8,s*11+4,18,13,EDGE)
            box(s*11-2,14,14,s*11+2,17,14,BRASS)
        for j in range(26,39):
            drum(0,j,0,7 if j<37 else 5,BRASS if j in (31,35,36) else IRON)
        for t in (0,2):
            gear(0,13,10,8,t)
            for s in (-1,1):
                for i in range(1,6):
                    for h in (30,31):
                        dot(i*s,h+i//4,7,HEAT,t)
                box(s*2,26,7,s*2,28,7,EDGE,t)
            box(-1,28,8,1,36,8,GOLD,t)
        box(-1,37,-5,1,42,5,'red_terracotta')
        box(10,7,9,12,37,11,'dark_oak_wood')
        box(6,35,7,15,40,13,IRON)
        for a in (6,8,13,15):
            box(a,34,6,a,41,14,BRASS if a in (8,13) else EDGE)
        box(10,37,14,11,38,14,LAMP)
    else:
        raise ValueError(index)

    for (a,h,b),m in blocks.items():
        assert max(abs(a),abs(b))<=16 and 0<=h<=63
        if m==IRON and rng.random()<.08:
            m='cracked_polished_blackstone_bricks'
        if m==BRASS and rng.random()<.07:
            m='waxed_exposed_cut_copper'
        put(x+a,62+h,z+b,m)


