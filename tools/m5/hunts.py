"""Six Valthera hunting lands. No entity blocks, scripted interactions or loot."""
from math import hypot, sin, pi


# Anchor, axes for local right and back, plaza elevation, width, depth.
sites=[(0,-109,-1,0,67,12,11),(364,39,0,-1,66,18,11),
       (-286,-60,-1,0,68,16,11),(-188,536,0,1,66,10,10),
       (-570,-162,0,1,72,15,13),(-13,-599,-1,0,75,23,11)]
def reserved(x,z,r=0):
    return any(abs(x-a)<=r+(w if u else d) and abs(z-b)<=r+(d if u else w)
               for a,b,u,v,y,w,d in sites)

def grade_sites(height,X,Z,protected,district,ramp):
    # A sheltered inlet and a spur of land facing the ruined gallery.
    water=((X-417)/58)**2+((Z-22)/88)**2
    usable=(district==0)&~protected
    bay=usable&(water<1.3)
    height[bay]=height[bay]+(55-height[bay])*ramp((1.3-water[bay])/.68)
    for a,b,u,v,y,w,d in sites:
        wx,wz=(w,d) if u else (d,w)
        r0,r1=b+1250-wz-22,b+1250+wz+23
        c0,c1=a+1250-wx-22,a+1250+wx+23
        s=(slice(r0,r1),slice(c0,c1))
        import numpy as np
        t=np.maximum(abs(X[s]-a)-wx,abs(Z[s]-b)-wz)
        assert usable[s][t<=0].all(),(a,b)
        height[s]+=(y-height[s])*ramp(1-t/22)*usable[s]
        for step in range(1,42):
            for offset in range(-13,14):
                x=a+v*(d+step)+offset*u
                z=b-u*(d+step)+offset*v
                ij=z+1250,x+1250
                if not usable[ij]:continue
                target=max(65,y-int(step*.84))
                factor=ramp((14-abs(offset))/9)*ramp((42-step)/12)
                height[ij]+=(target-height[ij])*factor

stone='stone_bricks'
moss='mossy_stone_bricks'
post='dark_oak_log'
wood='spruce_planks'
slate='deepslate_tiles'
rim='deepslate_bricks'
light='ochre_froglight'
copper='waxed_cut_copper'
jade='waxed_oxidized_cut_copper'
ivory='polished_diorite'
cold='sea_lantern'
ice='packed_ice'
snow='snow_block'

