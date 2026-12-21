"""Guide lights outside the whole travel envelope. One, two or three pennant bars per level band."""
from math import hypot

def build(put,ground,grade,district,protected,vox,palette,x0,z0,y0):
    import hunts
    locations=[]
    def open_site(a,b):
        if hunts.reserved(a,b,4):return False
        if 14<a<177 and 106<b<258 or -178<a<-12 and 440<b<665:return False
        if any(hypot(a-i,b-j)<28 for i,j in locations):return False
        for zone in grade['minis']+[grade['guardian']]:
            x,_,z=zone.get('boss') or zone['center']
            if hypot(a-x,b-z)<103:return False
        for i in range(a-2,a+3):
            for j in range(b-2,b+3):
                if district[j-z0,i-x0] or protected[j-z0,i-x0]:return False
                g=ground(i,j)
                if not 64<=g<=68 or vox[g+1-y0:g+10-y0,j-z0,i-x0].any():return False
        return True
    for n,route in enumerate(grade['roads_xz'],1):
        if n in (13,17,18,19,20,21,22,27):continue
        tier=1 if n in (1,2,10,11) else 2 if n in (3,4,7,12) else 3
        cloth=['blue_wool','cyan_wool','red_wool'][tier-1]
        if n==16:cloth='yellow_wool'
        for (a,b),(c,d) in zip(route,route[1:]):
            u,v=c-a,d-b
            length=hypot(u,v)
            for k,s in enumerate(range(24,int(length)-8,48)):
                side=(-1)**k
                for off in (9,-9,11,-11,13,-13):
                    i,j=round(a+(s*u-side*off*v)/length),round(b+(s*v+side*off*u)/length)
                    if open_site(i,j):break
                else:continue
                locations.append((i,j))
                h=ground(i,j)
                for dx,dz in ((0,0),(1,0),(-1,0),(0,1),(0,-1)):
                    for k in range(ground(i+dx,j+dz)+1,h+2):
                        put(i+dx,k,j+dz,'mossy_stone_bricks' if dx or dz else 'chiseled_stone_bricks')
                for k in range(2,8):put(i,h+k,j,'dark_oak_log' if k!=6 else 'waxed_cut_copper')
                put(i,h+8,j,'lantern')
                dx,dz=(1,0) if abs(u)<abs(v) else (0,1)
                for t in (1,2):
                    put(i+t*dx,h+7,j+t*dz,'stripped_spruce_log[axis=x]' if dx else 'spruce_log[axis=z]')
                    for k in range(1,5):
                        put(i+t*dx,h+7-k,j+t*dz,'white_wool' if t==2 and k<=tier else cloth)
    print('route standards',len(locations))
