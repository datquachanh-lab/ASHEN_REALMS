"""Regional detailing at the arena rim. Preserves M4 combat grade and spawn clearances."""
from math import sin,cos,pi,hypot,atan2

def build(put,ground,grade):
    protected={(x,z) for z,a,b,*_ in grade['cross_sections'] for x in range(a,b+1)}
    def safe(x,z,r):
        return all((x+i,z+j) not in protected and 64<=ground(x+i,z+j)<115 for i in range(-r,r+1) for j in range(-r,r+1))
    def column(x,y,z,h,m):
        for k in range(h):put(x,y+k,z,m)
    def tower(x,z,h,brick,trim,cap):
        y=ground(x,z)+h
        for i in range(-2,3):
            for j in range(-2,3):
                if abs(i)+abs(j)==4:continue
                a,b=x+i,z+j
                # The cap stays level across local slopes.
                base=ground(a,b)+1
                for k in range(base,y+1):
                    wide=k<=base+1 or k>=y-1 or k==y-5
                    if not wide and max(abs(i),abs(j))==2:continue
                    put(a,k,b,trim if wide else brick)
                if max(abs(i),abs(j))<=1:put(a,y+1,b,cap)
        column(x,y+2,z,2,'ochre_froglight')
        put(x,y+4,z,trim)
    def ring(x,z,r,n,materials):
        built=[]
        for k in range(n):
            angle=2*pi*k/n
            a,b=x+round(cos(angle)*r),z+round(sin(angle)*r)
            if not safe(a,b,3):continue
            if (z==480 and b>536) or (z==-320 and b<-373) or (x>0 and x!=480 and a>x+52):continue
            tower(a,b,8+(k*7)%6,*materials)
            built.append((a,b))
        return built
    palettes=[('spruce_log','deepslate_bricks','waxed_cut_copper'),
              ('stone_bricks','polished_blackstone_bricks','red_wool'),
              ('polished_andesite','deepslate_bricks','gold_block'),
              ('tuff_bricks','polished_diorite','waxed_oxidized_cut_copper'),
              ('deepslate_tiles','gold_block','crying_obsidian')]
    for i,arena in enumerate(grade['minis']+[grade['guardian']]):
        x,y,z=arena.get('boss') or arena['center']
        if i==2:continue
        r=arena['radius']
        brick,trim,cap=palettes[i]
        towers=ring(x,z,88 if i==4 else 72, [8,10,0,12,16][i],(brick,trim,cap))
        if not towers:raise ValueError(arena['id'])
        for u in range(-r,r+1):
            for v in range(-r,r+1):
                d=hypot(u,v)
                if d>=r:continue
                # Flush runes, full solid blocks only.
                m=None
                theta=atan2(v,u)
                grain=(17*u+31*v+u*v)%23
                if i==4:
                    # Broken compass rose and interlocking limestone fan.
                    m=('stone_bricks','andesite','stone_bricks','polished_andesite')[grain%4]
                    if int((theta+pi)*12/pi)%2 and 21<d<39:m='andesite'
                    if 24<d<36 and abs(sin(8*theta))<.07:m='deepslate_tiles'
                    if 29<d<31 or 35.5<d<36.5:m='polished_diorite'
                    if d<19:
                        m='deepslate_bricks' if d>8+7*abs(cos(theta*4))**6 else 'polished_andesite'
                    if d<7:m='polished_andesite'
                    if 36<d<43 and abs(sin(4*theta))<.17:m='deepslate_tiles'
                elif i==0:
                    if d<19 or grain<2:m='coarse_dirt' if grain%3 else 'rooted_dirt'
                elif i==1:
                    if d<29 or grain<3:m='cracked_stone_bricks' if grain<4 else 'stone_bricks'
                    if 24<d<26:m='polished_blackstone_bricks'
                    if 29<d<38 and abs(cos(4*theta))<.1:m='red_terracotta'
                elif i==3:
                    if d<25:m='polished_andesite' if grain>5 else 'stone_bricks'
                    if d<44 and d>25 and abs(sin(6*theta))<.10:m='tuff'
                    if 32<d<34:m='polished_diorite'
                if abs(d-12)<.62 or abs(d-r+6)<.64:m=trim
                if i==0 and abs(abs(u*2+v)-14)<2:m='stripped_spruce_log'
                if i==1 and min(abs(u-v),abs(u+v))==0:m='red_terracotta'
                if i==3 and abs(d-24)<1:m=cap
                if i==4 and (abs(d-20)<1 or min(abs(u+v),abs(u-v))==1):m=brick
                if abs(d-12)<.6 and u*v==0:m='ochre_froglight'
                if abs(u)+abs(v)==6:m=cap if i!=4 else 'polished_diorite'
                if i==4 and abs(u)<=7 and abs(v)<=2:m='polished_andesite'
                if m:put(x+u,ground(x+u,z+v),z+v,m)
        print(arena['id'],'watch posts',len(towers))
    import monuments
    monuments.build(put,ground,protected)
    import hunts
    for j,area in enumerate(grade['zones']):
        if j==3:continue
        x,z=area['center']
        # Ten sightlines out from each clearing. Keep landmarks beyond the polygon.
        count=0
        for k in range(10):
            t=2*pi*k/10
            extent=max((a-x)*cos(t)+(b-z)*sin(t) for a,b in area['polygon'])
            a,b=x+round((extent+10)*cos(t)),z+round((extent+10)*sin(t))
            if hunts.reserved(a,b,8) or not safe(a,b,7):continue
            count+=1
            y=ground(a,b)+1
            if j in (0,4):
                h=18+(7*k)%9
                for q in range(h,3,-1):
                    radius=int((h-q)*.25)+1-(q%3==0)
                    for dx in range(-radius,radius+1):
                        for dz in range(-radius,radius+1):
                            if abs(dx)+abs(dz)>radius+1:continue
                            m='snow_block' if j==4 and q%3==2 else 'spruce_leaves[persistent=true]'
                            put(a+dx,y+q,b+dz,m)
                column(a,y,b,h,'spruce_log')
            elif j==1:
                for dx in (-3,3):
                    column(a+dx,ground(a+dx,b)+1,b,y+9-ground(a+dx,b),'mossy_stone_bricks')
                    put(a+dx,y+10,b,'chiseled_stone_bricks')
                for dx in range(-3,4):put(a+dx,y+11,b,'stone_bricks')
                put(a,y+10,b,'lantern[hanging=true]')
            elif j==2:
                for dx in (-3,0,3):
                    base=ground(a+dx,b)+1
                    column(a+dx,base,b,4,'polished_andesite')
                    for dz in (-1,1):put(a+dx,base+2,b+dz,'stone_bricks')
                    put(a+dx,base+4,b,'deepslate_bricks')
            else:
                tower(a,b,14+k%4,'deepslate_tiles','polished_blackstone_bricks','packed_ice')
                for dy in range(4,9):
                    put(a,y+dy,b-1,'sea_lantern' if dy in (5,8) else 'packed_ice')
        print(area['name'],'markers',count)
