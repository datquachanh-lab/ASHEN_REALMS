"""Paired, inward-facing forest ruins on Sylvaris' outer arena arcs."""
from math import atan2, cos, hypot, radians, sin
from random import Random

BARK = 'dark_oak_wood'
MOSS = 'moss_block'
JADE = 'dark_prismarine'
IVORY = 'calcite'
GILT = 'gold_block'
GLOW = 'sea_lantern'
AMBER = 'ochre_froglight'
STONE = 'stone_bricks'
FERN = 'azalea_leaves[persistent=true]'
BLOOM = 'flowering_azalea_leaves[persistent=true]'


def _arc(name, side, rng):
    # u increases from behind the boss towards the stand, v faces inward.
    columns = {}

    def box(m,u,h,v,a,b,c):
        for i in range(u-a,u+a+1):
            for k in range(v-c,v+c+1):
                col = columns.setdefault((i,k),{})
                for j in range(h-b,h+b+1):
                    col[j] = m

    def limb(m,r,*points):
        for p,q in zip(points,points[1:]):
            n = 2*max(1,*(abs(i-j) for i,j in zip(p,q)))
            for t in range(n+1):
                box(m,*(round(i+(j-i)*t/n) for i,j in zip(p,q)),r,r,r)

    def bough(m,u,h,v,w):
        for i in range(-w,w+1):
            for k in range(-4,5):
                q = (i/w)**2+(k/4)**2
                if q < rng.uniform(.85,1.18):
                    box(m,u+i,h,v+k,0,int(3*max(0,1-q)**.5),0)

    # Ledges retreat in three steps. Break up each lip with overhanging leaves.
    for u in range(-49,50):
        taper = min(1,(50-abs(u))/11)
        crest = 8+3*sin(u/6+side)+2*cos(u/4)+3*cos(u/11)
        for v in range(-10,11):
            w = (1-((v+1.4*sin(u/5))/11)**2)*taper
            if w < .09:
                continue
            top = int(crest*w)//3*3+rng.choice((0,0,0,1))
            for h in range(-1,top+1):
                m = MOSS if h == top else ('rooted_dirt' if h == top-1 else
                    ('tuff' if (h+u//6)%6 < 3 else 'mossy_cobblestone'))
                box(m,u,h,v,0,0,0)
            if rng.random()<.045:
                box(FERN,u,top+1,v,1,1,1)

    # A collapsed procession of lanterns, each wrapped by a different root.
    for u in (-42,-25,-7,12,28,42):
        h = rng.randrange(7,18)
        box('mossy_stone_bricks',u,h//2,4,2,h//2,2)
        box(JADE,u,h,4,3,1,3)
        box(AMBER,u,h+2,4,1,1,1)
        box(MOSS,u,h+4,4,2,0,2)
        limb(BARK,1,(u-5,0,9),(u-2,3,7),(u+2,h-3,6),(u+3,h+1,3))
        bough(FERN,u+3,h+2,1,4)

    if name == 'Ancient Shellback':
        # Ruptured aqueduct with glass cataracts spilling over scalloped basins.
        for u,h in [(-34,26),(-14,32+side*3),(6,30),(26,21)]:
            box('mossy_stone_bricks',u,h//2,-2,3,h//2,3)
            box(JADE,u,h,-2,4,1,4)
            box(MOSS,u,h+2,-2,4,0,4)
            box('prismarine_bricks',u,h-5,2,2,3,1)
            for i in range(-2,3):
                x = u+i
                high = h-4-abs(i)
                for j in range(3,high+1):
                    v = 4+int(j<12)+2*int(j<7)
                    m = GLOW if j%9==i+2 else 'prismarine_bricks'
                    box(m,x,j,v,0,0,1)
                    box('light_blue_stained_glass',x,j,v+2,0,0,0)
            bough('calcite',u,3,6,6)
            bough(GLOW,u,4,6,3)
        for u in (-34,-14,6):
            limb(JADE,2,(u,15,-2),(u+6,22,-2),(u+14,22,-2),(u+20,15,-2))
            limb(MOSS,1,(u,20,-2),(u+6,25,-2),(u+14,25,-2),(u+20,20,-2))

    elif name == 'Archdruid Queen':
        # Pointed garden windows. A broken outer rib leaves the sky exposed.
        for u,h in ((-25,31),(0,40+4*side),(25,25)):
            for s in (-1,1):
                x = u+12*s
                limb(IVORY,2,(x,3,-2),(x,h-10,-2),(x-5*s,h,-2),
                     (u if u<25 else x-6*s,h+5,-2))
                limb(JADE,1,(x,4,1),(x,h-10,1),(x-5*s,h,1))
                bough('cherry_leaves[persistent=true]',x,h-7,0,8)
                bough(BLOOM,x-5*s,h-4,1,5)
                box(GILT,x,h-13,1,2,1,1)
            if u < 25:
                box(GILT,u,h+1,-2,0,4,0)
                box('pearlescent_froglight',u,h-4,-2,1,2,1)
                box(JADE,u,h-7,-2,0,1,0)

    elif name == 'Heartwood Hydra':
        # Tangled hollow roots enclosing a luminous crystal field.
        for u,h in ((-34,24),(-17,39+side*4),(5,28),(24,31-side*6)):
            limb(BARK,3,(u-4,3,0),(u+4,h//2,-3),(u,h,-2),(u-8,h+6,0))
            limb(BARK,2,(u+3,7,-2),(u-9,17,0),(u-14,22,0))
            bough(FERN,u-8,h+6,0,6)
            bough(MOSS,u-13,22,0,5)
            for x in (u-5,u+2,u+7):
                high = rng.randint(14,28)
                for j in range(high):
                    w = min(2,(high-j)//3)
                    k = x+j//6
                    box('amethyst_block',k,j,5,w,0,w)
                    box(GLOW if j%7==0 or w==0 else 'purple_stained_glass',
                        k,j,5+w,0,0,0)

    elif name == 'Verdant Stag Lord':
        # White antler branches emerge from split trunks, with amber fruit.
        for u,h in ((-29,30-side*4),(-4,42+side*4),(27,25)):
            limb(BARK,3,(u,2,-1),(u+4,15,-1),(u-3,h-8,-2),(u,h,-2))
            for s in (-1,1):
                limb(BARK,2,(u,16,-1),(u+6*s,7,3),(u+11*s,1,7))
                limb(IVORY,2,(u,h-7,0),(u+10*s,h,0),(u+15*s,h+10,-1))
                for a in (5,11):
                    x = u+a*s
                    limb(IVORY,1,(x,h+a-11,0),(x-2*s,h+a-3,0),(x,h+a+3,0))
                    bough(BLOOM if a==5 else FERN,x,h+a+3,0,6)
                    box(BARK,x,h+a-3,2,0,3,0)
                    box(AMBER,x,h+a-7,2,1,1,1)
    else:
        raise ValueError(name)
    return columns


def build(put,d):
    for mini in d['minis']:
        x,y,z = mini['boss']
        a,_,b = mini['stand']
        length = hypot(a-x,b-z)
        fx,fz = (x-a)/length,(z-b)/length
        banks = {s:_arc(mini['name'],s,Random(210*mini['gate']+s)) for s in (-1,1)}
        mapped = {}
        for i in range(-94,95):
            for k in range(-94,95):
                r = hypot(i,k)
                if not 70 <= r <= 94:
                    continue
                along = fx*i+fz*k
                across = fz*i-fx*k
                angle = atan2(abs(across),along)
                u = round(82*(angle-radians(48)))
                col = banks[1 if across>0 else -1].get((u,round(82-r)))
                if col:
                    if abs(across)<24 or abs(across)<.245*(along+length):continue
                    mapped[i,k] = col
        # A narrow tip can lose its support when sampling an oblique arc.
        for (i,k),col in mapped.items():
            neighbors = [mapped.get(p,{}) for p in ((i+1,k),(i-1,k),(i,k+1),(i,k-1))]
            for h,m in col.items():
                if h and h-1 not in col and h+1 not in col and not any(h in q for q in neighbors):
                    continue
                assert 69 <= y+h <= 138
                put(x+i,y+h,z+k,m)
