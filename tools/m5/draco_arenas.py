"""Draconis. Four elemental reliefs on a circular rampart facing the M4 stands."""
from math import atan2, degrees, hypot, sin

STONE = 'smooth_basalt'
INK = 'polished_blackstone_bricks'
GLASS = 'obsidian'
STEEL = 'polished_andesite'
BRASS = 'gold_block'
BONE = 'calcite'
ICE = 'packed_ice'
BLUE = 'blue_ice'
FROST = 'sea_lantern'
COAL = 'nether_bricks'
RED = 'red_nether_bricks'
HOT = 'shroomlight'
EMBER = 'orange_concrete'
SKY = 'light_blue_stained_glass'
VOLT = 'pearlescent_froglight'


def _relief(name):
    columns = {}

    def box(m,x,h,z,w=0,b=0,d=0):
        for i in range(x-w,x+w+1):
            for k in range(z-d,z+d+1):
                col = columns.setdefault((i,k),{})
                for j in range(h-b,h+b+1):
                    col[j] = m

    def stroke(m,r,*pts):
        for p,q in zip(pts,pts[1:]):
            n = max(1,2*max(abs(a-b) for a,b in zip(p,q)))
            for t in range(n+1):
                box(m,*(round(a+(b-a)*t/n) for a,b in zip(p,q)),r,r,r)

    def spike(m,p,q,r,end):
        stroke(m,3,p,q)
        stroke(m,2,q,r)
        stroke(BONE,1,r,end)

    def core(x,h,z,m,r):
        for j in range(-r,r+1):
            w = r-abs(j)
            box(INK,x,h+j,z,w+2,0,1)
            box(m,x,h+j,z+2,w)

    def fork(x,h,z,s):
        stroke(BRASS,2,(x,h,z),(x-6*s,h-10,z),(x+2*s,h-9,z),(x-5*s,h-23,z))
        stroke(VOLT,1,(x,h,z+2),(x-6*s,h-10,z+2),(x+2*s,h-9,z+2),(x-5*s,h-23,z+2))

    # Radial outcrop with a mineral seam just above eye level.
    accent = {'Glacius Leviathan':FROST,'Ignis Hydra':HOT,
              'Obsidian Juggernaut':'ochre_froglight','Tempest Sovereign':VOLT}[name]
    for u in range(-37,38):
        w = min(10,40-abs(u))
        for z in range(-w,w+1):
            top = max(1,int(1.2*(w-abs(z))+2*sin(.42*u+z*.13)))
            for j in range(1,top+1):
                box(STONE if j==top else INK,u,j,z)
    for u in range(-28,29,7):
        box(STONE,u,4,8,3,3,1)
        core(u,4,10,accent,2)

    if name == 'Glacius Leviathan':
        # One folded glacial sail behind an S-neck. Split jaw faces right.
        for i in range(-36,0):
            top = 69-abs(i+27)
            for j in range(20+round(5*sin(i/3)),top):
                box(SKY,i,j,-7,0,0,1)
        stroke(BLUE,2,(-36,60,-6),(-27,69,-6),(0,42,-6))
        for i in (-35,-24,-13,-2):
            stroke(ICE,1,(-27,68,-4),(i,19,-4))
        neck = [(21,8,0),(7,15,0),(-16,22,0),(-19,35,0),(-8,48,0),(4,53,0)]
        stroke(BLUE,6,*neck)
        stroke(ICE,3,*((x+2,y-2,5) for x,y,_ in neck))
        for x,y in ((-18,25),(-18,35),(-11,45),(-4,51)):
            spike(ICE,(x,y,2),(x-6,y+5,2),(x-11,y+8,2),(x-16,y+9,2))
        box(BLUE,9,51,2,10,7,5)
        stroke(ICE,4,(12,50,4),(25,47,4),(31,49,4))
        stroke(ICE,3,(6,45,3),(18,36,3),(29,35,3))
        for x in (16,22,28):
            box(BONE,x,42,7,1,3,1)
        spike(BONE,(4,55,3),(-4,62,3),(-8,70,4),(-6,76,4))
        spike(ICE,(13,54,2),(10,61,2),(11,67,2),(16,71,2))
        stroke(INK,2,(5,53,8),(15,51,8))
        stroke(FROST,1,(7,53,11),(14,51,11))
        box(INK,29,50,9,2,1)

    elif name == 'Ignis Hydra':
        # Uneven crowns and interlaced necks; three independently framed faces.
        for s,h in ((-1,43),(1,50),(0,62)):
            x = s*25
            neck = [(s*7,9,0),(s*20,17,-2),(s*14,h-15,-3),(x,h-6,-2)]
            stroke(COAL,6,*neck)
            stroke(RED,3,*((a,b,c+4) for a,b,c in neck))
            stroke(HOT,1,*((a,b,c+7) for a,b,c in neck))
            box(RED,x,h,0,9,7,6)
            box(INK,x,h-5,5,7,4,3)
            box(EMBER,x,h-5,9,5,1)
            for k in (-1,1):
                spike(COAL,(x+5*k,h+4,0),(x+10*k,h+8,0),
                      (x+11*k,h+12,0),(x+8*k,h+16,0))
                stroke(INK,2,(x+2*k,h,6),(x+7*k,h+3,6))
                stroke(HOT,1,(x+2*k,h,9),(x+7*k,h+3,9))
                box(BONE,x+5*k,h-5,10,1,2,1)
            core(x,h+5,7,HOT,2)

    elif name == 'Obsidian Juggernaut':
        # Plated body leaning into a huge raised, split-edged hammer.
        box(GLASS,0,25,-2,15,16,7)
        for s in (-1,1):
            stroke(INK,6,(s*9,21,0),(s*16,10,1),(s*17,7,1))
            box(STEEL,s*17,9,4,7,2,3)
            box(INK,s*18,36,0,9,8,7)
            spike(GLASS,(s*18,39,1),(s*24,45,1),(s*25,51,1),(s*22,56,1))
            for j in range(3):
                stroke(STEEL,1,(0,19+j*6,6),(s*15,25+j*6,6))
            stroke(BRASS,1,(s*12,37,8),(s*18,41,8),(s*24,37,8))
        box(GLASS,0,44,1,9,9,6)
        box(HOT,0,45,8,7,1,1)
        box(STEEL,0,44,10,1,6)
        for s in (-1,1):
            spike(STEEL,(s*5,50,1),(s*11,54,1),(s*15,60,1),(s*14,65,1))
        core(0,28,8,HOT,6)
        stroke(GLASS,5,(21,32,0),(29,18,1))
        box(INK,29,14,3,7,7,6)
        for k in (25,29,33):
            box(STEEL,k,14,10,1,4)
        stroke(BRASS,1,(-30,9,5),(-32,65,5))
        box(INK,-31,32,5,5,5,5)
        box(GLASS,-30,65,4,11,6,6)
        for x in (-39,-21):
            box(STEEL,x,65,4,2,8,7)
        core(-30,65,10,HOT,4)

    elif name == 'Tempest Sovereign':
        # Feathered thunderbird with six swept pinions and a lightning diadem.
        stroke('blue_terracotta',6,(0,9,0),(0,46,0))
        for s in (-1,1):
            for j in range(3):
                y = 19+10*j
                x = 29+5*j
                stroke('blue_terracotta',4,(s*6,y,0),(s*(x-10),y+6,0),(s*x,y+19,0))
                stroke(BONE,2,(s*7,y+2,4),(s*(x-10),y+8,4),(s*x,y+21,4))
                stroke(FROST,1,(s*10,y+1,6),(s*(x-10),y+6,6),(s*x,y+19,6))
            fork(s*28,27,6,s)
            stroke(BRASS,2,(0,45,0),(s*12,57,0),(s*17,68,0))
            stroke(BONE,1,(s*12,56,1),(s*8,66,1))
        box('blue_terracotta',0,43,1,10,8,6)
        for s in (-1,1):
            stroke(VOLT,1,(s*3,44,8),(s*9,47,8))
            stroke(BONE,1,(s*2,46,8),(s*10,50,8))
        stroke(BRASS,2,(0,43,9),(0,36,10))
        core(0,24,7,VOLT,5)
        stroke(BRASS,1,(0,49,2),(0,71,2))
        core(0,65,3,VOLT,6)

    # Paired outer sentinels at approximately 32 degrees from the M4 stand.
    for s in (-1,1):
        u = s*64
        h = 34+s*4
        box(INK,u,5,0,11,4,7)
        box(STONE,u,10,0,9,1,6)
        box(INK,u,h//2+1,0,4,h//2,4)
        for y in range(14,h,9):
            box(STEEL,u,y,0,5,1,5)
            core(u,y,7,accent,2)
        if name == 'Glacius Leviathan':
            for k in (-1,0,1):
                spike(ICE,(u+k*5,10,2),(u+k*7,h-9,3),(u+k*8,h+3,3),
                      (u+k*10,h+15-abs(k)*9,3))
                stroke(FROST,1,(u+k*5,11,6),(u+k*8,h,6))
        elif name == 'Ignis Hydra':
            for k in (-1,1):
                spike(COAL,(u,h-10,2),(u+k*8,h-3,2),(u+k*10,h+5,2),(u+k*7,h+12,2))
            stroke(EMBER,2,(u,h-4,2),(u-2*s,h+6,2),(u+s,h+15,2))
            core(u,h,5,HOT,4)
        elif name == 'Obsidian Juggernaut':
            box(GLASS,u,h,0,9,7,5)
            for k in (-1,1):
                box(STEEL,u+k*8,h,0,2,9,6)
            core(u,h,7,HOT,5)
        else:
            for k in (-1,1):
                stroke(BONE,1,(u,h-4,0),(u+k*9,h+4,0),(u+k*10,h+14,0))
            fork(u,h+16,3,s)
    return columns


def build(put,d):
    protected = {(x,z) for z,left,right,*_ in d.get('cross_sections',())
                 for x in range(left,right+1)}
    for mini in d['minis']:
        bx,_,bz = mini['boss']
        sx,_,sz = mini['stand']
        length = hypot(bx-sx,bz-sz)
        fx,fz = (bx-sx)/length,(bz-sz)/length
        cols = _relief(mini['name'])
        for i in range(-99,100):
            for k in range(-99,100):
                r = hypot(i,k)
                if not 73 <= r <= 99:
                    continue
                u = round(1.5*degrees(atan2(fz*i-fx*k,fx*i+fz*k)))
                col = cols.get((u,round(86-r)))
                if col and (bx+i,bz+k) not in protected:
                    for h,m in col.items():
                        assert 80 <= h+79 <= 158
                        put(bx+i,h+79,bz+k,m)
