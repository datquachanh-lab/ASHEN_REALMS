"""Aetherion landmarks. Local positive Z faces the hunt centre."""
from math import atan2, cos, hypot, pi, sin, tau

PEARL = 'smooth_quartz'
WHITE = 'quartz_pillar'
AZURE = 'lapis_block'
GOLD = 'gold_block'
INDIGO = 'blue_terracotta'
STAR = 'sea_lantern'
MOON = 'pearlescent_froglight'
VIOLET = 'amethyst_block'
DAY = 'ochre_froglight'


def build(put,n,cx,cz,target):
    turn = round(atan2(cx-target[0],target[1]-cz)*2/pi)%4
    vox = {}

    def box(m,x,y,z,a=0,b=0,c=0):
        for i in range(x-a,x+a+1):
            for j in range(y-b,y+b+1):
                for k in range(z-c,z+c+1):
                    vox[i,j,k] = m

    def disk(m,x,y,z,r):
        for i in range(-r,r+1):
            for k in range(-r,r+1):
                if i*i+k*k<=r*r:
                    vox[x+i,y,z+k] = m

    def rod(m,w,*pts):
        for p,q in zip(pts,pts[1:]):
            steps = max(1,2*max(abs(a-b) for a,b in zip(p,q)))
            for j in range(steps+1):
                box(m,*(round(a+(b-a)*j/steps) for a,b in zip(p,q)),w,w,w)

    def ring(m,y,r,w,tilt=0):
        rod(m,w,*[(round(r*cos(t*tau/96)),y+round(tilt*sin(t*tau/96)),
                    round(r*sin(t*tau/96))) for t in range(97)])

    def pier(x,z,h):
        box(WHITE,x,h//2+1,z,1,h//2,1)
        for y in (3,h-2):
            box(GOLD,x,y,z,2,0,2)
        box(PEARL,x,h,z,2,1,2)
        box(STAR,x,h+2,z,1,1,1)

    def jewel(x,y,z,r,m):
        for j in range(-r,r+1):
            disk(m,x,y+j,z,r-abs(j))

    if n==1:
        # Star island: inverted stepped rock with four branching quartz roots.
        for y in range(1,17):
            disk(INDIGO if y%4 else AZURE,0,y,0,3+y)
        for s in (-1,1):
            for t in (-1,1):
                rod(PEARL,2,(s*11,3,t*11),(s*6,9,t*6),(s*13,16,t*13))
                pier(s*14,t*11,19)
        disk(GOLD,0,17,0,20)
        disk(PEARL,0,18,0,19)
        for i in range(8):
            a = tau*i/8
            p = (round(16*cos(a)),19,round(16*sin(a)))
            rod(AZURE,1,(0,19,0),p)
            jewel(p[0],22,p[2],3,MOON)
        # Eight-pointed compass with a hollow gold silhouette.
        points = []
        for i in range(17):
            a = i*tau/16
            r = 14 if i%4==0 else 10 if i%2==0 else 5
            points.append((round(r*cos(a)),34+round(r*sin(a)),0))
        rod(GOLD,1,*points)
        rod(STAR,1,(0,19,0),(0,46,0))
        rod(STAR,1,(-12,34,0),(12,34,0))
        jewel(0,34,1,5,MOON)

    elif n==2:
        # Flowering pergola around three giant lilies, with tiered foliage.
        for y,r in enumerate((22,21,19,17),1):
            disk('moss_block' if y==4 else PEARL,0,y,0,r)
        leaf = 'flowering_azalea_leaves[persistent=true]'
        for i in range(7):
            a = pi*(i-3)/6
            x,z = round(18*sin(a)),round(-18*cos(a))
            h = 19+round(9*cos(a))
            pier(x,z,h)
            disk(leaf,x,h+2,z,6)
            disk('cherry_leaves[persistent=true]',x,h+3,z,5)
            if i:
                rod(PEARL,1,prev,(x,h,z))
            prev = (x,h,z)
        for x,h,z in [(-11,21,6),(0,34,-2),(11,25,5)]:
            rod('waxed_oxidized_cut_copper',1,(x,4,z),(x-3,14,z),(x,h,z))
            for i in range(6):
                a = tau*i/6
                dx,dz = round(7*cos(a)),round(7*sin(a))
                rod(leaf,1,(x-3,13,z),(x+dx,17,z+dz))
                rod('pink_concrete' if i%2 else PEARL,2,(x,h,z),(x+dx,h+5,z+dz))
                box(MOON,x+dx,h+7,z+dz,1,0,1)
            jewel(x,h+5,z,4,DAY)

    elif n==3:
        # Observatory with open ribs and an inclined brass refractor.
        for y in range(1,17):
            disk(PEARL if y%5 else GOLD,0,y,0,15 if y<13 else 18)
        for i in range(12):
            a = tau*i/12
            x,z = round(16*cos(a)),round(16*sin(a))
            pier(x,z,15)
            rod(AZURE,1,(x,18,z),(x,24,z),(round(x*.7),31,round(z*.7)),(0,35,0))
        ring(GOLD,24,16,1)
        box(INDIGO,0,24,0,4,8,4)
        for t in range(-9,20):
            r = 5 if t>=14 else 3
            box(GOLD if t%6==0 or t==19 else INDIGO,t,32+round(.65*t),round(.47*t),1,r,r)
        box('light_blue_stained_glass',21,44,9,0,4,4)
        box(STAR,20,44,9,0,3,3)
        rod(GOLD,1,(-12,18,5),(0,32,5),(12,18,5))

    elif n==4:
        # Moon stair and a luminous crescent cut from two offset circles.
        for i in range(15):
            for y in range(1,i+2):
                box(PEARL if y==i+1 else INDIGO,0,y,16-2*i,12,0,1)
        for s in (-1,1):
            for i in range(4):
                pier(16*s,12-8*i,8+i*5)
        for x in range(-17,18):
            for y in range(-17,18):
                r = hypot(x,y)
                inner = hypot(x-7,y-4)
                if r<=17 and inner>=14 and y<17:
                    m = MOON if inner<15.5 else GOLD if r>16 else PEARL
                    box(m,x,y+30,-6,0,0,2)
        rod(GOLD,1,(-7,15,-6),(-7,21,-6))
        for i in range(3):
            box(GOLD,7+i*3,19+i*2,-6,0,10)
            jewel(7+i*3,30+i*2,-6,2,STAR)

    elif n==5:
        # Twelve stations on an inclined zodiac, above a pierced globe.
        ring(PEARL,2,18,1)
        for i in range(12):
            a = tau*i/12
            x,z = round(19*cos(a)),round(19*sin(a))
            h = 27+round(11*sin(a))
            pier(x,z,8)
            if i%3==0:
                rod(WHITE,1,(x,9,z),(x,h,z))
            jewel(x,h,z,4,AZURE if i%2 else VIOLET)
            box(STAR,x,h,z+4,1,1,0)
        ring(GOLD,27,19,1,11)
        ring(PEARL,27,14,1,-9)
        for a in (0,pi/3,2*pi/3):
            rod(AZURE,1,*[(round(12*cos(t*tau/64)*cos(a)),27+round(12*sin(t*tau/64)),
                            round(12*cos(t*tau/64)*sin(a))) for t in range(65)])
        rod(GOLD,1,(0,2,0),(0,46,0))
        jewel(0,27,0,6,DAY)
        jewel(0,46,0,3,MOON)

    elif n==6:
        # Twin gates joined by a black sun, with rays on the visible rim.
        for s in (-1,1):
            x = s*16
            for y in range(1,37):
                box(INDIGO if y%8 else GOLD,x,y,0,4,0,6)
                box(WHITE,x,y,6,2,0,1)
            for z in (-8,8):
                pier(x,z,29)
            jewel(x,38,0,5,VIOLET)
            rod(GOLD,2,(x,24,0),(s*11,31,0),(0,37,0))
            rod(PEARL,1,(x,20,4),(s*10,26,4),(0,28,4))
        for i in range(12):
            a = tau*i/12
            r = 16 if i%3==0 else 13
            rod(GOLD,1,(round(8*cos(a)),34+round(8*sin(a)),0),
                (round(r*cos(a)),34+round(r*sin(a)),0))
        for x in range(-11,12):
            for y in range(-11,12):
                r = hypot(x,y)
                if r<=11:
                    box(DAY if r>9 else 'black_concrete',x,y+34,0,0,0,3)
    else:
        raise ValueError(n)

    for (x,y,z),m in vox.items():
        assert 1<=y<=51 and x*x+z*z<=26*26,(n,x,y,z,m)
        for _ in range(turn):
            x,z = -z,x
        put(cx+x,107+y,cz+z,m)
