"""Aetherion arena sculptures, facing each challenge stand on the outer arc."""
from math import atan2, cos, degrees, hypot, sin, tau

IVORY = 'smooth_quartz'
MARBLE = 'quartz_pillar'
INDIGO = 'blue_terracotta'
AZURE = 'lapis_block'
GOLD = 'gold_block'
STAR = 'sea_lantern'
LILAC = 'pearlescent_froglight'
NIGHT = 'obsidian'
COPPER = 'waxed_cut_copper'
EMBER = 'shroomlight'
RUBY = 'red_concrete'


def _monument(name):
    columns = {}

    def box(m,x,h,z,a=0,b=0,c=0):
        for i in range(x-a,x+a+1):
            for k in range(z-c,z+c+1):
                col = columns.setdefault((i,k),{})
                for j in range(h-b,h+b+1):
                    col[j] = m

    def sweep(m,r,*points):
        for p,q in zip(points,points[1:]):
            n = max(1,2*max(abs(i-j) for i,j in zip(p,q)))
            for t in range(n+1):
                box(m,*(round(i+(j-i)*t/n) for i,j in zip(p,q)),r,r,r)

    def ellipse(m,x,h,z,a,b,slope=0,span=1):
        pts = [(x+round(a*cos(t*tau/72)),h+round(b*sin(t*tau/72)+slope*cos(t*tau/72)),z)
               for t in range(1+round(72*span))]
        sweep(m,1,*pts)

    def jewel(x,h,z,m,r):
        for k in range(-r,r+1):
            w = r-abs(k)
            box(GOLD,x,h+k,z,w+1,0,1)
            box(m,x,h+k,z+2,w)

    def orb(x,h,z,r,m):
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                if i*i+j*j <= r*r:
                    box(m,x+i,h+j,z,0,0,int((r*r-i*i-j*j)**.5))

    # The central plinth is chamfered so light catches the gilded step edges.
    for i in range(-35,36):
        w = min(9,37-abs(i))
        box(IVORY,i,2,0,0,1,w)
        box(GOLD,i,4,0,0,0,w)
        box(INDIGO,i,5,0,0,0,max(0,w-1))
    for i in range(-24,25,6):
        box(AZURE,i,2,9,1,1,1)
        box(STAR,i,2,10,1,0,0)

    if name == 'Astral Sphinx':
        # Lapis striped nemes, forepaws and two upward swept sun fans.
        box('smooth_sandstone',0,14,-2,14,9,6)
        for s in (-1,1):
            for j in range(4):
                x = s*(34-5*j)
                h = 23+6*j
                sweep(IVORY,2,(s*11,12,-4),(x,h-6,-4),(x+s*3,h,-4))
                sweep(GOLD,1,(s*11,12,-1),(x,h-6,-1),(x+s*3,h,-1))
            box('smooth_sandstone',s*14,11,3,6,5,5)
            box(GOLD,s*14,12,8,6,1,1)
            for k in (-4,0,4):
                box(IVORY,s*14+k,8,9,1,2,2)
            for h in range(17,39):
                u = 15-max(0,h-27)//2
                box(AZURE if h%5>0 else GOLD,s*u,h,1,4,0,4)
        box('smooth_sandstone',0,29,2,9,9,5)
        box(AZURE,0,39,2,12,2,5)
        box(GOLD,0,37,7,13,1,1)
        for s in (-1,1):
            sweep(INDIGO,2,(s*3,31,7),(s*8,32,7))
            sweep(STAR,1,(s*3,31,10),(s*8,32,10))
            sweep(GOLD,1,(s*13,18,6),(0,12,6))
        box(GOLD,0,28,9,1,3,1)
        box(INDIGO,0,23,8,4,0,1)
        box(AZURE,0,18,7,2,3,1)
        jewel(0,39,9,STAR,4)
        orb(0,45,2,5,GOLD)

    elif name == 'Cosmic Orrery':
        # Three orbits intersect around a central star. Counterweights sit on the arcs.
        for s in (-1,1):
            sweep(INDIGO,2,(s*22,6,-3),(s*16,15,-3),(s*10,20,-3))
            box(GOLD,s*22,7,-3,4,2,3)
        box(MARBLE,0,12,0,3,7,3)
        ellipse(GOLD,0,27,-3,21,22)
        ellipse(AZURE,0,27,0,32,8,11)
        ellipse(IVORY,0,27,2,32,8,-11)
        sweep(GOLD,1,(-33,27,0),(33,27,0))
        orb(0,27,2,9,'ochre_froglight')
        ellipse(COPPER,0,27,3,11,11)
        for x,h,z,r,m in [(-32,16,0,4,'amethyst_block'),(32,38,0,5,AZURE),
                          (32,16,2,3,COPPER),(-32,38,2,3,'diamond_block'),
                          (-13,45,-3,4,INDIGO),(12,9,-3,3,AZURE)]:
            orb(x,h,z,r,m)
            ellipse(STAR,x,h,z+1,r+2,1,2)

    elif name == 'Fallen Archangel':
        # One wing rises, its broken counterpart droops behind the planted sword.
        ellipse(GOLD,0,35,-4,12,13,0,.83)
        for x in range(-12,13):
            top = 31-abs(x)//2
            for h in range(6,top+1):
                if abs(x)<14-h//5:
                    box(INDIGO if x%4 else NIGHT,x,h,-1,0,0,4)
        for s in (-1,1):
            for j in range(4):
                x = s*(21+5*j)
                h = (20+9*j) if s<0 else (8+6*j)
                sweep(IVORY if s<0 else NIGHT,2,(s*6,24,-3),(x-s*5,h-3,-4),(x,h,-4))
                sweep(GOLD if s<0 else 'amethyst_block',1,(s*7,23,-1),(x-s*5,h-4,-1),(x,h,-1))
            sweep(IVORY,2,(s*10,26,4),(s*8,19,5),(0,20,7))
        box(NIGHT,0,34,0,6,6,5)
        for s in (-1,1):
            sweep(INDIGO,1,(s*7,32,6),(s*5,39,6),(0,42,6))
            box(LILAC,s*3,33,6,1,0,1)
        box(IVORY,0,12,8,1,7,1)
        box(GOLD,0,19,8,7,1,1)
        box(GOLD,0,23,8,0,3,1)
        jewel(0,20,10,LILAC,2)

    elif name == 'Solaris Phoenix':
        # A flame crest, split streaming tail and scalloped red-gold primaries.
        ellipse(EMBER,0,29,-5,18,19)
        for s in (-1,1):
            sweep(COPPER,2,(0,21,1),(s*12,10,1),(s*22,8,1),(s*28,14,1))
            sweep(EMBER,1,(0,19,4),(s*12,9,4),(s*22,7,4),(s*28,13,4))
            for j in range(5):
                x,h = s*(38-4*j),22+6*j
                sweep(RUBY,2,(s*4,19,-1),(x-s*6,h-6,-1),(x,h,-1))
                sweep('orange_concrete',1,(s*5,20,2),(x-s*6,h-5,2),(x,h+1,2))
                sweep(EMBER,1,(x-s*6,h-5,4),(x,h+1,4))
        sweep(COPPER,4,(0,10,0),(0,31,0))
        box(RUBY,0,32,1,7,5,5)
        for s in (-1,1):
            sweep(GOLD,1,(s*2,34,7),(s*10,38,6),(s*12,44,6))
            box(STAR,s*4,32,7,1,1)
        sweep(GOLD,1,(0,33,8),(0,27,9))
        sweep(EMBER,1,(0,36,2),(-3,42,2),(2,48,2))
        jewel(0,19,5,EMBER,5)
    else:
        raise ValueError(name)

    # Twin horizon markers, with a different astronomical emblem per trial.
    for s in (-1,1):
        x = s*63
        h = 26+3*s
        box(IVORY,x,3,0,10,2,7)
        box(GOLD,x,6,0,9,0,6)
        box(INDIGO,x,h//2+1,0,3,h//2,3)
        for y in (9,17):
            box(IVORY,x,y,0,4,1,4)
            jewel(x,y,5,STAR,2)
        if name=='Astral Sphinx':
            for i in range(10):
                box(GOLD if i%3==0 else AZURE,x,h+i,0,9-i,0,4)
            jewel(x,h+3,5,STAR,3)
        elif name=='Cosmic Orrery':
            orb(x,h,0,4,'amethyst_block')
            ellipse(GOLD,x,h,1,10,6,s*5)
            ellipse(STAR,x,h,0,5,10)
        elif name=='Fallen Archangel':
            sweep(GOLD,1,(x,h-3,0),(x,h+12,0))
            for k in (-1,1):
                sweep(IVORY if s<0 else NIGHT,2,(x,h,0),(x+k*7,h+7,0),(x+k*8,h+13,0))
            jewel(x,h+1,3,LILAC,3)
        else:
            box(COPPER,x,h,0,8,2,5)
            for k in (-1,0,1):
                sweep(EMBER,1,(x+k*4,h,0),(x+k*4-s*2,h+7,0),(x+k*5,h+16-abs(k)*6,0))
    return columns


def build(put,d):
    protected = {(x,z) for z,a,b,*_ in d.get('cross_sections',()) for x in range(a,b+1)}
    for m in d['minis']:
        bx,_,bz = m['boss']
        sx,_,sz = m['stand']
        columns = _monument(m['name'])
        for i in range(-99,100):
            for k in range(-99,100):
                r = hypot(i,k)
                if not 73 <= r <= 99:
                    continue
                u = round(1.5*degrees(atan2((bz-sz)*i-(bx-sx)*k,(bx-sx)*i+(bz-sz)*k)))
                col = columns.get((u,round(86-r)))
                if col and (bx+i,bz+k) not in protected:
                    for h,mat in col.items():
                        assert 108 <= 107+h <= 158
                        put(bx+i,107+h,bz+k,mat)
