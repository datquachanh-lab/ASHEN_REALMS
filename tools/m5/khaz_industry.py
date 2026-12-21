"""Suspended ore skips, ore seams, wayfinding and the exchange floor."""
import math

def build(put,d,sites,blocked,g,offset):
    black='polished_blackstone_bricks'
    brass='waxed_cut_copper'
    beam='stripped_dark_oak_wood'
    light='ochre_froglight'
    for a in range(-51,52):
        for b in range(-62,60):
            r=math.hypot(a,b)
            t=math.atan2(b,a)
            octagon=max(abs(a),abs(b),.714*(abs(a)+abs(b)))
            m=None
            if octagon<24:
                m='polished_deepslate'
                if r<12:m='polished_andesite'
                if abs(math.sin(4*t))*r<1.2 or 17<r<19:m='stone_bricks'
                if abs(r-(14+2*(math.cos(t*16)>0)))<.8 or abs(r-9)<.75:m='gold_block'
                if r<6:m='quartz_block' if abs(a)+abs(b)<5 else black
                if 21<octagon<23:m=black
                if r>18 and abs(math.sin(t*4))*r<1:m='gold_block'
            elif abs(a)<9 and b<-20:
                m='deepslate_tiles' if abs(a)>6 else 'polished_andesite'
                if abs(a)==6 or (abs(a)<4 and (abs(a)-b)%12==0):m='gold_block'
            if m:put(a,61,b,m)
    for n,area in enumerate(d['zones']):
        x,z=area['center']
        tx,tz=sites[n+1]
        length=math.hypot(tx-x,tz-z)
        u,v=(tx-x)/length,(tz-z)/length
        def point(i,j):return round(x+u*j-v*i),round(z+v*j+u*i)
        cold=n in (1,4)
        lamp='sea_lantern' if cold else light
        gem=['granite','amethyst_block',brass,'coal_block','lapis_block','iron_block'][n]
        # Inlaid forks point toward the landmark. No lighting on protected floors.
        for a in range(-49,50):
            for b in range(-49,50):
                along=a*u+b*v
                side=abs(b*u-a*v)
                if a*a+b*b>48**2 or side<4 or along<0:continue
                q=side-(6+1.8*math.sin(along/6)) if n in (0,3) else side-6
                if abs(q)<.6:put(x+a,61,z+b,black if n!=3 else 'granite')
                elif 0<q<2.1 and (int(along)+n)%7<3:put(x+a,61,z+b,'calcite' if cold else 'gold_block')
                elif 3<q<12 and abs(along-24)<14:
                    r=math.hypot(q-7,along-24)
                    if abs(r-(5+1.3*math.cos(math.atan2(along-24,q-7)*(n+3))))<.7:put(x+a,61,z+b,'chiseled_stone_bricks')
        def stamp(i,h,j,mat):
            a,b=point(i,j)
            if h<=12 and blocked(a,b):return
            put(a,h+62,b,mat)
        def cube(i,h,j,w,t,depth,mat):
            for di in range(-w,w+1):
                for dj in range(-depth,depth+1):
                    for k in range(h,h+t):stamp(i+di,k,j+dj,mat)
        # A cable carries ore across the approach instead of through the line of attack.
        span=49
        height=(34,29,31,34,26,38)[n]
        j=28
        for sign in (-1,1):
            for p in range(49,74):
                if all(not blocked(*point(sign*p+i,j+k)) for i in range(-3,4) for k in range(-3,4)):
                    break
            else:raise ValueError(('no base',n,sign))
            a,b=point(sign*p,j)
            top=max(int(g[b+offset+k,a+offset+i])-62 for i in range(-3,4) for k in range(-3,4))
            height=max(height,top+15)
            if sign<0:left=-p
            else:right=p
        height=min(height,76)
        for i in (left,right):
            for k in range(-15,height+5):
                w=3 if k<5 else 2 if k%9==0 or k>=height else 1
                cube(i,k,j,w,1,w,black if k<5 else brass if w>1 else beam)
                if k>4 and k%9==1:cube(i,k,j,1,1,1,lamp)
            cube(i,height+5,j,1,2,1,lamp)
        def line(i):return height-round(6*(1-((2*i-left-right)/(right-left))**2))
        for i in range(left,right+1):
            cube(i,line(i),j,0,2,1,black)
        for i in (-28,-17,22,33):
            h=line(i)
            cube(i,h-4,j,0,5,1,'chain')
            cube(i,h-5,j,3,1,2,brass)
            cube(i,h-8,j,2,3,2,black)
            cube(i,h-7,j,1,1,2,gem)
            cube(i,h-9,j,1,1,1,lamp)
        for i in (-1,1):
            for j1 in (8,22,39):
                a,b=point(i*10,j1)
                if blocked(a,b):continue
                for k,m in enumerate((black,brass,lamp,black)):put(a,62+k,b,m)
