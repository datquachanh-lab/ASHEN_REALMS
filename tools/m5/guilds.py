"""Dawnwatch service halls. Open centre lanes and inert props, no containers or NPCs."""
def decorate(put):
    for name,x,z,dx,r in [('command',67,172,-1,8),('smith',123,172,1,8),
                          ('vault',69,195,-1,7),('merchant',121,195,1,7)]:
        def p(u,h,v,m):
            put(x+u*dx,65+h,z+v,m)
        def box(a,b,lo,hi,c,d,m):
            for u in range(a,b+1):
                for v in range(c,d+1):
                    for k in range(lo,hi+1):p(u,k,v,m)
        dark='dark_oak_log'
        trim='waxed_cut_copper'
        stone='deepslate_bricks'
        lamp='ochre_froglight'
        cloth={'command':'blue_wool','vault':'cyan_wool','merchant':'orange_wool','smith':'red_wool'}[name]
        # Three pendant trusses with braced consoles.
        for u in (2,8,14):
            box(u,u,8,8,-r+1,r-1,dark)
            for sign in (-1,1):
                v=sign*(r-1)
                box(u,u,1,8,v,v,dark)
                for k in range(3):p(u,5+k,v-sign*(k+1),'spruce_planks')
                v=sign*3
                p(u,7,v,'chain')
                p(u,6,v,'lantern[hanging=true]')
            for h in range(9,14):
                p(u,h,0,'chain')
        for i in range(1,14):
            for j in range(-2,3):
                p(i,0,j,'yellow_wool' if abs(j)==2 or (i in (1,12) and j==0) else cloth)
        box(14,14,2,7,-2,2,cloth)
        for j in range(-2,3):
            p(14,6-abs(j),j,'yellow_wool')
            p(14,2+abs(j),j,'yellow_wool')
        if name=='command':
            for j in (-5,5):
                box(4,6,1,5,j,j,'bookshelf')
                box(10,12,1,5,j,j,'bookshelf')
            # Campaign table and miniature coast, clear viewing apron.
            box(8,11,1,1,-2,2,dark)
            for u in range(8,12):
                for v in range(-2,3):
                    p(u,2,v,'light_blue_carpet' if u+v<9 else 'yellow_carpet' if u==10 and v==1 else 'gray_carpet')
            for v in (-3,3):
                p(9,1,v,'spruce_stairs[facing='+('south' if v>0 else 'north')+']')
        if name=='vault':
            for sign in (-1,1):
                v=sign*4
                box(4,12,1,4,v,v,stone)
                for u in range(5,12):
                    for h in (2,3):
                        p(u,h,v,'gold_block' if (u+h)%3 else 'iron_block')
                    p(u,5,v,trim)
                for u in (4,8,12):box(u,u,1,4,v,v,dark)
                for u in (5,7,9,11):box(u,u,1,4,sign*3,sign*3,'iron_bars')
            for j in range(-4,5):
                for h in range(1,8):
                    dist=(h-4)**2+j*j
                    p(13,h,j,trim if 6<=dist<=12 else 'iron_block' if dist<=5 else stone)
            p(12,4,0,lamp)
        if name=='smith':
            box(11,14,1,7,-3,3,stone)
            box(10,11,1,5,-3,3,'bricks')
            box(10,10,2,4,-2,2,'air')
            box(11,11,2,3,-2,2,'shroomlight')
            box(10,10,2,2,-2,2,'iron_bars')
            box(10,10,5,5,-3,3,trim)
            for v in (-4,4):
                for u in (4,7):
                    p(u,1,v,'polished_andesite')
                    p(u,2,v,'anvil[facing=east]')
            for u in (5,6):p(u,1,-5,'cauldron')
        if name=='merchant':
            for j in (-4,4):
                box(4,12,1,1,j,j,'spruce_planks')
                for u,m in enumerate(['melon','hay_block','melon','raw_gold_block','honeycomb_block','melon','hay_block'],5):
                    p(u,2,j,m)
                for u in range(4,13):
                    box(u,u,5,5,j-1,j+1,'white_wool' if u%2 else cloth)
                for u in (4,12):box(u,u,2,5,j,j,dark)
            box(11,11,1,1,-2,2,dark)
            p(11,2,2,'lantern')
            p(11,2,-2,'gold_block')
