"""Small Draconis and Aetherion encounters. Local front is positive Z."""
from math import cos, sin, tau

ASH = 'smooth_basalt'
DARK = 'polished_deepslate'
EMBER = 'shroomlight'
BONE = 'calcite'
FROST = 'sea_lantern'
BLUE = 'blue_ice'
COPPER = 'waxed_cut_copper'
TEAL = 'waxed_oxidized_cut_copper'
GOLD = 'gold_block'
PEARL = 'smooth_quartz'
NIGHT = 'blue_terracotta'
LAPIS = 'lapis_block'
MOON = 'pearlescent_froglight'
SUN = 'ochre_froglight'


def build(put,x,z,turn,number,zone):
    if number not in (6,7) or zone not in range(1,7):
        raise ValueError((number, zone))
    vox = {}

    def box(m,u,y,v,a=0,b=0,c=0):
        for i in range(u-a,u+a+1):
            for j in range(y-b,y+b+1):
                for k in range(v-c,v+c+1):
                    vox[i,j,k] = m

    def disk(m,u,y,v,r):
        for i in range(-r,r+1):
            for k in range(-r,r+1):
                if i*i+k*k <= r*r:
                    vox[u+i,y,v+k] = m

    def line(m,*points):
        for p,q in zip(points,points[1:]):
            n = max(1,*(abs(i-j) for i,j in zip(p,q)))
            prev = list(p)
            box(m,*prev)
            for t in range(1,n+1):
                for j in (0,1,2):
                    prev[j] = round(p[j]+(q[j]-p[j])*t/n)
                    box(m,*prev)

    def halo(m,y,r,v,span=1):
        line(m,*[(round(r*cos(t*tau/48)),y+round(r*sin(t*tau/48)),v)
                 for t in range(1+round(48*span))])

    def gem(m,u,y,v,r):
        for j in range(-r,r+1):
            disk(m,u,y+j,v,r-abs(j))

    if number == 6:
        disk(ASH,0,0,0,5)
        for i,k in ((-5,-1),(4,2),(-3,4),(2,-4)):
            disk(DARK,i,0,k,1)
            box('blackstone',i,1,k)
        if zone == 1:
            # A split volcanic chimney above an ember drakeling's clutch.
            for u,v,h in ((-3,-2,12),(-1,-3,17),(2,-2,14),(4,-1,8)):
                for j in range(h):
                    disk(ASH if j%5 else DARK,u,j,v,2 if j<h-3 else 1)
                box(EMBER,u,h-1,v)
                line('orange_concrete',(u,h-4,v+2),(u,3,v+2),(u,1,v+3))
            for u,v,h in ((-3,2,3),(0,3,4),(3,2,2)):
                gem('red_terracotta',u,h-1,v,2 if h>2 else 1)
                box(EMBER,u,h-1,v+1)
                box('orange_stained_glass',u,h,v+1)
                box(COPPER,u,h+1,v)
        elif zone == 2:
            # Exposed rib cage over a vein of glassy ash.
            disk('gray_terracotta',0,1,0,5)
            disk('cyan_terracotta',0,2,0,4)
            box('bone_block',0,3,0,0,0,5)
            for v,h in ((-4,6),(-2,10),(0,12),(2,9),(4,6)):
                for s in (-1,1):
                    line(BONE,(0,3,v),(s*3,4,v),(s*5,h-2,v),(s*3,h,v))
                    box('bone_block',s*4,5,v)
                box('bone_block',0,4,v)
            for u,v in ((-2,-1),(2,1),(-1,3)):
                box(FROST,u,3,v)
                box('light_blue_stained_glass',u,4,v)
        elif zone == 3:
            # Frozen prism moth on a cracked basalt monolith.
            for j in range(17):
                disk(DARK,0,j,-2,3 if j<8 else 2 if j<14 else 1)
            line(FROST,(0,2,2),(0,12,2))
            for s in (-1,1):
                for i in range(1,6):
                    box(BLUE,i*s,9+i,1,0,2)
                    box('light_blue_stained_glass',i*s,9+i,2,0,1)
                    box(FROST,i*s,11+i,2)
                    if i<5:
                        box('packed_ice',i*s,9-i,1,0,1)
                line(BONE,(0,12,2),(s*2,16,2))
                gem(BLUE,s*3,2,3,1)
        elif zone == 4:
            # A copper helix around the forked spine of a lightning rod.
            disk(TEAL,0,1,0,4)
            box(DARK,0,10,0,1,8,1)
            for y in (3,9,15):
                disk(COPPER,0,y,0,3)
                box(FROST,0,y,3)
            line(TEAL,*[(round(3*cos(t*tau/24)),2+t//4,round(3*sin(t*tau/24))) for t in range(61)])
            for s in (-1,1):
                line(GOLD,(0,14,0),(4*s,17,0),(2*s,18,0),(5*s,22,0))
                box(FROST,s*5,23,0)
            line(FROST,(0,18,0),(0,24,0))
        elif zone == 5:
            # Horned ceremonial brazier and layered phoenix feathers.
            for y,r in enumerate((4,3,2,2,3,4,5)):
                disk(COPPER if y in (1,5) else DARK,0,y,0,r)
            disk(EMBER,0,7,0,4)
            for s in (-1,1):
                line(BONE,(s*4,5,0),(s*6,8,0),(s*5,12,0))
                for u,h in ((2,15),(4,11)):
                    line('red_concrete',(0,7,0),(s*u,h-3,0),(s*(u-1),h,0))
                    line(EMBER,(0,7,1),(s*u,h-3,1))
            line(SUN,(0,7,0),(0,12,0),(-1,16,0),(1,19,0))
        else:
            # Wind vane with a wyvern silhouette and trailing pennants.
            for j in range(17):
                disk(ASH,0,j,0,max(1,4-j//4))
            for y in (4,9,15):
                disk(TEAL,0,y,0,2)
            line(GOLD,(0,16,0),(0,21,0))
            box(COPPER,0,18,0,6,0,0)
            line(TEAL,(-6,20,0),(-4,18,0),(-6,16,0))
            line(GOLD,(4,20,0),(6,18,0),(4,16,0))
            for s in (-1,1):
                line(FROST,(0,19,0),(s*5,23,0),(s*2,22,0))
                line('purple_stained_glass',(0,12,0),(s*4,9,1),(s*5,5,1))
            gem('amethyst_block',0,21,0,2)
    else:
        disk(PEARL,0,0,0,5)
        disk(GOLD,0,1,0,4)
        disk(NIGHT,0,2,0,4)
        if zone == 1:
            # A constellation map carried by ivory antlers.
            for s in (-1,1):
                line(PEARL,(s*2,2,0),(s*3,7,0),(s*6,11,0),(s*5,16,0))
                line(PEARL,(s*4,9,0),(s*2,12,0),(s*2,15,0))
                line(GOLD,(s*5,16,0),(s*2,15,0),(0,20,0))
                for i,h in ((5,16),(2,15),(3,7)):
                    gem(FROST,s*i,h,0,1)
            gem(SUN,0,20,0,2)
            line(GOLD,(0,3,0),(0,14,0))
            halo(LAPIS,9,4,0)
            gem(MOON,0,9,0,2)
        elif zone == 2:
            # A miniature wisteria canopy cascading over a marble basin.
            disk(PEARL,0,3,0,5)
            disk('light_blue_stained_glass',0,4,0,4)
            for s in (-1,1):
                box('quartz_pillar',3*s,8,-1,0,5,0)
                line(GOLD,(s*3,13,-1),(0,16,-1))
                for v,h in ((-2,14),(1,13),(3,12)):
                    disk('flowering_azalea_leaves[persistent=true]',s*3,h,v,2)
                    disk('cherry_leaves[persistent=true]',s*3,h+1,v,2)
                    line('purple_stained_glass',(4*s,h,v),(4*s,h-4,v))
                    box(MOON,s*4,h-5,v)
            line(GOLD,(0,16,-1),(0,11,-1))
            gem(MOON,0,9,-1,2)
        elif zone == 3:
            # Prism harp with a graduated string bank.
            for i in range(-4,5):
                h = 13+i
                box(PEARL,i,4,0,0,1,1)
                line(GOLD,(i,5,0),(i,h,0))
                box(FROST if i%2 else MOON,i,h,1)
                box(LAPIS,i,h+1,0)
            for s in (-1,1):
                line(PEARL,(s*4,4,0),(s*5,10,0),(s*5,14+s*4,0))
            line(GOLD,(-5,10,0),(-2,13,0),(2,20,0),(5,18,0))
            gem('amethyst_block',2,20,0,2)
        elif zone == 4:
            # Crescent resting on a flight of pearl steps with pendant stars.
            for i in range(5):
                box(PEARL,0,3+i,2-i,3,0,1)
            for u in range(-6,7):
                for j in range(-6,6):
                    if u*u+j*j<=36 and (u-3)**2+(j-2)**2>=25:
                        box(MOON if u<0 else PEARL,u,13+j,-1,0,0,1)
            for u,h in ((1,16),(3,13),(5,11)):
                line(GOLD,(u,9,-1),(u,h,-1))
                gem(FROST,u,h,-1,1)
        elif zone == 5:
            # Brass armillary with tilted ecliptic and lapis hour marks.
            box('quartz_pillar',0,5,0,1,2,1)
            halo(GOLD,13,6,0)
            line(PEARL,*[(0,13+round(6*sin(t*tau/48)),round(6*cos(t*tau/48))) for t in range(49)])
            line(LAPIS,*[(round(5*cos(t*tau/48)),13+round(3*cos(t*tau/48)),round(5*sin(t*tau/48))) for t in range(49)])
            line(GOLD,(0,7,0),(0,20,0))
            gem(SUN,0,13,0,2)
            for i in range(12):
                box(FROST,round(6*cos(i*tau/12)),13+round(6*sin(i*tau/12)),1)
        else:
            # Owl sentinel with a black sun held between raised wings.
            box(NIGHT,0,7,0,3,4,2)
            for s in (-1,1):
                line(GOLD,(0,6,3),(s*3,9,3))
                line(PEARL,(s*3,6,0),(s*6,12,0),(s*5,18,0))
                line(LAPIS,(s*2,10,0),(s*4,14,0))
                gem(MOON,s*2,10,3,1)
                box('obsidian',s*2,10,4)
            line(GOLD,(0,11,3),(0,8,4))
            halo(SUN,17,5,0)
            for j in range(-4,5):
                box('black_concrete',0,17+j,0,int((16-j*j)**.5))
            line(GOLD,(0,11,0),(0,13,0))
            gem(GOLD,0,23,0,1)

    for (i,h,k),m in vox.items():
        assert 0<=h<=24 and i*i+k*k<=49,(number,zone,i,h,k,m)
        for _ in range(turn%4):
            i,k = -k,i
        put(x+i,(80 if number==6 else 108)+h,z+k,m)
