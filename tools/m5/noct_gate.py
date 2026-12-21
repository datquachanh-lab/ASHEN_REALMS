"""The Eclipse Gate. The processional side faces north."""
from math import atan2, hypot, sin

INK = 'polished_blackstone_bricks'
IRON = 'polished_deepslate'
RIB = 'polished_andesite'
BONE = 'calcite'
MOON = 'pearlescent_froglight'
PALE = 'sea_lantern'
DUSK = 'purple_stained_glass'
WINE = 'red_stained_glass'


def build(put,protected):
    blocks = {}

    def box(m,x,y,z,a=0,b=0,c=0):
        for i in range(x-a,x+a+1):
            for j in range(y-b,y+b+1):
                for k in range(z-c,z+c+1):
                    blocks[i,j,k] = m

    def arch(m,w,*points):
        for p,q in zip(points,points[1:]):
            n = 2*max(abs(a-b) for a,b in zip(p,q))
            for t in range(n+1):
                box(m,*(round(a+(b-a)*t/n) for a,b in zip(p,q)),w,w,w)

    for s in (-1,1):
        x = s*16
        # Fluted piers with recessed, pointed windows on both elevations.
        box(INK,x,92,86,3,22,5)
        for h in (71,83,104,114):
            box(IRON,x,h,86,4,1,6)
            box(RIB,x,h+1,86,4,0,6)
        for face in (-1,1):
            z = 86+face*6
            for dx in (-3,3):
                box(IRON,x+dx,95,z,0,22,1)
            for j in range(86,111):
                w = min(2,(110-j)//2)
                box(PALE if j%6==0 else 'purple_concrete',x,j,z,w)
                box(DUSK if j%6 else WINE,x,j,z+face,w)
            box(RIB,x,97,z+2*face,0,11)
            box(MOON,x,81,z+face,1,1)
            arch(RIB,1,(12*s,87,z),(8*s,93,z),(0,98,z))
            arch(INK,1,(12*s,90,z),(8*s,96,z),(0,101,z))
        for z in range(81,92):
            arch(IRON,1,(13*s,88,z),(8*s,94,z),(0,99,z))
        # A pair of open flying buttresses reaches back into each tower.
        for z,sign in ((77,-1),(95,1)):
            box(INK,25*s,78,z,2,8,2)
            box(IRON,25*s,72,z,3,2,3)
            box(RIB,25*s,85,z,3,0,3)
            box(PALE,25*s,81,z+sign*3,0,2)
            for y in (85,95):
                arch(INK,1,(25*s,y,z),(23*s,y+6,z),(17*s,y+13,z-sign*4))
                arch(RIB,1,(25*s,y+2,z),(23*s,y+8,z),(17*s,y+15,z-sign*4))
            box(IRON,25*s,93,z,1,7,1)
            box(BONE,25*s,102,z,0,2)
            box(MOON,25*s,105,z)
        # Narrow pinnacles with an open, luminous crown.
        box(INK,x,118,86,2,3,3)
        for dx in (-2,2):
            box(RIB,x+dx,122,86,0,4,1)
        box(MOON,x,123,86,0,2,1)
        box(INK,x,126,86,2,0,1)
        box(IRON,x,129,86,1,2,1)
        box(BONE,x,133,86,0,1)
        arch(INK,1,(13*s,108,86),(11*s,119,86),(0,129,86))
        arch(RIB,1,(13*s,108,84),(11*s,119,84),(0,129,84))

    # A twelve-petal rose around a dark disk, with an off-centre luminous crescent.
    for x in range(-13,14):
        for dy in range(-13,14):
            r = hypot(x,dy)
            y = 111+dy
            if r > 13.5:
                continue
            spoke = sin(6*atan2(dy,x))
            if r >= 11.5:
                box(INK if r>12.5 else RIB,x,y,86,0,0,3)
            elif r <= 5.5:
                box(MOON if hypot(x-1.6,dy-.7)>4.8 else 'black_concrete',x,y,86,0,0,2)
            elif r < 6.6 or abs(spoke)*r<2.4:
                box(BONE if r<6.6 else IRON,x,y,86,0,0,2)
            else:
                box(PALE if r>9.5 else MOON,x,y,86)
                for z in (85,87):
                    box(WINE if spoke<0 else DUSK,x,y,z)
    for (x,y,z),m in blocks.items():
        assert abs(x)<=28 and 74<=z<=99 and 70<=y<=134
        assert abs(x)>11 or y>85
        if y>72 or not protected(x,z):
            put(x,y,z,m)
