"""Khazrund reliquaries. Local axes run across, up, and toward the arena."""
from math import cos, sin, tau, hypot

IRON = 'polished_deepslate'
DARK = 'polished_blackstone_bricks'
BRASS = 'waxed_cut_copper'
GOLD = 'gold_block'
HOT = 'shroomlight'
COOL = 'sea_lantern'
SILVER = 'polished_andesite'
VIOLET = 'amethyst_block'
BLUE = 'blue_terracotta'


def _relief(name):
    columns = {}

    def box(m, x,y,z, a=0,b=0,c=0):
        for i in range(x-a,x+a+1):
            for k in range(z-c,z+c+1):
                col = columns.setdefault((i,k), {})
                for j in range(y-b,y+b+1):
                    col[j] = m

    def rod(m, r, *pts):
        for p,q in zip(pts,pts[1:]):
            n = max(1,2*max(abs(a-b) for a,b in zip(p,q)))
            for t in range(n+1):
                box(m, *(round(a+(b-a)*t/n) for a,b in zip(p,q)),r,r,r)

    # Stepped foundation, runic piers and a warm strip under the coping.
    for x in range(-28,29):
        w = min(8,31-abs(x))
        box(DARK,x,-1,0,0,3,w)
        box(BRASS,x,3,0,0,0,w)
        box(IRON,x,4,0,0,0,w+1)
    for x in range(-24,25,6):
        box(IRON,x,1,8,2,2,1)
        box(BRASS,x,1,10,1,1)
        box(HOT,x,1,11,0,1)

    if name == 'Clockwork Sovereign':
        # A pierced sun wheel frames the crowned automaton.
        for i in range(16):
            t = tau*i/16
            def polar(r,angle=t):
                return round(r*cos(angle)),32+round(r*sin(angle)),-3
            rod(IRON,3,polar(21),polar(21,t+tau/16))
            rod(BRASS,2,polar(24),polar(26))
            box(GOLD,*polar(21)[:2],1,1,1,1)
            if i%2 == 0:
                rod(SILVER,1,polar(6),polar(20))
        box(DARK,0,18,0,8,13,4)
        box(IRON,0,32,3,10,11,4)
        for x in range(-8,9,4):
            low = 7+abs(x)
            box(BRASS,x,(low+26)//2,8,1,(26-low)//2,1)
            box(GOLD,x,low,10,1,1)
            peak = 59-abs(x)
            box(BRASS,x,(peak+43)//2,4,1,(peak-43)//2,3)
            box(HOT,x,peak,4,1,1,1)
        box(GOLD,0,43,5,12,1,3)
        box(COOL,0,43,9,1,2)
        for s in (-1,1):
            rod(BRASS,2,(2*s,34,8),(10*s,38,8))
            rod(COOL,1,(3*s,32,9),(8*s,34,9))
            rod(GOLD,1,(s,27,10),(10*s,24,10),(13*s,27,9))
            rod(IRON,3,(7*s,18,1),(19*s,16,0),(23*s,6,0))
        box(SILVER,0,31,10,1,4,1)

    elif name == 'Crystal Wyrm':
        # Serpentine neck with a pale ventral stripe and faceted dorsal spines.
        def shard(x,y,z,h,w):
            for j in range(h):
                r = max(0,min(w,(h-j-1)//2))
                box(VIOLET,x,y+j,z,r,0,r)
                box(COOL if j>h-5 else 'light_blue_stained_glass',x,y+j,z+r)
        path = [(-18,6,0),(12,9,0),(19,16,0),(14,23,0),(-10,28,0),
                (-16,36,0),(-11,46,0),(2,50,0)]
        rod(BLUE,5,*path)
        rod(VIOLET,3,*((x,h+2,z+2) for x,h,z in path))
        rod('calcite',1,*((x,h-2,z+5) for x,h,z in path))
        for x,h,n in [(-23,4,19),(-15,5,9),(24,4,24),(16,19,17),
                      (8,22,12),(-20,36,16),(-14,46,15),(-7,49,19)]:
            shard(x,h,-1,n,3)
        box(BLUE,5,49,2,7,6,5)
        rod(VIOLET,3,(4,53,4),(18,49,4),(22,50,4))
        rod(BLUE,2,(4,45,3),(15,39,3),(19,40,3))
        for x in (10,15,20):
            box('calcite',x,45,6,1,2,1)
        rod(COOL,1,(5,50,8),(10,51,8))
        rod('calcite',1,(3,54,5),(-4,61,5),(-2,65,5))
        shard(21,50,4,7,1)

    elif name == 'Forge Scorpion':
        # Articulated tail bends over split chelae.
        tail = [(0,12,-2),(8,19,-3),(15,30,-4),(14,41,-4),
                (6,49,-3),(-6,51,-2),(-15,45,0)]
        rod(DARK,3,*tail)
        for x,h,z in tail:
            box(BRASS,x,h,z,4,4,4)
            box(IRON,x,h,z+5,3,3)
            box(HOT,x,h,z+6,1,1)
        rod(GOLD,2,(-16,44,0),(-17,38,2),(-12,34,3))
        rod(HOT,1,(-12,34,3),(-9,31,4))
        box(DARK,0,12,1,10,7,6)
        box(IRON,0,16,4,8,4,4)
        for s in (-1,1):
            for i in range(3):
                rod(BRASS,1,(7*s,12-i*2,5),(s*(20-i*4),5,6))
                box(HOT,(2+i*3)*s,17-i,9,1,1)
            rod(IRON,3,(8*s,13,0),(18*s,11,0),(23*s,19,1))
            rod(BRASS,3,(22*s,18,2),(28*s,27,2),(26*s,34,2))
            rod(GOLD,1,(26*s,35,2),(22*s,39,2))
            rod(BRASS,2,(22*s,18,3),(16*s,24,4),(17*s,29,4))
            rod(HOT,1,(17*s,29,4),(20*s,32,4))
            box(SILVER,21*s,18,6,2,2,1)
            box(HOT,21*s,18,8,1,1)
            rod(GOLD,1,(6*s,11,8),(3*s,7,10))

    elif name == 'Furnace Behemoth':
        # Horned furnace mask between two banded exhaust towers.
        box(DARK,0,20,0,15,15,7)
        box(IRON,0,35,0,12,5,6)
        box(BRASS,0,14,8,10,8,1)
        box(HOT,0,14,10,8,6)
        for x in range(-8,9,4):
            box(DARK,x,14,11,0,6,1)
        for s in (-1,1):
            x = 18*s
            box(IRON,x,27,-4,4,22,4)
            for h in (9,21,38,48):
                box(BRASS,x,h,-4,5,1,5)
                box(GOLD,x,h,2,1,1)
            for i in (-3,0,3):
                box(HOT,x+i,44,1,0,2)
                box(DARK,x+i,51,-4,1,2,3)
            rod(SILVER,3,(12*s,30,2),(25*s,32,2),(31*s,40,1))
            rod('calcite',2,(31*s,40,1),(32*s,48,1))
            rod('calcite',1,(32*s,48,1),(29*s,55,1))
            rod(BRASS,2,(2*s,30,8),(13*s,35,7))
            rod(HOT,1,(4*s,27,9),(11*s,30,9))
            box(SILVER,13*s,12,7,2,7,2)
            box(GOLD,13*s,17,10,1,1)
        box(IRON,0,25,9,3,4,2)
        box(GOLD,0,35,7,1,5,1)
        box(HOT,0,36,9,1,1)
    else:
        raise ValueError(name)
    return columns


def build(put,d):
    for mini in d['minis']:
        x,y,z = mini['boss']
        a,_,b = mini['stand']
        length = hypot(a-x,b-z)
        fx,fz = (a-x)/length,(b-z)/length
        columns = _relief(mini['name'])
        # Sample from the destination grid to avoid holes at oblique angles.
        for i in range(-103,104):
            for k in range(-103,104):
                col = columns.get((round(fz*i-fx*k),round(84+fx*i+fz*k)))
                if col:
                    assert 69 <= hypot(i,k) <= 103
                    for h,m in col.items():
                        assert 58 <= y+h <= 143
                        put(x+i,y+h,z+k,m)
