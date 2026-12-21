"""Six relics of Noctharis. Local height zero rests on the city paving."""
from math import atan2, pi, hypot, cos, sin


def build(put,n,cx,cz,target):
    turn = round(atan2(cx-target[0],target[1]-cz)*2/pi)%4
    stone = "deepslate_bricks"
    black = "polished_blackstone_bricks"
    jet = "black_concrete"
    ash = "polished_deepslate"
    gold = "gold_block"
    brass = "waxed_exposed_cut_copper"
    moon = "sea_lantern"
    pearl = "calcite"
    teal = "waxed_oxidized_cut_copper"
    gem = "amethyst_block"
    wine = "purple_concrete"
    dusk = "blue_terracotta"
    glow = "ochre_froglight"
    vox = {}

    def at(x,y,z,m):
        vox[x,y,z]=m

    def box(m,x,y,z,w,h,d):
        for i in range(x-w,x+w+1):
            for j in range(y,y+h):
                for k in range(z-d,z+d+1):
                    at(i,j,k,m)

    def beam(m,*nodes):
        for a,b in zip(nodes,nodes[1:]):
            count=max(abs(i-j) for i,j in zip(a,b))
            prev=a
            for k in range(count+1):
                x,y,z,r=(round(i+(j-i)*k/count) for i,j in zip(a,b))
                if not r:
                    at(x,prev[1],prev[2],m)
                    at(x,y,prev[2],m)
                prev=x,y,z
                for i in range(-r,r+1):
                    for j in range(-r,r+1):
                        d=min(r,2*r-abs(i)-abs(j))
                        box(m,x+i,y+j,z,0,1,d)

    def roof(x,y,z,r,h):
        for j in range(h):
            w=round(r*(1-j/h)**1.5)
            box(black if j%5==0 else dusk,x,y+j,z,w,1,w)
            for s in (-1,1):
                for t in (-1,1):
                    at(x+s*w,y+j,z+t*w,brass)
                at(x,y+j,z+s*w,wine)
        box(gold,x,y+h,z,0,3,0)
        at(x,y+h+1,z,moon)

    def pier(x,z,r,h):
        box(stone,x,0,z,r,h,r)
        for j in (1,5,h-5,h-2):
            box(black,x,j,z,r+1,2,r+1)
            box(brass,x,j+1,z,r+1,1,r+1)
        for s in (-1,1):
            box(ash,x+s*r,0,z+r+1,0,h,0)
        box(gem,x,6,z+r+1,0,h-11,0)
        for j in range(8,h-5,6):
            at(x,j,z+r+1,moon)

    def lamp(x,y,z,r):
        box(brass,x,y,z,r+1,1,r+1)
        box(moon,x,y+1,z,r,2*r+3,r)
        for s in (-1,1):
            for t in (-1,1):
                box(teal,x+s*r,y,z+t*r,0,2*r+4,0)
        box(gold,x,y+2*r+4,z,r+1,1,r+1)
        box(black,x,y+2*r+5,z,r,2,r)

    def bell(x,y,z,r):
        box(brass,x,y,z,0,3*r+2,0)
        box(glow,x,y,z,1,2,1)
        for i in range(2*r):
            w=max(1,r-round(i*.65))
            for a in range(-w,w+1):
                for b in range(-w,w+1):
                    if hypot(a,b)<=w+.4:
                        at(x+a,y+3+i,z+b,gold if i in (1,r) else brass)

    if n==1:
        # Triple funeral peal above staggered graves.
        for s in (-1,1):
            pier(10*s,-4,2,41)
            roof(10*s,41,-4,4,18)
            pier(21*s,-4,1,26)
            roof(21*s,26,-4,3,10)
            box(black,16*s,24,-4,6,2,2)
            bell(16*s,14,-4,3)
            for i in range(4):
                x,z=s*(5+i*4),8+(i%2)*5
                box(stone,x,0,z,2,2,1)
                box(ash,x,2,z,1,4+i,1)
                box(pearl,x,5+i,z+1,0,5,0)
                box(pearl,x,7+i,z+1,1,1,0)
                at(x,7+i,z+1,moon)
            beam(brass,(s*10,39,-1,1),(0,48,-1,1))
        box(black,0,37,-4,10,3,3)
        bell(0,18,-4,7)
        box(gem,0,45,-1,1,5,1)
        box(moon,0,47,1,0,2,1)
    elif n==2:
        # Long sealed sarcophagus with winged death mask.
        box(black,0,0,0,18,3,14)
        box(stone,0,3,-2,15,16,11)
        box(jet,0,3,10,5,13,1)
        for s in (-1,1):
            for x in (7,14):
                pier(s*x,12,2,21)
            for z in (-12,0):
                pier(s*16,z,1,21)
            lamp(s*11,3,15,1)
            box(brass,s*4,4,12,0,11,0)
            beam(gold,(s*4,14,12,0),(0,18,12,0))
        for i in range(10):
            box(black if i%3==0 else dusk,0,19+i,0,19-i,1,15-i)
            box(brass,0,19+i,16-i,19-i,1,0)
        for s in (-1,1):
            for i in range(5):
                beam(pearl if i%2 else ash,(s*4,31,0,2),
                     (s*(13+i),32+i*2,-2,1),(s*(15+i*2),34+i*3,-3,0))
        box(pearl,0,29,2,5,9,4)
        box(pearl,0,26,3,3,4,3)
        for s in (-1,1):
            box(jet,s*3,32,6,1,3,0)
            at(s*3,33,6,moon)
        box(jet,0,30,6,0,2,0)
    elif n==3:
        # A tall masked lamplighter, walking stick and a raised street lantern.
        for s in (-1,1):
            beam(black,(s*5,3,0,3),(s*3,22,0,3))
            box(ash,s*5,0,2,3,3,5)
        for y in range(12,40):
            w=6+max(0,(25-y)//3)
            box(dusk,0,y,0,w,1,5)
            for s in (-1,1):
                at(s*(w-2),y,6,brass)
            at(0,y,6,gold if y%4==0 else wine)
        beam(black,(-6,36,0,3),(-12,25,1,2),(-16,30,5,2))
        beam(brass,(-16,0,5,0),(-16,38,5,0))
        lamp(-16,39,5,1)
        beam(wine,(6,36,0,3),(11,31,1,2),(17,40,3,2))
        box(pearl,17,40,3,1,3,1)
        box(brass,18,31,4,0,13,0)
        lamp(18,20,4,3)
        box(jet,0,39,0,5,9,4)
        for s in (-1,1):
            box(moon,s*3,43,5,1,1,0)
        beam(brass,(0,45,5,1),(0,41,10,1),(0,38,13,0))
        box(black,0,47,0,10,2,8)
        box(dusk,0,49,0,6,7,5)
        box(gold,0,50,0,6,1,5)
        box(black,0,56,0,7,1,6)
    elif n==4:
        # Twelve spectral tapers lifted above a great hanging censer.
        for s in (-1,1):
            pier(s*20,-4,2,46)
            roof(s*20,46,-4,4,14)
            beam(black,(s*20,39,-4,2),(s*16,49,-4,2),(0,59,-4,2))
            beam(brass,(s*20,40,-1,0),(s*16,50,-1,0),(0,60,-1,0))
        box(gold,0,14,-2,1,45,1)
        lamp(0,10,-2,3)
        for i in range(12):
            a=i*pi/6
            x,z=round(16*cos(a)),round(16*sin(a))
            y=24+5*(i%2)
            beam(brass,(0,18,-2,1),(x//2,19,z//2-2,1),(x,y,z-2,1))
            beam(ash,(x,y,z-2,0),(0,49,-2,0))
            box(gold,x,y,z-2,2,1,2)
            box(pearl,x,y+1,z-2,1,7,1)
            beam(moon,(x,y+9,z-2,1),(x+1,y+13,z-2,0))
        box(teal,0,0,-2,6,3,6)
        box(brass,0,3,-2,4,2,4)
        box(moon,0,5,-2,2,2,2)
    elif n==5:
        # Twin west towers, full-height nave and a luminous rose window.
        box(stone,0,0,-3,14,39,12)
        for i in range(16):
            box(dusk,0,39+i,-3,15-i,1,13)
            for s in (-1,1):
                box(brass,s*(15-i),39+i,-3,0,1,13)
        for s in (-1,1):
            pier(15*s,8,4,51)
            roof(15*s,51,8,6,25)
            pier(s*14,-12,2,35)
            roof(s*14,35,-12,4,15)
            lamp(9*s,2,13,1)
            beam(gold,(s*7,0,11,0),(s*7,13,11,0),(0,20,11,0))
        for x in range(-10,11):
            if abs(x)<7:
                box(jet,x,0,10,0,20-abs(x),0)
            for j in range(-10,11):
                r=hypot(x,j)
                if r<=10:
                    m=brass if r>=9 or abs(r-4)<.65 else moon if cos(8*atan2(j,x))>0 else gem
                    box(m,x,32+j,11,0,1,1)
        box(gold,0,54,-3,0,7,0)
        box(gold,0,58,-3,2,1,0)
    else:
        # A blade pendulum suspended between the two split watchtowers.
        for s in (-1,1):
            pier(s*18,0,3,56)
            roof(s*18,56,0,5,19)
            beam(black,(s*18,43,0,3),(s*11,57,0,3),(0,65,0,3))
            beam(brass,(s*18,43,4,1),(s*11,57,4,1),(0,65,4,1))
            lamp(s*18,19,7,2)
        roof(0,67,0,5,16)
        beam(gold,(0,59,2,1),(5,18,2,1))
        for x in range(-10,11):
            for j in range(-10,11):
                r=hypot(x,j)
                if r<=10:
                    m=gold if r>=9 else moon if r<=2 or cos(12*atan2(j,x))>.85 else jet
                    box(m,x,56+j,3,0,1,3)
            y=6+round(x*x*.06)
            box(pearl,5+x,y,2,0,3,1)
            box(teal,5+x,y+3,2,0,10-abs(x)+1,1)
        box(gem,5,14,2,2,5,2)
        box(moon,5,15,5,1,3,0)

    for (x,y,z),m in vox.items():
        for _ in range(turn):
            x,z=-z,x
        put(cx+x,70+y,cz+z,m)

