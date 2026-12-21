"""Small biotope clusters on unoccupied slopes, never in an encounter footprint."""
import random,math
from hunts import sites,reserved
def build(put,ground,protected,district,vox,x0,z0,y0,grade):
    rng=random.Random(386211)
    for region,(cx,cz) in enumerate([zone['center'] for zone in grade['zones']]):
        ax,az,u,v,y,w,d=sites[region]
        def road(x,z):
            across=(x-ax)*u+(z-az)*v
            length=(x-ax)*v-(z-az)*u
            return abs(across)<=5 and 0<=length<=d+42
        def clear(x,z):
            if protected[z-z0,x-x0] or district[z-z0,x-x0] or reserved(x,z,1) or road(x,z):return False
            if region==3 and (x>=-65 or z>=565):return False
            k=ground(x,z)
            return 63<=k<=109 and not vox[k+1-y0:k+17-y0,z-z0,x-x0].any()
        n=0
        for trial in range(460):
            x,z=cx+rng.randrange(-94,95),cz+rng.randrange(-94,95)
            if math.hypot(x-cx,z-cz)>95 or not clear(x,z):continue
            if region in (0,4) and rng.random()<.45 and all(clear(x+i,z+j) for i in range(-3,4) for j in range(-3,4)):
                h=rng.randint(9,16)
                base=ground(x,z)
                for k in range(4,h+1):
                    r=max(0,min(3,(h+2-k)//3+(k%3==0)))
                    for i in range(-r,r+1):
                        for j in range(-r,r+1):
                            if abs(i)+abs(j)>r+1:continue
                            m='snow_block' if region==4 and k%3==1 else 'spruce_leaves[persistent=true]'
                            if ground(x+i,z+j)<base+k:put(x+i,base+k,z+j,m)
                for k in range(1,h):put(x,base+k,z,'spruce_log')
            else:
                size=rng.randrange(1,4)
                m=rng.choice([['moss_block','oak_leaves[persistent=true]','mossy_cobblestone'],
                              ['cracked_stone_bricks','mossy_stone_bricks','moss_block'],
                              ['mossy_stone_bricks','andesite','oak_leaves[persistent=true]'],
                              ['andesite','moss_block','cobblestone'],
                              ['snow_block','packed_ice','spruce_leaves[persistent=true]'],
                              ['snow_block','polished_basalt','tuff']][region])
                for i in range(-size,size+1):
                    for j in range(-size,size+1):
                        k=size-abs(i)-abs(j)+rng.choice((0,0,1))
                        if k<=0 or not clear(x+i,z+j):continue
                        for t in range(1,k+1):
                            put(x+i,ground(x+i,z+j)+t,z+j,'snow_block' if region>=4 and t==k else m)
            n+=1
        print('verge',region+1,n)
