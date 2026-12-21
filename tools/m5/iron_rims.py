"""Broken industrial galleries for the flanks of the four Ironhearth arenas."""
from math import atan2, cos, hypot, radians, sin, tau

IRON = 'polished_deepslate'
DARK = 'polished_blackstone_bricks'
RUST = 'waxed_cut_copper'
BRASS = 'gold_block'
HOT = 'shroomlight'
COLD = 'sea_lantern'
RIM = 'polished_andesite'
WOOD = 'stripped_dark_oak_wood'


def _gallery(name, side):
    # Tangential distance, height above floor, inward depth.
    columns = {}

    def block(m,u,h,v,a=0,b=0,c=0):
        for x in range(u-a,u+a+1):
            for z in range(v-c,v+c+1):
                col = columns.setdefault((x,z),{})
                for y in range(h-b,h+b+1):
                    col[y] = m

    def beam(m,r,*pts):
        for p,q in zip(pts,pts[1:]):
            n = 2*max(1,*(abs(i-j) for i,j in zip(p,q)))
            for j in range(n+1):
                block(m,*(round(i+(k-i)*j/n) for i,k in zip(p,q)),r,r,r)

    # A fractured ore bench with a retaining wall and inset guide lights.
    for u in range(-21,22):
        width = min(9,23-abs(u))
        for v in range(-width,width+1):
            top = max(1,int((width-abs(v))*.88+sin(u*.7+side)+cos(v*.9)))
            for h in range(1,top+1):
                block('tuff' if h==top else 'smooth_basalt',u,h,v)
    block(DARK,0,4,3,16,3,3)
    block(RUST,0,7,3,16,0,4)
    for u in range(-15,16,5):
        block(IRON,u,4,7,1,3,1)
        block(HOT,u,4,8,1,1)
        block('chiseled_deepslate',u,7,8)

    if name == 'Clockwork Sovereign':
        # Mine winding wheel and offset counterweight.
        h = 38+4*side
        for s in (-1,1):
            beam(IRON,2,(14*s,4,-3),(7*s,h,-3),(0,h,-3))
            beam(RUST,1,(13*s,6,-1),(7*s,h,-1))
        for i in range(12):
            def point(j,r,v):
                t = tau*j/12
                return round(cos(t)*r),h+round(sin(t)*r),v
            beam(RUST,2,point(i,13,3),point(i+1,13,3))
            beam(RIM,1,point(i,2,2),point(i,12,2))
            block(BRASS,*point(i,16,3),1,1,1)
            block(HOT,*point(i,13,6),1,1)
        block(DARK,0,h,1,4,4,5)
        block(BRASS,0,h,7,2,2)
        block(HOT,0,h,8,1,1)
        for x in (-14,-11):
            beam(RIM,0,(x,h,3),(x,16,3))
        block(IRON,-12,16,3,3,4,3)
        block(RUST,-12,16,3,4,1,4)

    elif name == 'Crystal Wyrm':
        # Crystal seam bursting through a splintered timber headframe.
        for x in (-13,12):
            h = 33+x*side
            block(WOOD,x,h//2+1,-3,2,h//2,2)
            for y in range(9,h+1,9):
                block('waxed_oxidized_cut_copper',x,y,-3,3,1,3)
                block(COLD,x,y,1,1,1)
        for h in (14,22):
            block(WOOD,0,h,-3,16,1,2)
        beam(WOOD,1,(-12*side,15,-3),(13*side,40,-3))
        for x,h,v,lean in [(-14,24,3,-5),(-7,39,0,-6),(0,54+side*5,3,5),(10,32,4,7),(15,18,2,4)]:
            for y in range(5,h+1):
                u = x+round(y*lean/h)
                r = min(3,(h-y)//3)
                block('amethyst_block',u,y,v,r,0,r)
                block('light_blue_stained_glass',u,y,v+r, r,0,0)
                block(COLD if y%6<2 or r==0 else 'calcite',u-r,y,v+r)

    elif name == 'Forge Scorpion':
        # Cantilever ore crane, hanging bucket and articulated claw teeth.
        h = 43+side*5
        for s in (-1,1):
            beam(IRON,2,(8+s*7,5,-2),(8+s*4,h,-2))
            for y in range(10,h-7,10):
                beam(RUST,1,(8+5*s,y,1),(8-5*s,y+10,1))
        beam(RIM,2,(16,h,-2),(6,h+3,-2),(-16,h-5,-2))
        beam(RUST,1,(9,h-17,-2),(-13,h-4,-2))
        block(DARK,8,h+2,-2,4,4,4)
        block(HOT,8,h+2,3,2,2)
        for x in (-16,-11):
            beam(RIM,1,(x,h-5,-2),(x,21,-2))
        block(RUST,-13,20,-2,5,3,4)
        block(HOT,-13,20,3,4,1)
        for s in (-1,1):
            beam(IRON,1,(-13+4*s,19,-2),(-13+6*s,14,-2),(-13+2*s,11,-2))

    elif name == 'Furnace Behemoth':
        # Smelter with a fractured flue and luminous rivulets of cast ore.
        for x,h in [(-10,43+side*9),(6,48-side*10),(15,23)]:
            for y in range(1,h+1):
                w = 5 if y<h//2 else 3
                band = y%9<2 or y==h
                w += int(band)
                block(RUST if band else DARK,x,y,-2,w,0,w)
                if not band:
                    block(HOT,x,y,w-2,1,0)
                    block('orange_stained_glass',x,y,w-1,1,0)
            for j in (-3,0,3):
                block(IRON,x+j,h+1,-2,1,1+(j==side*3),3)
        block('bricks',0,14,4,13,6,2)
        for u in (-9,0,9):
            block(DARK,u,13,7,3,5,1)
            block(HOT,u,13,9,1,4)
            block(BRASS,u,19,8,1,1)
    else:
        raise ValueError(name)
    return columns


def build(put,d):
    for mini in d['minis']:
        x,_,z = mini['boss']
        a,_,b = mini['stand']
        length = hypot(x-a,z-b)
        fx,fz = (x-a)/length,(z-b)/length
        sides = {s:_gallery(mini['name'],s) for s in (-1,1)}
        for i in range(-99,100):
            for k in range(-99,100):
                r = hypot(i,k)
                if not 77 <= r <= 99:
                    continue
                forward = fx*i+fz*k
                lateral = fz*i-fx*k
                u = round(114*(atan2(abs(lateral),forward)-radians(42)))
                col = sides[1 if lateral>0 else -1].get((u,round(88-r)))
                if col:
                    for h,m in col.items():
                        put(x+i,61+h,z+k,m)
