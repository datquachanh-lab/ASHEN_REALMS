"""The Sounding Bell inn and the morning fish auction, east side of Valthera."""
def build(put):
    post = "dark_oak_log"
    beam = post + "[axis=z]"
    joist = post + "[axis=x]"
    plaster = "calcite"
    pine = "spruce_planks"
    slate = "deepslate_tiles"
    teal = "waxed_weathered_cut_copper"
    bronze = "waxed_cut_copper"
    glow = "ochre_froglight"
    tile = "polished_blackstone_bricks"
    blocks = {}

    def p(x, y, z, material):
        blocks[x, y, z] = material

    def box(x, y, z, x1, y1, z1, material):
        for i in range(x, x1 + 1):
            for k in range(z, z1 + 1):
                for j in range(y, y1 + 1):
                    p(i, j, k, material)

    def lamp(x, ceiling, z, drop=1):
        for i in range(drop):
            p(x, ceiling-1-i, z, "chain[axis=y]")
        p(x, ceiling-1-drop, z, "lantern[hanging=true]")

    # Sea-worn paving with a double drain and a brass compass at the threshold.
    for x in range(-57, -24):
        for z in range(484, 539):
            n = (x*139+z*89+x*z*17) % 73
            stone = ("stone_bricks" if n < 28 else "andesite" if n < 41
                     else "cobblestone" if n < 48 else "stone")
            if x in (-52, -51) or z in (511, 512):
                stone = "polished_andesite" if n % 3 else "tuff_bricks"
            if x == -51 and z % 5 == 0:
                stone = "chiseled_tuff_bricks"
            dx, dz = abs(x+51), abs(z-498)
            if dx+dz == 4:
                stone = "polished_blackstone"
            if dx+dz <= 3 and not dx*dz:
                stone = bronze if dx+dz != 1 else teal
            p(x, 65, z, stone)

    # Open tavern and a walkable upper gallery.
    box(-44, 65, 488, -30, 65, 508, pine)
    box(-45, 71, 487, -29, 71, 509, pine)
    for x in range(-44, -29):
        for z in (488, 508):
            box(x, 66, z, x, 70, z, "stone_bricks")
            if x in (-44, -40, -37, -34, -30):
                box(x, 66, z, x, 70, z, post)
            elif x not in (-39, -38, -36, -35):
                box(x, 68, z, x, 69, z, "light_blue_stained_glass")
    for x, side in ((-44,-1), (-30,1)):
        box(x, 66, 488, x, 70, 508, "stone_bricks")
        for z in (488,493,496,500,503,508):
            box(x, 66, z, x, 70, z, post)
            p(x+side, 66, z, "polished_basalt")
            p(x+side, 70, z, "dark_oak_stairs[half=top,facing="+("east" if side<0 else "west")+"]")
            box(-45, 71, z, -29, 71, z, joist)
        for z in (490,494,501,505):
            box(x, 68, z, x, 69, z+1, "yellow_stained_glass")
            box(x+side, 67, z, x+side, 67, z+1, "spruce_slab[type=top]")
            p(x,69,z,glow)
    for x in (-45, -29):
        box(x,71,487,x,71,509,beam)
        box(x,77,487,x,77,509,beam)
        for z in range(487,510):
            d = abs((z-488+2)%5-2)
            box(x,72,z,x,76,z,plaster)
            if z in (487,488,493,498,503,508,509):
                box(x,72,z,x,76,z,post)
            elif d in (1,2):
                p(x,72+d,z,"stripped_spruce_log")
                p(x,77-d,z,"stripped_spruce_log")
            if z in (490,491,495,496,500,501,505,506):
                box(x,73,z,x,75,z,"yellow_stained_glass")
                p(x,75,z,glow)
                p(x+(-1 if x==-45 else 1),72,z,"spruce_slab[type=top]")
    for z in (487,509):
        for x in range(-45,-28):
            d=abs(x+37)
            top=86-d
            box(x,72,z,x,top,z,post if d in (0,4,8) else plaster)
            for y in (77,81,84):
                if y<=top:
                    p(x,y,z,joist)
            if d in (2,5,6):
                box(x,73,z,x,75,z,"yellow_stained_glass")
                p(x,75,z,glow)
            if d==1:
                box(x,79,z,x,80,z,glow)
            if d not in (0,4,8):
                p(x,top-1,z,"stripped_spruce_log")
    # Pitch and two weathered ridge caps. End-grain rafter tails alternate with iron.
    for z in range(485,512):
        for d in range(11):
            y=87-d
            for side,facing in ((-1,"east"),(1,"west")):
                x=-37+side*d
                edge=z in (485,511) or d==10
                p(x,y,z,teal if d==0 else ("dark_oak" if edge else "deepslate_tile")+"_stairs[facing="+facing+"]")
                p(x,y-1,z,beam if edge or d==0 else slate)
                if d==10 and (z-486)%5==0:
                    p(x,y-2,z,bronze)
        if z in (485,486,510,511):
            p(-37,88,z,teal)
            if z in (485,511):
                p(-37,89,z,bronze)
                p(-37,90,z,"lightning_rod[facing=up]")
    # Cross gable and two smaller dormers facing the incoming road.
    for cz,front,ridge,half in ((498,-48,84,5),(490,-46,82,2),(506,-46,82,2)):
        bottom=72 if half==5 else 78
        for d in range(-half,half+1):
            z=cz+d
            top=ridge-abs(d)
            for x in range(front,-37):
                if abs(d)==half or x==front:
                    box(x,bottom,z,x,top-1,z,post if abs(d)==half else plaster)
                if x<=-45 and half==5:
                    p(x,71,z,pine)
            for x in range(front-1,-37):
                if ridge-abs(d)<87-abs(x+37):
                    break
                p(x,top-1,z,joist if x==front-1 or abs(d)==half else slate)
                p(x,top,z,teal if d==0 else ("dark_oak" if x==front-1 else "deepslate_tile")
                  +"_stairs[facing="+("south" if d<0 else "north")+"]")
            if half==5:
                p(front,71,z,beam)
                p(front,77,z,beam)
                if d in (-3,-2,2,3):
                    box(front,73,z,front,75,z,"yellow_stained_glass")
                    p(front,75,z,glow)
                    p(front-1,72,z,"dark_oak_slab[type=top]")
                if d==0:
                    box(front,72,z,front,82,z,post)
                for y in range(78,83):
                    r=abs(d)+abs(y-80)
                    if r<=2:
                        p(front-1,y,z,bronze if r==2 else teal if r==1 else glow)
            elif d==0:
                box(front,78,z,front,80,z,glow)
        if half==5:
            box(front+1,72,494,-45,76,502,"air")
    # Entry arcade, lanterns and oak door surround.
    box(-44,66,497,-44,69,499,"air")
    for z in (493,496,500,503):
        p(-48,66,z,"chiseled_stone_bricks")
        box(-48,67,z,-48,70,z,post)
        box(-48,70,z,-44,70,z,joist)
        p(-48,69,z,bronze)
    box(-48,70,493,-48,70,503,beam)
    for z in (495,501):
        lamp(-48,70,z,0)
    for z in (497,499):
        p(-44,69,z,"dark_oak_stairs[half=top,facing="+("north" if z==497 else "south")+"]")
    for z in range(495,502):
        for x in range(-52,-48):
            p(x,71+(x+52)//2,z,'blue_wool' if z not in (495,501) else 'yellow_wool')
        p(-52,70,z,'blue_wool')
    for x in range(-57,-44):
        for z in range(497,500):p(x,65,z,'polished_andesite')
    # Interior bar and long tables. Steps land on the first-floor gallery at Y72.
    for i in range(6):
        x=-41+i
        box(x,66,489,x,66+i,490,pine)
        box(x,66+i,489,x,66+i,490,"spruce_stairs[facing=east]")
        if i>=2:
            box(x,71,489,x,71,490,"air" if i<5 else "spruce_stairs[facing=east]")
    box(-34,66,494,-34,66,504,"dark_oak_planks")
    for z in (495,498,501,504):
        p(-35,66,z,"spruce_stairs[facing=west]")
        box(-31,66,z,-31,68,z,"bookshelf")
    for z in (494,502):
        box(-41,66,z,-38,66,z,"spruce_slab[type=top]")
        for x in (-41,-39,-38):
            p(x,66,z-1,"dark_oak_stairs[facing=north]")
            p(x,66,z+1,"dark_oak_stairs[facing=south]")
        p(-40,67,z,"lantern")
    for y in (71,77):
        for z in (493,498,503):
            box(-44,y,z,-30,y,z,joist)
            lamp(-37,y,z)
    for x in (-43,-32):
        for z in (493,504):
            box(x,72,z,x+1,72,z+2,"bookshelf")
            p(x,73,z,"lantern")
    box(-32,66,502,-31,86,503,"bricks")
    box(-32,87,502,-31,87,503,"stone_bricks")
    box(-32,88,502,-31,88,503,"brick_slab")

    # Six independent canvas bays. Open auction aisle between the two rows.
    for side in (1,-1):
        for n,cz in enumerate((516,525,534)):
            x0=-50 if side==1 else -26
            pigment=("orange_wool","cyan_wool","yellow_wool")[(n+(side<0))%3]
            for dz in (-3,3):
                for u in (0,6):
                    x=x0+side*u
                    p(x,66,cz+dz,"polished_andesite")
                    box(x,67,cz+dz,x,70,cz+dz,post)
                    p(x,71,cz+dz,bronze)
                box(min(x0,x0+6*side),70,cz+dz,max(x0,x0+6*side),70,cz+dz,joist)
            for u in range(-1,8):
                x=x0+side*u
                y=73-(abs(u-3)+1)//2
                for dz in range(-3,4):
                    z=cz+dz
                    hue=pigment if (dz+3)%3<2 else "white_wool"
                    p(x,y,z,hue)
                    if abs(u-3)==4 and dz%2:
                        p(x,70,z,hue)
                if u in (0,3,6):
                    box(x,y-1,cz-3,x,y-1,cz+3,beam)
            for u in (0,6):
                lamp(x0+side*u,70,cz,0)
            for u in (1,5):
                x=x0+side*u
                box(x,66,cz-2,x,66,cz+2,pine)
                p(x,67,cz-2,"lantern")
                p(x,67,cz+2,"composter")
                for d in (-1,0,1):
                    p(x,67,cz+d,"packed_ice" if n!=1 else "hay_block")
                    p(x,68,cz+d,("light_blue_carpet","pink_carpet","gray_carpet")[d+1]
                      if n!=1 else "yellow_carpet")
            for u in (2,3,4):
                p(x0+side*u,66,cz+2,"stripped_spruce_log[axis=z]")
            p(x0+side*3,67,cz+2,"cauldron")
    # Heading marks in the auction lane.
    for z in (516,525,534):
        for d in (-1,0,1):
            p(-38+d,65,z,bronze if d==0 else teal)
        p(-38,65,z+1,teal)
        p(-38,65,z-1,teal)

    for (x,y,z), block in blocks.items():
        if not (-57<=x<=-25 and 65<=y<=91 and 484<=z<=538):
            raise ValueError((x,y,z))
        if block!="air":
            put(x,y,z,block)
