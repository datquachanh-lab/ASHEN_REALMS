"""Four Noctharis reliquaries and their paired lancet galleries."""
from math import atan2, cos, degrees, hypot, sin, tau

IRON = 'polished_deepslate'
INK = 'polished_blackstone_bricks'
NIGHT = 'blue_terracotta'
PURPLE = 'purple_concrete'
VEIL = 'purple_stained_glass'
RUBY = 'red_stained_glass'
RED = 'red_concrete'
BONE = 'bone_block'
SILVER = 'iron_block'
PALE = 'sea_lantern'
VIOLET = 'pearlescent_froglight'
COPPER = 'waxed_cut_copper'


def _carve(name):
    columns = {}

    def box(m,u,h,v,a=0,b=0,c=0):
        for x in range(u-a,u+a+1):
            for z in range(v-c,v+c+1):
                col = columns.setdefault((x,z),{})
                for y in range(h-b,h+b+1):
                    col[y] = m

    def rib(m,w,*pts):
        for p,q in zip(pts,pts[1:]):
            n = max(1,2*max(abs(i-j) for i,j in zip(p,q)))
            for k in range(n+1):
                box(m,*(round(i+(j-i)*k/n) for i,j in zip(p,q)),w,w,w)

    def ring(m,w,x,y,z,a,b,tilt=0):
        pts = [(x+round(a*cos(t*tau/48)),y+round(b*sin(t*tau/48)+tilt*cos(t*tau/48)),z)
               for t in range(49)]
        rib(m,w,*pts)

    def eye(x,y,z,r):
        for j in range(-r,r+1):
            width = 2*r-abs(j)*2
            box(INK,x,y+j,z,width+1,0,1)
            box(PALE,x,y+j,z+2,width)
            box('crying_obsidian',x,y+j,z+3,max(0,(r-abs(j))//2))
        box(VIOLET,x-1,y+1,z+3,1,0,0)

    def bell(x,y,z,w):
        for j in range(w*2+1):
            r = w if j<2 else w-1-int(j>w*1.5)
            box(COPPER if j not in (1,w+1) else SILVER,x,y+j,z,r,0,r)
        box(VIOLET,x,y-2,z,1,1,1)

    # Broken steps. Vertical strips of lit glass repeat up the side chapels.
    for i in range(4):
        box(INK if i%2==0 else IRON,0,2*i+2,0,32-i*2,1,11-i)
    for i in range(-24,25,6):
        box('chiseled_deepslate',i,5,9,1,3,1)
        box(VIOLET,i,5,11,1,1)
        box(VEIL,i,5,12,1,2)

    if name == 'Belfry Leviathan':
        # Gargoyle with a suspended bourdon, swept membranes and curling talons.
        box(INK,0,15,-3,9,11,5)
        for s in (-1,1):
            rib(IRON,3,(s*6,20,-2),(s*12,37,-1),(s*5,48,-1))
            for u in range(8,35):
                top = 61-abs(u-24)
                low = 27+int(6*abs(sin((u-8)*.32)))+max(0,u-26)
                for j in range(low,top):
                    box(VEIL if u%8 else PURPLE,s*u,j,-3,0,0,1)
            rib(INK,2,(s*6,42,-2),(s*24,61,-2),(s*34,51,-2))
            for u in (12,22,32):
                rib(IRON,1,(s*24,60,0),(s*u,29+max(0,u-26),0))
            rib(BONE,2,(s*5,51,2),(s*14,63,2),(s*11,72,2))
            rib(PURPLE,2,(s*10,31,2),(s*19,22,3),(s*22,11,4),(s*16,9,5))
            rib(BONE,1,(s*16,9,5),(s*13,14,5))
        box(NIGHT,0,47,2,9,8,6)
        for s in (-1,1):
            rib(PALE,1,(s*2,46,9),(s*7,49,9))
            rib(BONE,1,(s*5,42,8),(s*4,36,8))
        rib(SILVER,1,(0,41,6),(0,33,6))
        bell(0,19,6,7)

    elif name == 'Cathedral Reaper':
        # Ragged mantle, hollow cowl and a long swept crescent blade.
        for u in range(-22,23):
            top = 46-abs(u)*3//5
            base = 7+abs(u)%5
            for y in range(base,top+1):
                box(NIGHT if u%6 else PURPLE,u,y,-2,0,0,5)
        for s in (-1,1):
            rib(INK,4,(s*17,33,0),(s*11,51,0),(s*8,60,0),(0,65,0))
            rib(PURPLE,1,(s*19,9,5),(s*5,33,5),(s*14,46,5),(s*10,59,5),(0,66,5))
            rib(BONE,1,(s*11,38,6),(s*6,31,6),(0,27,6))
        box(INK,0,51,0,8,9,4)
        for s in (-1,1):
            rib(PALE,1,(s*2,49,5),(s*6,51,5))
        ring(SILVER,1,0,52,-6,18,19)
        rib(IRON,2,(-12,6,8),(18,67,8))
        rib(SILVER,2,(24,64,8),(12,71,8),(-7,74,8),(-22,69,8),(-31,58,8))
        rib(BONE,1,(-31,58,8),(-34,48,8))
        rib(RED,1,(19,63,11),(8,68,11),(-7,71,11),(-21,67,11))
        for x,y in [(-5,20),(6,42)]:
            box(BONE,x,y,10,3,2,2)
            box(INK,x,y,13,3,0)

    elif name == 'Dullahan Rider':
        # Rearing mount facing right. The rider carries a crowned head aloft.
        rib(INK,4,(-19,7,0),(-12,18,0),(-18,26,0))
        rib(IRON,3,(-4,7,4),(0,17,4),(-9,25,4))
        rib(NIGHT,7,(-16,25,0),(9,33,0),(17,45,0))
        rib(IRON,4,(15,47,0),(24,45,1),(29,39,2))
        rib(SILVER,1,(17,48,6),(23,46,6),(29,38,6))
        box(PALE,21,45,7,2,1)
        for i in (0,1):
            rib(BONE,1,(15+i*5,46,0),(13+i*6,54,0))
            h = 22-8*i
            rib(IRON,2,(9,34,i*5),(22+i*5,30,i*5),(18+i*6,h,i*5))
            box(SILVER,18+i*6,h,i*5,2,2,2)
        rib(PURPLE,2,(-17,28,0),(-28,26,0),(-34,14,0))
        for j in range(10):
            rib(RED,1,(-5,51-j,0),(-19,45-j,-1),(-34,48-2*j,-1))
        box(IRON,-4,45,2,7,10,5)
        box(SILVER,-4,56,2,6,1,5)
        rib(INK,2,(-11,50,2),(-19,53,2),(-22,61,2))
        box(BONE,-22,66,2,6,6,5)
        for s in (-1,1):
            box(INK,-22+3*s,66,8,2,2)
            box(VIOLET,-22+3*s,66,9,1,1)
            box(SILVER,-22+5*s,74,2,1,3,2)
        box(INK,-22,62,8,3,1)
        rib(SILVER,1,(-9,43,9),(1,39,9),(1,26,9))
        rib(RED,1,(2,43,8),(13,38,8),(28,41,8))
        rib(IRON,2,(0,50,6),(5,43,6))

    elif name == 'Iron Ophanim':
        # Three intersecting orbits, a central slit pupil and six pinions.
        for s in (-1,1):
            rib(IRON,3,(s*17,7,0),(s*10,19,0),(0,26,0))
            for i in range(3):
                y = 36+10*i
                rib(BONE,2,(s*16,y-6,-6),(s*27,y,-6),(s*35,y+11,-6))
                rib(PURPLE,1,(s*16,y-8,-3),(s*27,y-2,-3),(s*35,y+9,-3))
        ring(IRON,2,0,41,-3,25,30)
        ring(SILVER,1,0,41,0,22,27)
        for s in (-1,1):
            ring(COPPER,2,0,41,3*s,24,12,16*s)
            box(IRON,0,41+28*s,2,2,2,2)
            eye(0,41+28*s,4,3)
            eye(24*s,41,1,3)
        ring(PURPLE,3,0,41,3,14,14)
        rib(IRON,2,(-14,41,5),(14,41,5))
        eye(0,41,8,7)
    else:
        raise ValueError(name)

    for s in (-1,1):
        x = 63*s
        h = 38+6*s
        box(INK,x,5,0,12,4,7)
        for sign in (-1,1):
            u = x+sign*9
            box(IRON,u,h//2+1,0,2,h//2,4)
            for j in range(11,h,10):
                box('chiseled_deepslate',u,j,0,3,1,5)
                box(PALE,u,j,6,1,1)
            rib(INK,2,(u,h-9,0),(x+5*sign,h,0),(x,h+7,0))
            rib(SILVER,1,(u,h-9,3),(x+5*sign,h,3),(x,h+7,3))
            rib(INK,1,(u,h,0),(u,h+9,0))
            box(VIOLET,u,h+11,0,1,1,1)
        for i in range(-6,7):
            for j in range(10,h+3-abs(i)*2):
                m = RUBY if name=='Dullahan Rider' else VEIL
                box(VIOLET if (j+abs(i))%11==0 else m,x+i,j,-2)
        if name=='Belfry Leviathan':
            rib(SILVER,1,(x,h+5,1),(x,h-5,1))
            bell(x,h-15,2,5)
        elif name=='Cathedral Reaper':
            ring(SILVER,1,x,h-9,1,7,7)
            for i in (-1,1):
                rib(RED,1,(x+5*i,h-4,3),(x-5*i,h-14,3))
            box(PALE,x,h-9,5,1,1)
        elif name=='Dullahan Rider':
            rib(INK,1,(x,10,1),(x,h+8,1))
            rib(SILVER,1,(x-6,h-6,2),(x+6,h-6,2))
            rib(BONE,1,(x,h+6,1),(x,h+15,1))
        else:
            ring(COPPER,1,x,h-9,2,8,9)
            rib(IRON,1,(x-8,h-9,2),(x+8,h-9,2))
            eye(x,h-9,3,4)
    return columns


def build(put,d):
    for mini in d['minis']:
        x,_,z = mini['boss']
        a,_,b = mini['stand']
        length = hypot(x-a,z-b)
        fx,fz = (x-a)/length,(z-b)/length
        cols = _carve(mini['name'])
        for i in range(-105,106):
            for k in range(-105,106):
                r = hypot(i,k)
                if not 69 <= r <= 105:
                    continue
                u = round(1.5*degrees(atan2(fz*i-fx*k,fx*i+fz*k)))
                col = cols.get((u,round(87-r)))
                if col:
                    for y,m in col.items():
                        assert 69 <= 69+y <= 157
                        put(x+i,69+y,z+k,m)
