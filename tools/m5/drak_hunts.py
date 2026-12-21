"""Bone trails of Drak'Gor. +Z local faces the viewer."""
from math import hypot,cos,sin,pi,atan2
from random import Random
bone='bone_block'
ivory='calcite'
tooth='quartz_block'
dark='dark_oak_wood'
hide='red_terracotta'
blood='red_wool'
ash='polished_blackstone_bricks'
amber='shroomlight'
lamp='ochre_froglight'

def build(put,n,cx,cz,target):
    rng=Random(764+n)
    # Quarter turns preserve contiguous ribs and stair-stepped patterns.
    dx,dz=target[0]-cx,target[1]-cz
    turn=round(atan2(-dx,dz)/(pi*.5))%4
    def at(x,h,z,m):
        for _ in range(turn):x,z=-z,x
        assert abs(x)<=25 and abs(z)<=25 and 0<=h<=72
        put(cx+x,h+66,cz+z,m)
    def box(m,x,y,z,r,h,d):
        for i in range(x-r,x+r+1):
            for j in range(z-d,z+d+1):
                for k in range(y,y+h):at(i,k,j,m)
    def rib(m,*p):
        for a,b in zip(p,p[1:]):
            steps=2*max(1,max(abs(u-v) for u,v in zip(a,b)))
            for t in range(steps+1):
                x,y,z,r=[round(u+(v-u)*t/steps) for u,v in zip(a,b)]
                for i in range(-r,r+1):
                    for j in range(-r,r+1):
                        s=min(r,2*r-abs(i)-abs(j))
                        for k in range(max(0,y-s),y+s+1):at(x+i,k,z+j,m)
    def stake(i,j,h):
        box(dark,i,0,j,1,h,1)
        for y in (2,h-5,h-2):box(hide,i,y,j,2,1,2)
        box(bone,i,h,j,1,3,1)
        box(tooth,i,h+3,j,0,3,0)
        box(amber,i,h-4,j+2,1,2,0)
    if n==1:
        # Scorpion tail of a forgotten giant emerging through drift sand.
        nodes=[(0,0,-6,6),(-10,6,-7,5),(-15,15,-6,4),(-14,25,-5,4),(-7,33,-3,4),(3,37,0,4),(11,34,2,3),(14,28,4,3)]
        rib(ash,*nodes)
        for x,y,z,r in nodes:
            rib('orange_terracotta',(x,y,z,r),(x,y+1,z,r))
            box(amber,x,y,z+r+1,1,1,0)
        rib(bone,(14,28,4,3),(13,22,6,2),(8,17,8,0))
        for s in (-1,1):
            rib(ash,(s*4,1,3,3),(s*12,5,9,3),(s*13,9,12,2))
            for q in (-1,1):
                rib(bone,(s*13,9,12,2),(s*13+q*4,13,12,1),(s*13+q*2,17,12,0))
    if n==2:
        # Exposed rib cage of a huge reptile, wide enough to walk through.
        rib(ivory,(0,0,-21,3),(0,18,-17,3),(0,31,-6,3),(0,27,11,3),(0,24,19,3))
        for i,j in enumerate(range(-16,17,5)):
            w=15-abs(i-3)*2
            h=30-abs(i-3)*2
            for s in (-1,1):
                rib(bone,(s*(w-3),0,j,1),(s*w,10,j,2),(s*(w-2),h-7,j,2),(s*6,h-1,j,2),(0,h,j,1))
                box('smooth_sandstone',s*(w-3),0,j,3,2,2)
            rib(tooth,(0,h,j,2),(0,h+6,j-3,0))
        box(ivory,0,20,17,6,7,5)
        for s in (-1,1):
            box(ash,s*4,22,22,1,3,0)
            box(amber,s*4,22,23,0,2,0)
            rib(tooth,(s*4,20,21,1),(s*3,14,21,0))
    if n==3:
        for s in (-1,1):
            rib(ash,(s*17,0,-1,6),(s*19,10,0,5),(s*18,16,0,4))
            rib(bone,(s*17,10,0,4),(s*13,21,0,3),(-s*5,39,1,2),(-s*10,53,0,0))
            rib(ivory,(s*18,10,0,3),(s*19,26,1,2),(s*15,36,2,0))
            rib(blood,(s*13,22,3,1),(s*8,27,4,1),(0,30,5,1))
        for h in range(17,32):
            r=min(h-17,31-h,5)
            box(dark,0,h,6,r,1,1)
            box(lamp,0,h,8,r//2,1,0)
    if n==4:
        for i,j,h in [(-12,-6,17),(11,-6,21),(0,9,13)]:
            for y in range(h):
                r=round(8*(1-y/h)**.66)
                for x in range(-r,r+1):
                    for z in range(-r,r+1):
                        if r-1.6<=hypot(x,z)<=r+.35 and (abs(x)>2 or z<=0 or y>4):
                            at(i+x,y,j+z,blood if y%6==4 else ivory if y%6==3 else 'orange_terracotta' if x*z>0 else hide)
            for s in (-1,1):
                rib(dark,(i+s*7,0,j,1),(i,h,j,1),(i-s*3,h+6,j,0))
            box(amber,i,0,j,1,3,1)
        for s in (-1,1):stake(s*17,13,26)
    if n==5:
        for i in range(9):
            r=18-i
            for a in range(-r,r+1):
                for b in range(-r,r+1):
                    if abs(a)+abs(b)<1.55*r:at(a,i,b,ash if i%3!=2 else hide)
        for s in (-1,1):
            rib(ash,(s*7,9,0,3),(s*15,23,0,3),(s*13,35,0,2),(s*6,43,0,1))
            rib(bone,(s*8,9,0,1),(s*17,22,2,1),(s*18,34,3,0))
            for h in range(10,40):
                x=round(s*min((h-10)*.6,(40-h)*.6))
                box(amber,x,h,0,1,1,1)
            stake(s*17,14,13)
        for h in range(18,33):
            r=min(h-18,32-h,4)
            box('gold_block',0,h,0,r,1,r)
            box(lamp,0,h,r+1,r//2,1,0)
        rib('gold_block',(0,31,0,0),(0,39,0,0))
    if n==6:
        for i in range(-20,21):
            h=41+round(6*cos(i/3)+3*sin(i*1.45))
            for y in range(h):
                w=round(10-5*y/h+2*sin(i*.3)+sin(y*.55))
                w=min(w,int((625-i*i)**.5)-7)
                box('red_sandstone' if y%9<3 else hide,i,y,-7,0,1,w)
                if abs(i)>4 and 6<y<h-6 and (abs(i)+y//3)%8<2:at(i,y,w-6,blood)
        for s in (-1,1):
            rib(bone,(s*13,0,3,3),(s*11,15,4,2),(s*13,25,4,1),(s*10,32,3,0))
            box(ivory,s*10,30,2,1,3,5)
            rib(ivory,(s*9,36,7,1),(s*7,29,7,1),(0,20,7,1))
            box(lamp,s*5,19,6,1,3,1)
        box(ash,0,0,3,8,16,4)
        for h in range(13):
            box(blood,0,h,8,5-h//3,1,0)
            box(amber,0,h,9,0,1,0)
        for s in (-1,1):stake(s*16,11,27)