def build(put,ground,protected,grade):
    for idx,(a,b,ux,uz,base,w,d) in enumerate(sites):
        # Narrow approach extends to the interior edge of the clearing.
        for step in range(33):
            for side in range(-3,4):
                x=a+uz*(d+step)+side*ux
                z=b-ux*(d+step)+side*uz
                m='cobblestone' if abs(side)==3 else 'stone_bricks' if idx in (1,2,5) else 'packed_mud'
                if (x+3*z)%7==0:m='gravel'
                if step<22 or abs(side)<=2-(step-22)//4:put(x,ground(x,z),z,m)
        def putlocal(u,h,v,m):
            assert abs(u)<=w and abs(v)<=d
            x,z=a+ux*u-uz*v,b+uz*u+ux*v
            assert (x,z) not in protected and ground(x,z)==base,(idx,x,z)
            put(x,base+h,z,m)
        def box(l,r,lo,hi,near,far,m):
            for u in range(l,r+1):
                for v in range(near,far+1):
                    for h in range(lo,hi+1):putlocal(u,h,v,m)
        def pin(u,v,lo,hi,m):box(u,u,lo,hi,v,v,m)
        def pillar(u,v,r,h,m,trim):
            box(u-r,u+r,1,h,v-r,v+r,m)
            for k in (1,2,h-1,h):box(u-r-1,u+r+1,k,k,v-r-1,v+r+1,trim)
        def hip(u,v,y,r,roof):
            for k in range(r+1):
                side=r-k
                box(u-side,u+side,y+k,y+k,v-side,v+side,roof if k else rim)
            pin(u,v,y+r+1,y+r+2,copper)
            putlocal(u,y+r+3,v,light)
        def banner(u,v,h,col):
            box(u-2,u+2,h,h,v,v,post)
            for i in range(-1,2):
                pin(u+i,v,h-6+abs(i),h-1,col)
                putlocal(u+i,h-2-abs(i),v,'yellow_wool')
        if idx==0:
            # Timber signal station, enclosed beacon and split log skids.
            for u in (-4,4):
                for v in (-4,4):
                    pillar(u,v,1,18,post,stone)
                    for k in range(1,8):
                        putlocal(u+(k if u<0 else -k),6+k,v,wood)
            for k in (5,14,19):box(-6,6,k,k,-6,6,wood)
            for u in (-5,5):
                for v in (-5,5):pin(u,v,20,24,post)
            box(-2,2,20,22,-2,2,light)
            hip(0,0,25,7,jade)
            banner(0,-7,19,'blue_wool')
            for u in (-10,9):
                for v in range(-6,1):
                    for k in range(3):
                        for dx in range(3-k):putlocal(u+dx,k+1,v,'spruce_log[axis=z]')
            for k in range(5):box(-2,2,1,k+1,-11+k,-11+k,wood)
        if idx==1:
            # Broken tidal basilica with a sun wheel and rubble on the wet side.
            for i,u in enumerate((-15,-9,-3,3,9,15)):
                h=[5,14,19,19,14,8][i]
                pillar(u,0,1,h,moss if i%2 else stone,rim)
                if i in (1,2,3,4):
                    pin(u,-2,4,h-3,ivory)
                    putlocal(u,6,-2,light)
                if i in (1,2,3):box(u,u+6,h-2,h,-1,1,stone)
                for j in range(3):box(u-1,u+1,1,3-j,3+2*j,4+2*j,moss)
            for u in range(-10,11):
                for k in range(-10,11):
                    r=hypot(u,k)
                    if 7.6<r<9.4 or (r<8 and (min(abs(u),abs(k))==0 or abs(u)==abs(k))):
                        box(u,u,20+k,20+k,-3,-2,copper if r>7 else jade)
            box(-1,1,19,21,-4,-2,light)
            for i in range(-18,19):
                for j in range(-9,-3):
                    if (i+j)%4!=0:putlocal(i,0,j,moss if i*j%3==1 else stone)
        if idx==2:
            # Tomb vestibule. Deep, open niche and stone ossuary wings.
            for k,r in enumerate((13,12,11)):
                box(-r,r,k+1,k+1,-10+k,8,rim if k==0 else stone)
            box(-10,10,4,12,-5,7,moss)
            box(-4,4,4,10,-5,4,'air')
            for u in (-9,-5,5,9):
                pillar(u,-6,1,14,stone,slate)
                pin(u,-8,7,11,'chiseled_stone_bricks')
                putlocal(u,8,-9,cold)
            for k in range(8):
                r=12-k
                box(-r,r,13+k,13+k,-8,8,slate if k%2==0 else rim)
            for u in (-14,14):
                pin(u,0,1,11,rim)
                box(u-2,u+2,8,8,0,0,ivory)
                putlocal(u,12,0,cold)
            for u in range(-4,5):
                for k in range(13,21):
                    if abs(u)+abs(k-17)<=4:putlocal(u,k,-9,ivory if u==0 or k==17 else slate)
            for u in (-3,3):pin(u,3,4,7,cold)
        if idx==3:
            # Harbour light. Octagonal batter, alternating limewash and copper courses.
            for h in range(1,34):
                r=7 if h<5 or 24<=h<=25 else 6 if h<12 else 5 if h<24 else 4
                for i in range(-r,r+1):
                    for j in range(-r,r+1):
                        dist=max(abs(i),abs(j),.72*(abs(i)+abs(j)))
                        if dist>r:continue
                        m=stone if h<5 else 'calcite' if h<24 else light
                        if h in (5,11,12,18,19,24,25,33):m=copper if h%2 else rim
                        if h>25 and i*j==0:m=post
                        if abs(i)<=1 and j==-r and h in (8,9,15,16,21,22):m=light
                        putlocal(i,h,j,m)
            hip(0,0,34,6,jade)
            for i in (-9,9):
                pin(i,-4,1,6,post)
                putlocal(i,7,-4,'lantern')
        if idx==4:
            # Snowbound mercenary hall, steep roof and twin hearths.
            box(-11,11,1,10,-7,7,wood)
            box(-10,10,1,9,-6,6,'air')
            box(-2,2,1,6,-7,-7,'air')
            for u in (-10,-4,4,10):
                pin(u,-8,1,12,post)
                for h in (2,8,11):putlocal(u,h,-9,copper)
            for u in range(-14,15):
                top=24-abs(u)
                if abs(u)<=11:box(u,u,11,top,-7,7,wood)
                box(u,u,top,top+1,-10,10,slate)
                box(u,u,top+2,top+2,-9,9,snow)
                putlocal(u,top+1,-11,post)
            for s in (-1,1):
                box(7*s-1,7*s+1,4,7,-7,-7,light)
                box(8*s-1,8*s+1,1,22,3,5,stone)
                box(8*s-1,8*s+1,23,23,3,5,rim)
                pin(3*s,-9,4,6,post)
                putlocal(3*s,7,-9,'lantern')
                for k in range(10):putlocal(s*(k-4),12+k,-8,ice)
            banner(0,-9,11,'cyan_wool')
        if idx==5:
            # Ancient alphabet inscribed in a pass between two basalt needles.
            for s in (-1,1):
                for u in (11,19):
                    top=37 if u==11 else 24
                    for h in range(top):
                        r=3 if h<top-7 else (top-h)//2
                        box(u*s-r,u*s+r,h+1,h+1,-r,r,'polished_basalt' if h%9 else rim)
                    for k in range(17):
                        dx=round(2*sin(k*pi/8))
                        putlocal(u*s+dx,6+k,-4,ice if k%4 else cold)
            for u in range(-11,12):
                h=26-(u*u)//12
                box(u,u,h,h+3,-2,2,slate)
                box(u,u,h,h,-3,3,jade)
                if u%3==0:putlocal(u,h+2,-3,cold)
            for k in range(9):
                r=min(k,8-k)
                box(-r,r,25+k,25+k,-4,-2,cold if k==4 else ice)
        print('district',idx+1,a,b)
