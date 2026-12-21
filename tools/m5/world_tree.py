"""The heart of Aethelgard. Local Y is relative to the walkway."""
from math import sin,cos,pi,ceil,sqrt
from random import Random
from functools import lru_cache

@lru_cache(None)
def ball(n):
    r=n//2
    return [(i,j,k) for i in range(-r,r+1) for j in range(-r,r+1) for k in range(-r,r+1)
        if 4*(i*i+j*j+k*k)<=n*n]

def grow(put,get,protected):
    rng=Random(7301)
    wood='dark_oak_wood'
    sap='stripped_spruce_wood'
    vein='spruce_wood'
    gold='gold_block'
    fire='ochre_froglight'
    def pos(x,y,z):return x+5,y+70,z-52
    def block(x,y,z,m):
        a,b,c=pos(x,y,z)
        if b>159 or (b<80 and (protected(a,c) or abs(x)<7 or c>-37 and abs(a)>18)):return
        if b<112 and c<-69 and abs(a)>19:return
        put(a,b,c,m)
    def branch(m,*nodes):
        for p,q in zip(nodes,nodes[1:]):
            n=max(abs(a-b) for a,b in zip(p[:3],q[:3]))*2
            for i in range(n+1):
                x,y,z,d=[round((a+(b-a)*i/n)*s) for a,b,s in zip(p,q,(1,1,1,2))]
                for a,b,c in ball(d):block(x+a,y+b,z+c,m)
    for s in [-1,1]:
        branch(wood,(s*16,-2,0,10),(s*16,11,0,8),(s*12,22,0,8),(s*4,33,-1,10),
               (s*-4,46,-3,9),(s*-3,59,0,5),(s*4,77,0,2))
        for i in range(9):
            t=2*pi*i/9
            a=cos(t);b=sin(t)
            branch(vein if i%2==0 else wood,
                   (s*round(16+a*18),-1,round(19*b),2),(s*round(16+a*13),4,round(13*b),3),
                   (s*round(16+a*7),13,round(7*b),3),(s*round(11+a*6),24,round(6*b),3),
                   (s*round(4+cos(t+.6)*8),34,round(sin(t+.6)*8),2),(s*round(-4+b*7),47,round(-a*8),2))
        branch(sap,(s*31,0,10,1),(s*22,7,9,1.5),(s*18,17,9,1),(s*10,28,9,1),(s*9,38,7,1),(s*18,45,4,1))
        branch(wood,(s*10,28,4,6),(s*23,34,8,5),(s*36,36,14,4),(s*48,44,18,2),(s*55,55,20,1))
        branch(vein,(s*15,26,8,3),(s*24,32,12,2),(s*39,35,17,1),(s*48,43,20,1))
        branch('dark_prismarine',(s*10,6,7,1.5),(s*10,15,7,1.5),(s*7,22,7,1.5),(0,30,8,1.5))
        branch(gold,(s*10,6,9,.5),(s*10,15,9,.5),(s*7,22,9,.5),(0,30,10,.5))
        branch(gold,(0,31,11,1),(s*8,38,11,1),(s*7,45,11,1),(0,54,11,1))
        branch('calcite',(s*6,34,10,1),(s*14,39,10,1),(s*19,46,10,1))
        for i in range(3):
            branch(gold if i==0 else 'waxed_exposed_cut_copper',(s*(12+i*2),3,11,.6),(s*(13+i*2),10,11,.6),(s*(10+i*3),19,11,.6),(s*(11+i*3),25,11,.6),(s*(18+i*3),31,14,.6))
        for a,b,c in ball(3):block(s*13+a,10+b,11+c,fire)
    # Glowing fruit set into the fork, with a small pendant beneath.
    for x in range(-6,7):
        for y in range(32,53):
            q=abs(x)+abs(y-42)*.62
            if q>5.8:continue
            for z in range(7,18-int(q*.65)):
                block(x,y,z,'sea_lantern' if q<3.65 else 'prismarine_bricks' if x<0 else 'waxed_oxidized_copper')
    branch(gold,(0,29,8,.5),(0,19,8,.5))
    for y in range(13,22):
        for a,b,c in ball(4-abs(y-17)):block(a,y,8+c,fire if abs(y-17)<3 else gold)
    leaves=[m+'_leaves[persistent=true]' for m in ('spruce','dark_oak','oak','flowering_azalea','azalea','cherry')]
    def tuft(x,y,z,r,pink):
        for i in range(-r,r+1):
            for k in range(-r,r+1):
                q=(i*i+k*k)/(r*r)+.08*sin(i*.81+k*.27)+.08*cos(k*.84)
                if q>=1:continue
                h=round(.49*r*sqrt(1-q))
                for b in range(-h,h+1):
                    a,j,c=pos(x+i,y+b,z+k)
                    if j>159 or get(a,j,c):continue
                    col=(0 if b<0 else 1 if b<h*.7 else 3) if pink==0 else (1 if b<0 else 2 if b<h*.6 else 4) if pink==1 else (3 if b<-.5*h else 5)
                    block(x+i,y+b,z+k,leaves[col])
    for layer,(count,reach,level) in enumerate([(12,55,46),(10,42,61),(7,23,73),(3,9,80)]):
        for i in range(count):
            t=i*2*pi/count+layer*.63+rng.uniform(-.14,.14)
            if layer==0 and .80<t<2.26:continue
            if layer==1 and 1.15<t<1.98:continue
            def pt(dist,h,offset=0):return (round(dist*cos(t+offset)),h,round(dist*.67*sin(t+offset)))
            r=reach+rng.randint(-5,6)
            y=level+rng.randint(-4,3)
            tip=pt(r,y)
            elbow=pt(round(r*.65),y-10,.17)
            branch(wood,(0,y-21,0,6),(*pt(round(r*.36),y-12,.28),4),(*elbow,3),(*pt(r-3,y-7),2),(*tip,1))
            for side in [-1,0,1]:
                end=pt(r+rng.randint(-6,5),y+rng.randint(-4,3),side*.23)
                branch(vein,(*elbow,2),(*end,1))
                tuft(*end,rng.randint(8,13),2 if (i+layer*3)%5==1 or layer==3 else (layer+i)%2)
                x,h,z=end
                if z<-14 or abs(x)<12:continue
                for dx in (-5,0,4):
                    u=x+dx
                    v=z+4
                    k=h
                    while k>19 and get(*pos(u,k,v)):k-=1
                    if k==h or k<21:continue
                    n=rng.randint(6,18)
                    for j in range(n):
                        if get(*pos(u,k-j,v)):break
                        block(u,k-j,v,fire if j==n-1 else gold if j==n-2 else 'chain' if dx==0 else leaves[1])
