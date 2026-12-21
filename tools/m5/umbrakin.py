"""Umbrakin precinct. The eye seals the belfry, the east tower breaks its oath."""
from math import hypot,cos,sin,pi
ink='polished_blackstone_bricks'
night='black_concrete'
rim='crying_obsidian'
gem='amethyst_block'
veil='purple_concrete'
light='pearlescent_froglight'
silver='polished_andesite'
def build(put,protected):
    def box(x,y,z,a,b,c,m):
        for i in range(x-a,x+a+1):
            for j in range(z-c,z+c+1):
                for k in range(y,y+b):
                    assert not (70<=k<74 and protected(i,j)),(i,k,j)
                    put(i,k,j,m)
    # A carved bas-relief in front of the north dial, backed by the original bell tower.
    for x in range(-17,18):
        for h in range(-17,18):
            r=hypot(x,h)
            if r>16:continue
            lane=abs(h-abs(x)*.12)+.038*x*x
            m=ink if r>15 else gem if r>14 else night
            if lane<7.1:
                m=rim if lane>6 else veil if lane>4 else gem
                if abs(x)<4 and abs(h)<6:m=light
                if abs(x)+abs(h)*.31<1.75:m=night
            if abs(x)<=1 and 8<=abs(h)<=13:m=light if abs(h)==10 else gem
            box(x,116+h,-73,0,1,2,m)
    # Paired horned wings taper above the arcades.
    for side in (-1,1):
        for feather in range(4):
            for t in range(29-feather*3):
                x=side*(12+t)
                y=116-5*feather+round(t*t/31)
                z=-73+round(4*sin(t/10))
                box(x,y,z,1,4,1,ink)
                box(x,y+1,z+2,0,2,0,veil if feather%2 else rim)
                if t%5==1:box(x,y+2,z+2,0,1,0,gem)
        # Hanging seals frame the entrance without intruding on the street.
        for j in (39,):
            for t in range(14):
                x=side*(13-t)
                y=91+round(12*(t/13)**2)
                box(x,y,j,1,3,1,ink)
                box(x,y,j-2,0,1,0,gem)
            for h in range(70,94):
                if h<76 and any(protected(side*13+i,j+k) for i in [-1,0,1] for k in [-1,0,1]):continue
                box(side*13,h,j,1,1,1,rim if h in (76,88) else ink)
            box(side*13,92,j,1,8,1,ink)
            box(side*13,100,j,0,5,0,gem)
            box(side*13,105,j,0,1,0,light)
    # Pavement seal at spawn. Flat masonry on all route cells.
    for x in range(-20,21):
        for z in range(-20,21):
            r=hypot(x,z)
            if abs(r-18)<.85 or abs(abs(z)+x*x*.05-8)<.78:put(x,69,z,'chiseled_deepslate')
            if abs(hypot(x,z)-6)<.7 or abs(x)+abs(z)*.5<2:put(x,69,z,'polished_andesite')
    box(-24,69,12,1,1,1,ink)
    put(-24,70,12,'lectern[facing=east,has_book=false,powered=false]')
    # East campanile. Two independent interaction blocks on one vertical axis.
    def p(x,y,z,m):put(132+x,y,80+z,m)
    for x in range(-8,9):
        for z in range(-8,9):
            r=max(abs(x),abs(z))
            p(x,69,z,ink if r>=7 else silver)
            if r==8:
                for y in range(70,104):
                    if abs(x)<=2 and z==8 and y<=76:continue
                    if abs(x+z)%4 in (1,3) and 76<=y<=91 and y%6<4:continue
                    p(x,y,z,rim if y%9==0 else ink)
            if r<=3:p(x,93,z,ink)
            if r<=6:p(x,101,z,ink)
            if r<8 and r>=4 and z>=-6 and z<=-4 and abs(x)<=5:p(x,93,z,ink)
            if r<=6 and x in (-5,5) and z in (-5,5):
                for y in range(70,104):p(x,y,z,rim if y%6==1 else ink)
            if r<=8:
                for y in range(103,106+(8-r)*2):p(x,y,z,veil if y==105+(8-r)*2 else ink)
    # Start beside the entrance and ascend east, north, west, then south.
    route=[(6,6-i) for i in range(12)]+[(6-i,-6) for i in range(12)]+[(-6,-6+i) for i in range(12)]+[(-6+i,6) for i in range(7)]
    for i,(x,z) in enumerate(route):
        h=69+i*24//42
        for u,w in [(x,z),(x+(x==6)-(x==-6),z+(z==6)-(z==-6))]:
            for y in range(75 if z==6 and abs(x)<=2 else 70,h+1):p(u,y,w,'deepslate_tiles')
            p(u,h,w,light if i%6==0 else silver)
            for y in range(h+1,h+5):p(u,y,w,'air')
    for z in range(3,7):
        for x in ((0,1) if z==6 else (-1,0,1)):p(x,93,z,silver)
    for y in (73,81,89,97):
        for s in (-1,1):p(s*4,y,0,light)
    p(0,70,0,'soul_lantern[hanging=false,waterlogged=false]')
    p(0,94,0,'bell[attachment=floor,facing=north,powered=false]')
    p(0,122,0,light)
    return [(132+x,70+i*24//42,80+z) for i,(x,z) in enumerate(route)]
