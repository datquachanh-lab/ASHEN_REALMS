"""Dawnwatch. Keep all player services on the open side of the guild arcades."""
from math import hypot,atan2,cos

stone='stone_bricks'
ash='polished_andesite'
ivory='polished_diorite'
trim='deepslate_bricks'
slate='deepslate_tiles'
bronze='waxed_cut_copper'
verd='waxed_oxidized_cut_copper'
gold='gold_block'
glow='ochre_froglight'
post='dark_oak_log'
oak='spruce_planks'
blue='blue_wool'
cloth='yellow_wool'

def build(put):
    def box(a,b,c,d,e,f,m):
        for x in range(a,d+1):
            for z in range(c,f+1):
                for y in range(b,e+1):put(x,y,z,m)
    def line(x,z,lo,hi,m):box(x,lo,z,x,hi,z,m)
    def paving(x,z):
        r=hypot(x-95,z-175)
        theta=atan2(z-175,x-95)
        if max(abs(x-95),abs(z-175))<=1 or max(abs(x-95),abs(z-212))<=1:return gold
        if abs(r-11)<.53 or abs(r-20)<.55:return trim
        if abs(r-10)<.52:return bronze
        if r<10:
            if r<4.4+4.6*(abs(cos(4*theta))**8):return gold if min(abs(x-95),abs(z-175))==0 else bronze
            return slate
        if abs(r-12)<.54:return ivory
        if 159<z<209 and min(abs(x-95),abs(z-175),abs(z-195))==4:return ash
        if 203<=z and abs(x-95) in (4,5):return bronze if abs(x-95)==4 else trim
        if 130<=z<157 and abs(x-95)==5:return bronze
        if z>222 and abs(x-103)==5:return bronze
        return (stone,ash,stone,stone,'andesite','andesite',stone)[(x*31+x*z*17+z*53)%7]
    for x in range(27,164):
        for z in range(122,247):
            if 34<=x<=156 and 128<=z<=238 or abs(x-(95 if z<175 else 103))<=6:
                put(x,65,z,paving(x,z))

    def turret(cx,cz,r,h,roof,spire):
        # Octagonal masonry, fluted buttresses and double eaves.
        for a in range(-r-2,r+3):
            for b in range(-r-2,r+3):
                x,z=cx+a,cz+b
                d=max(abs(a),abs(b),.72*(abs(a)+abs(b)))
                edge=min(abs(a),abs(b))
                if d<=r+1:
                    for k in range(1,h+1):
                        cornice=k in (1,2,h-3,h-1,h)
                        rib=edge==0 or abs(a)==abs(b)
                        if d>r and not (cornice or rib):continue
                        if d<r-1 and not cornice:continue
                        m=trim if cornice else ivory if rib else stone
                        if k in (3,h-2):m=bronze
                        if edge==2 and k%9 in (5,6,7) and 4<=k<h-3:m=glow if k%9==6 else 'orange_stained_glass'
                        put(x,65+k,z,m)
                for k in range(spire):
                    size=round((r+2)*(1-k/spire)**1.5)
                    if d>size:continue
                    m=bronze if k in (1,spire-2) or edge==0 else trim if k==0 else roof
                    put(x,66+h+k,z,m)
        top=66+h+spire
        line(cx,cz,top,top+2,bronze)
        put(cx,top+3,cz,glow)
        for i in range(1,6):
            put(cx+i,top+1-(i//4),cz,blue)
            put(cx+i,top-(i//4),cz,cloth if i in (2,3) else blue)

    def wall(cx,cz,dx,dz,count):
        for k in range(count+1):
            x,z=cx+dx*k,cz+dz*k
            for a in (-1,0,1):
                u,v=x+a*dz,z+a*dx
                line(u,v,66,72,stone if a else 'cobblestone')
                put(u,66,v,trim)
                put(u,72,v,ash)
                if a and k%4<2:put(u,73,v,stone)
            if k%8==4:
                for a in (-2,2):
                    u,v=x+a*dz,z+a*dx
                    line(u,v,66,73,trim)
                    put(u,73,v,bronze)
                    put(u,74,v,'lantern')
    for x in (34,156):
        wall(x,128,0,1,110)
        for z in (128,238):turret(x,z,6,16,verd,13)
        for z in (155,211):turret(x,z,4,11,slate,8)
    for z,c,sgn in [(128,95,1),(238,103,-1)]:
        wall(40,z,1,0,c-53)
        wall(c+13,z,1,0,137-c)
        for side in (-1,1):
            turret(c+side*14,z,6,22 if sgn==1 else 18,verd,15)
            x=c+side*14
            for i in range(-2,3):
                line(x+i,z+sgn*8,72+abs(i),81,blue)
                for t in (78-abs(i),74+abs(i)):put(x+i,t,z+sgn*8,cloth)
                put(x+i,82,z+sgn*8,post)
                put(x+i,82,z+sgn*7,post)
        for i in range(-9,10):
            low=79-(i*i//10)
            for j in range(-3,4):
                line(c+i,z+j,low,83,stone)
                put(c+i,low,z+j,ivory)
                put(c+i,83,z+j,trim)
                if abs(j)==3 and i%3:put(c+i,84,z+j,stone)
        # Solar seal is readable above the arch from both roads.
        for i in range(-4,5):
            for k in range(-4,5):
                d=abs(i)+abs(k)
                if d<=4:
                    for sign in (-1,1):
                        put(c+i,82+k,z+sign*4,bronze if d==4 else glow if not d else gold if i*k==0 else blue)

    def hall(front,mid,sign,span,rise,roof,emblem):
        def p(u,y,v,m):put(front+sign*u,y,mid+v,m)
        # Gable faces the square. Recessed arcade, lit clerestory, exposed truss.
        for u in range(-2,18):
            for v in range(-span-2,span+3):
                edge=abs(v)
                peak=rise+span-edge
                if u>=0 and u<=15 and edge<=span:
                    p(u,65,v,oak)
                    if edge==span or u in (0,15):
                        for y in range(66,peak+1):
                            m=stone if y<70 else 'calcite'
                            if y in (66,71,rise) or (edge==span and u%5==0) or (u in (0,15) and (edge==span or edge==4 or v==0)):m=post
                            elif 72<=y<rise-1 and (edge in (2,3) if u in (0,15) else u%5 in (2,3)):m=glow if y==73 else 'orange_stained_glass'
                            if u==0 and edge<=2 and y<=69:m='air'
                            p(u,y,v,m)
                p(u,peak+1,v,bronze if edge==0 else trim if u in (-2,17) else roof)
                if edge>0:p(u,peak,v,post if u in (-2,17) else roof)
                if edge>=span and u%5==0:p(u,peak-1,v,post)
        for v in (-span,-3,3,span):
            for y in range(66,72):p(-2,y,v,ash if y==66 else post)
            p(-2,72,v,bronze)
        for v in range(-span,span+1):
            p(-2,71,v,post)
            for u in (-3,-2,-1):p(u,72+(u+3)//2,v,roof)
        for v in (-4,4):
            p(-3,71,v,'chain')
            p(-3,70,v,'lantern[hanging=true]')
        for k,row in enumerate(emblem):
            for t,m in enumerate(row):
                p(-1,rise+2-k,t-3,{'.':blue,'*':gold,'+':ivory,'o':glow}[m])
        for v in (-4,4):
            for y in range(rise-5,rise+4):p(-1,y,v,post)
            p(-1,rise+4,v,bronze)
        for v in range(-3,4):
            p(-1,rise+3,v,bronze)
            p(-1,rise-5,v,post)
        for u in (3,11):
            for v in (-span+2,span-2):
                for i in range(-1,2):
                    p(u+i,rise+3,v,trim)
                    p(u+i,rise+4,v,glow if i==0 else post)
                    p(u+i,rise+5,v,trim)
                p(u,rise+6,v,bronze)
        for v in (-span+2,span-2):
            for u in range(3,13):p(u,66,v,'spruce_slab[type=bottom]')
            for u in (3,7,11):
                p(u,67,v,'lantern')
        for u in (2,8,14):
            for y in range(rise+span-4,rise+span+1):p(u,y,0,'chain')
            p(u,rise+span-5,0,'lantern[hanging=true]')
    hall(67,172,-1,8,77,slate,['.....+.','....++.', '...++..','+.++...','.++....','+.+....','...+...'])
    hall(123,172,1,8,76,slate,['.......','+++++++','.+++++.','...++..','..+++..','.+++++.','.......'])
    hall(69,195,-1,7,75,verd,['..***..','.*...*.','.*...*.','.*****.','.**o**.','.**.**.','.*****.'])
    hall(121,195,1,7,74,bronze,['..***..','.*...*.','..***..','...*...','..***..','.*****.','.......'])
    # Guild colours and market drapes occupy the strip behind the traders.
    for x,z,col in ((118,195,'orange_wool'),(72,195,verd)):
        for k in (-1,1):
            mid=z+6*k
            for j in range(-2,3):
                for i in range(-1,2):
                    put(x+i,66,mid+j,oak)
                    put(x+i,70+(i==0),mid+j,col if j%2==0 else 'white_wool')
                if abs(j)==2:
                    line(x,mid+j,67,70,post)
                else:put(x,67,mid+j,'hay_block' if k==1 else 'melon')
    # Twin forge stacks, furnace and outdoor anvil. No active fire.
    for z in (166,178):
        box(133,66,z-1,135,84,z+1,'bricks')
        for y in (73,80,83,85):box(133,y,z-1,135,y,z+1,trim)
        put(134,85,z,glow)
    box(126,66,178,129,69,179,trim)
    box(127,67,178,128,68,178,'shroomlight')
    for x in (121,123,125):
        put(x,66,177,post)
        put(x,67,177,'anvil[facing=east]')
    for z in (148,154):
        for x in range(122,144):
            put(x,66,z,stone)
            put(x,67,z,ash)
            if x%5==2:put(x,68,z,'lantern')
    for x in (121,144):
        for z in range(148,155):line(x,z,66,67,stone)
    for x in range(122,144):
        for z in range(149,154):
            put(x,66,z,ivory)
            put(x,67,z,'water')
    for x in (126,138):
        line(x,151,67,72,trim)
        put(x,73,151,glow)
        put(x,74,151,bronze)
    import guilds
    guilds.decorate(put)
    # The sun keep above the northern ward.
    box(43,66,137,74,84,150,stone)
    for x in range(43,75):
        for z in range(137,151):
            if z>137 and x not in (43,74):line(x,z,66,83,'air')
            if x%5==0 and z in (137,150):
                line(x,z,66,84,ivory)
                if z==150:line(x,z,77,81,glow)
            for y in range(9):
                if min(z-137,150-z)>=y:put(x,85+y,z,slate if y else bronze)
    for x in (43,74):
        for z in (137,151):turret(x,z,5,24,slate,15)
    turret(59,142,8,35,verd,22)
    for x in range(56,63):line(x,150,66,72-abs(59-x),'air')
    # Return gate. The authentic 3x3 pad and corridor below the arch stay open.
    for i in range(-8,9):
        bottom=78-(i*i//7)
        for z in range(211,214):
            line(95+i,z,bottom,bottom+2,verd)
            put(95+i,bottom,z,glow if i%4==0 else bronze)
    for x in (83,110):
        # Offset piers to the outside of the guarded portal footprint.
        count=4 if x<95 else 7
        box(x-1,66,211,x+1,73,213,trim)
        box(x-1,73,211,x+1,74,213,bronze)
        for i in range(1,count+1):
            u=x+i*(1 if x<95 else -1)
            box(u,72-i*3//count,211,u,74-i*3//count,213,ivory)
    for x in (47,59,71,128,141):
        for z in (219,227):
            box(x-4,66,z-2,x+4,66,z+2,ash)
            box(x-3,67,z-1,x+3,67,z+1,'moss_block')
            line(x,z,68,71,post)
            for y,r in ((70,2),(71,3),(72,2),(73,1)):
                for i in range(-r,r+1):
                    for j in range(-r,r+1):
                        if abs(i)+abs(j)<=r+1:put(x+i,y,z+j,'oak_leaves[persistent=true]')
    for x in (77,113):
        for z in (154,204):
            line(x,z,66,67,trim)
            line(x,z,68,71,post)
            put(x,72,z,glow)
            put(x,73,z,bronze)
