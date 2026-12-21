"""Drak'Gor trophies. Each relief wraps around the outer wall of its battle pit."""
from math import atan2, degrees, hypot, sin

BONE = 'bone_block'
TIP = 'calcite'
GOLD = 'gold_block'
BARK = 'dark_oak_wood'
RUST = 'red_terracotta'
OCHRE = 'orange_terracotta'
RED = 'red_concrete'
BLACK = 'polished_blackstone_bricks'
DUSK = 'brown_terracotta'
FIRE = 'shroomlight'
EYE = 'sea_lantern'


def _carve(name):
    cols = {}

    def box(m,x,y,z,a=0,b=0,c=0):
        for i in range(x-a,x+a+1):
            for k in range(z-c,z+c+1):
                col = cols.setdefault((i,k),{})
                for j in range(y-b,y+b+1):
                    col[j] = m

    def line(m,r,*pts):
        for p,q in zip(pts,pts[1:]):
            n = 2*max(1,*(abs(a-b) for a,b in zip(p,q)))
            for j in range(n+1):
                box(m,*(round(a+(b-a)*j/n) for a,b in zip(p,q)),r,r,r)

    def horn(p,q,r,t):
        line(BONE,3,p,q)
        line(BONE,2,q,r)
        line(TIP,1,r,t)

    def gem(x,y,z,m):
        for j in range(-3,4):
            box(GOLD,x,y+j,z,3-abs(j))
            if abs(j)<2:
                box(m,x,y+j,z,1-abs(j),0,1)

    # Banded outcrop with a recessed strip of charcoal and fire opal.
    for x in range(-32,33):
        w = min(10,35-abs(x))
        for z in range(-w,w+1):
            top = max(1,int(1.1*(w-abs(z))+1.6*sin(x*.45)+sin(z*.9)))
            for y in range(1,top+1):
                box((RUST,OCHRE,'terracotta',RUST,DUSK)[(y//2)%5],x,y,z)
    box(BLACK,0,4,7,22,3,2)
    for x in range(-20,21,5):
        box('chiseled_red_sandstone',x,4,10,1,3)
        box(FIRE,x,4,10,1,1,1)

    if name == 'Bone Leviathan':
        # Twisted vertebral arch and long, open crocodilian jaws.
        spine = [(18,7,-4),(21,16,-5),(8,23,-5),(-12,24,-4),
                 (-22,34,-4),(-18,44,-4),(-8,50,-3)]
        line(DUSK,4,*spine)
        for x,y,z in spine:
            box(BONE,x,y,z,5,3,5)
            box(RUST,x,y,z+6,3,1)
        for i in range(5):
            x = -13+7*i
            line(BONE,2,(x,24,-3),(x-5,19,4),(x-3,12,7))
            line(TIP,1,(x-3,12,7),(x+1,8,7))
        box(BONE,-4,48,0,10,7,6)
        line(BONE,4,(3,49,1),(21,45,1),(26,47,1))
        line(BONE,3,(-6,42,1),(10,32,2),(24,33,2))
        for x in range(5,27,5):
            box(TIP,x,40+(x<14)*2,4,1,3,1)
            box(TIP,x,36,4,1,2,1)
        for z in (-4,4):
            horn((-7,52,z),(-17,55,z),(-25,60,z),(-26,67,z))
        box(BLACK,-2,49,7,5,4,1)
        gem(-2,49,9,EYE)
        line(DUSK,1,(-9,54,8),(4,51,8))
        box(BLACK,24,48,6,2,1,1)

    elif name == 'Dread Scorpion':
        # Ridge of lacquered plates and a hook silhouetted over the head.
        tail = [(-4,14,-4),(-16,23,-5),(-23,37,-4),(-19,50,-3),
                (-7,59,-2),(8,60,-1),(18,54,0)]
        line(BLACK,3,*tail)
        for x,y,z in tail:
            box(RUST,x,y,z,5,4,4)
            box(BLACK,x,y,z+5,4,3)
            gem(x,y,z+6,FIRE)
        horn((18,54,0),(19,48,0),(15,43,0),(8,41,1))
        box(BLACK,0,15,1,12,9,6)
        for s in (-1,1):
            for j in range(3):
                line(DUSK,1,(7*s,14-j*3,2),((19+5*j)*s,11-j*2,2),
                     ((22+4*j)*s,3,3))
                box(FIRE,(3+3*j)*s,20-2*j,8,1,1,1)
            h = 25+4*s
            line(RUST,3,(8*s,11,0),(19*s,15,3),(22*s,h,4))
            horn((22*s,h,4),(27*s,h+5,4),(27*s,h+11,4),(22*s,h+15,4))
            horn((22*s,h,4),(15*s,h+2,4),(13*s,h+7,4),(16*s,h+11,4))
            gem(21*s,h-2,8,EYE)
            line(TIP,1,(6*s,13,9),(3*s,8,10))

    elif name == 'Sabretooth Alpha':
        # A leaping cat, one paw braced low and the other striking out.
        box(DUSK,0,21,-3,15,14,7)
        box(OCHRE,0,36,0,14,12,7)
        for s in (-1,1):
            h = 14+7*s
            line(RUST,5,(11*s,25,-1),(21*s,19,1),(24*s,h,5))
            box(OCHRE,24*s,h,8,6,5,3)
            for i in (-4,0,4):
                line(TIP,1,(24*s+i,h,12),(24*s+i,h-5,13))
            for i in range(3):
                line(DUSK,2,(11*s,31+5*i,0),((19+i*2)*s,25+i*6,0))
            line(RUST,4,(10*s,44,0),(17*s,52,0))
            line(BLACK,2,(12*s,44,5),(17*s,50,5))
            line(BLACK,3,(4*s,36,7),(11*s,39,7))
            line(EYE,1,(4*s,36,11),(10*s,38,11))
            line(DUSK,1,(3*s,41,9),(14*s,45,8))
            box('terracotta',6*s,29,9,5,4,3)
            horn((8*s,27,10),(10*s,19,11),(9*s,11,12),(5*s,7,12))
        box(BLACK,0,31,13,4,2,1)
        gem(0,44,8,FIRE)

    elif name == 'Warlord Chieftain':
        # Broad war mask, striped crest, paired tusks and crossing spears.
        box(BARK,0,19,-2,11,17,6)
        box(DUSK,0,33,1,14,14,5)
        for i in range(-3,4):
            h = 63-abs(i)*4
            line(RED,2,(i*4,44,-2),(i*8,h,-2))
            box(TIP,8*i,h+2,-2,2,2,2)
        for s in (-1,1):
            line(BARK,1,(-10*s,4,-8),(28*s,46,-8))
            line(BONE,2,(27*s,45,-8),(31*s,50,-8))
            line(RED,2,(10*s,16,5),(22*s,9,5))
            horn((10*s,20,5),(20*s,23,6),(26*s,31,6),(26*s,39,6))
            line(BLACK,3,(4*s,32,6),(11*s,35,6))
            line(FIRE,1,(4*s,32,10),(10*s,34,10))
            line(BONE,1,(4*s,36,9),(14*s,40,8))
            line(RED,1,(4*s,17,7),(12*s,26,7))
            box(GOLD,14*s,27,8,1,3,1)
        box(RED,0,44,6,16,2,2)
        gem(0,44,9,EYE)
        line(BONE,2,(0,35,8),(0,27,10))
        for i in range(-6,7,3):
            box(TIP,i,21,7,1,3-abs(i)//3,1)
    else:
        raise ValueError(name)

    for s in (-1,1):
        x = 64*s
        h = 35+5*s
        box(RUST,x,4,0,12,3,7)
        box(DUSK,x,8,0,10,1,6)
        box(OCHRE,x,10,0,9,1,5)
        box(BARK,x,h//2+1,-2,3,h//2,3)
        for y in range(12,h,9):
            box(BLACK,x,y,-2,4,1,4)
            gem(x,y,3,FIRE)
        if name == 'Bone Leviathan':
            for i in (-1,1):
                horn((x+8*i,9,2),(x+10*i,22,2),(x+8*i,32,2),(x+4*i,37,2))
            box(BONE,x,h,0,5,3,4)
            for i in (-3,3):
                box(EYE,x+i,h,5,1,1)
        elif name == 'Dread Scorpion':
            for i in (-1,1):
                line(BLACK,2,(x,15,0),(x+i*10,h-7,0),(x+i*7,h+3,0))
                line(FIRE,1,(x,16,3),(x+i*10,h-7,3))
            horn((x,h,0),(x+5*s,h+6,0),(x+4*s,h+11,0),(x-3*s,h+14,0))
        elif name == 'Sabretooth Alpha':
            box(OCHRE,x,h,1,10,4,4)
            for i in (-1,1):
                horn((x+i*7,h,3),(x+i*8,h-9,4),(x+i*7,h-16,4),(x+i*5,h-21,4))
                line(BLACK,1,(x+i*3,h+3,6),(x+i*6,h-1,6))
            gem(x,h,6,EYE)
        else:
            box(BARK,x,h,0,12,1,2)
            for i in (-1,1):
                for j in range(7):
                    box(RED,x+i*(j+4),h-10,1,0,12-abs(j-3),1)
                box(GOLD,x+i*7,h-9,3,2,2)
            horn((x,h,0),(x,h+6,0),(x,h+10,0),(x,h+15,0))
    return cols


def build(put,d):
    for mini in d['minis']:
        bx,_,bz = mini['boss']
        ax,_,az = mini['stand']
        length = hypot(bx-ax,bz-az)
        fx,fz = (bx-ax)/length,(bz-az)/length
        cols = _carve(mini['name'])
        for i in range(-105,106):
            for k in range(-105,106):
                radius = hypot(i,k)
                if not 69 <= radius <= 105:
                    continue
                # The flanks sit roughly 43 degrees off the rear axis.
                u = round(1.5*degrees(atan2(fz*i-fx*k,fx*i+fz*k)))
                col = cols.get((u,round(87-radius)))
                if col:
                    for y,m in col.items():
                        put(bx+i,65+y,bz+k,m)
