"""Noctharis. Seraphina's vesper chapel and Corvus's reliquary workshop."""


def build(put, protected):
    ash = 'deepslate_bricks'
    dark = 'polished_blackstone_bricks'
    grey = 'polished_andesite'
    pale = 'calcite'
    slate = 'deepslate_tiles'
    blue = 'blue_terracotta'
    brass = 'waxed_exposed_cut_copper'
    violet = 'purple_stained_glass'
    ice = 'light_blue_stained_glass'
    lamp = 'ochre_froglight'
    amber = 'shroomlight'
    wood = 'dark_oak_wood'

    for side in (-1, 1):
        chapel = side < 0
        glass = violet if chapel else ice
        inlay = 'purple_wool' if chapel else 'cyan_terracotta'
        blocks = {}

        def box(x, y, z, w, h, d, m):
            for i in range(x, x+w):
                for j in range(y, y+h):
                    for k in range(z, z+d):
                        blocks[side*(32+i), j, k] = m

        def pinnacle(x, y, z, r, m):
            box(x-r, y, z-r, 2*r+1, 1, 2*r+1, grey)
            for a in range(r, 0, -1):
                y += 1
                h = 3 if a > 1 else 5
                box(x-a, y, z-a, 2*a+1, h, 2*a+1, m)
                for s in (-1, 1):
                    box(x+s*a, y, z, 1, h, 1, dark)
                    box(x, y, z+s*a, 1, h, 1, dark)
                y += h-1
            for i, mat in enumerate((brass, lamp, dark, dark), 1):
                box(x, y+i, z, 1, 1, 1, mat)

        # Processional aisle, vaulted roof and stepped stone gables.
        box(-10, 69, -62, 21, 1, 41, ash)
        box(-3, 69, -55, 7, 1, 38, brass)
        box(-2, 69, -55, 5, 1, 38, inlay)
        for z in range(-52, -22, 6):
            for x in range(-2, 3):
                box(x, 69, z+abs(x), 1, 1, 1, pale if x else lamp)
        for x in range(-11, 12):
            h = 103-abs(x)
            box(x, h, -63, 1, 2, 41, blue if abs(x)%4 else slate)
            box(x, h, -23, 1, 2, 1, grey)
            box(x, 70, -62, 1, h-70, 2, ash)
            low = 80-abs(x) if abs(x) < 4 else 70
            box(x, low, -25, 1, h-low, 2, dark)
            if abs(x) <= 4:
                box(x, 80-abs(x), -23, 1, 2, 1, pale)
                box(x, 82-abs(x), -23, 1, 1, 1, brass)
            for z in (-58, -48, -38, -28):
                box(x, h-3, z, 1, 3, 2, grey)
        box(0, 105, -63, 1, 1, 41, brass)
        # Eight-petalled rose set into the west front and apse.
        for z, centre in ((-24, 90), (-61, 87)):
            for x in range(-6, 7):
                for j in range(-6, 7):
                    r = x*x+j*j
                    if r > 40:
                        continue
                    m = pale if r >= 31 else brass if r >= 25 else glass
                    if r <= 24 and (abs(x) == abs(j) or x*j == 0):
                        m = grey if r > 4 else lamp
                    if r in (5, 13, 17):
                        m = ice if chapel else violet
                    box(x, centre+j, z-1, 1, 2, 1, lamp if r < 25 else dark)
                    box(x, centre+j, z, 1, 1, 1, m)

        for s in (-1, 1):
            box(4*s, 70, -23, 1, 8, 1, grey)
            box(5*s, 70, -23, 1, 11, 1, ash)
            box(4*s, 73, -22, 1, 2, 1, amber)
            # Lancets separated by four flying buttresses.
            box(10*s, 70, -61, 1, 24, 36, ash)
            for z in (-53, -43, -33):
                for v in range(-3, 4):
                    high = 89-abs(v)
                    box(10*s, 73, z+v, 1, high-73, 1, glass if v else grey)
                    box(10*s, high, z+v, 1, 1, 1, pale)
                    for y in (76, 82):
                        box(10*s, y+abs(v), z+v, 1, 1, 1, lamp if abs(v)==2 else brass)
            for z in (-58, -48, -38, -28):
                box(14*s-1, 70, z-1, 3, 13, 3, dark)
                box(14*s-1, 80, z-1, 3, 1, 3, grey)
                box(14*s, 74, z+1, 1, 4, 1, lamp)
                pinnacle(14*s, 83, z, 1, slate)
                for i in range(5):
                    box((14-i)*s, 81+2*i, z, 1, 4, 2, grey)
                    box((14-i)*s, 85+2*i, z, 1, 1, 2, slate)
                box(9*s, 70, z, 1, 21, 2, grey)
                box(8*s, 71, z, 1, 1, 2, brass)
                box(8*s, 72, z, 1, 2, 2, lamp)

            # Bifora belfry and a winged stone hound over each door jamb.
            x = 9*s
            top = (115 if s < 0 else 111) if chapel else (104 if s < 0 else 110)
            box(x-3, 70, -28, 7, top-77, 7, ash)
            for dx in (-3, 3):
                box(x+dx, 70, -21, 1, top-70, 1, grey)
                box(x+dx, 70, -28, 1, top-70, 1, grey)
            for y in (71, 83, 96, top-7, top):
                box(x-4, y, -29, 9, 1, 9, dark)
                box(x-3, y, -21, 7, 1, 1, brass)
            for y in (73, 86):
                for dx in (-1, 1):
                    box(x+dx, y, -22, 1, 7, 1, lamp)
                    box(x+dx, y, -21, 1, 7, 1, glass)
                box(x, y+7, -22, 1, 1, 1, lamp)
            box(x, top-3, -25, 1, 3, 1, wood)
            box(x-1, top-4, -26, 3, 2, 3, brass)
            box(x, top-5, -25, 1, 1, 1, lamp)
            pinnacle(x, top+1, -25, 3, slate if chapel else blue)
            box(x-1, 83, -21, 3, 2, 4, grey)
            box(x, 85, -20, 1, 1, 3, dark)
            for d in (-1, 1):
                box(x+d, 85, -19, 1, 1, 1, amber)
                box(x+2*d, 84, -21, 1, 3, 2, grey)
                box(x+3*d, 86, -21, 1, 2, 1, grey)
                box(x+d, 82, -18, 1, 1, 1, pale)

        # Pendant lanterns follow the vault ribs.
        for z in (-48, -38, -28):
            box(0, 85, z, 1, 15, 1, brass)
            box(-2, 84, z, 5, 1, 1, brass)
            for x in (-2, 0, 2):
                box(x, 82, z, 1, 2, 1, lamp)

        if chapel:
            for z in range(-49, -29, 4):
                for x in (-8, 4):
                    box(x, 70, z, 5, 1, 2, wood)
                    box(x, 71, z+1, 5, 1, 1, 'spruce_planks')
            box(-7, 70, -60, 15, 1, 7, grey)
            box(-5, 71, -60, 11, 1, 5, pale)
            box(-3, 72, -58, 7, 2, 2, dark)
            box(-3, 74, -58, 7, 1, 2, brass)
            for s in (-1, 1):
                pinnacle(s*5, 72, -58, 1, blue)
                box(s*2, 75, -58, 1, 2, 1, lamp)
        else:
            # Apothecary shelves, crucible and a vented flue above the roof.
            for x in (-8, 7):
                for z in (-53, -43, -33):
                    for h in (70, 73, 76):
                        box(x, h, z-3, 2, 1, 7, wood)
                        for i, m in enumerate((violet, amber, ice)):
                            box(x, h+1, z-2+2*i, 2, 1, 1, m)
                            box(x, h+2, z-2+2*i, 1, 1, 1, brass)
            box(-6, 70, -60, 13, 10, 6, dark)
            box(-4, 71, -55, 9, 5, 1, amber)
            box(-2, 71, -55, 5, 3, 1, lamp)
            for h in (70, 76, 79):
                box(-6, h, -54, 13, 1, 1, brass)
            box(-2, 70, -50, 5, 1, 3, grey)
            box(-1, 71, -50, 3, 2, 3, dark)
            box(-3, 73, -50, 7, 1, 3, 'iron_block')
            box(12, 70, -56, 6, 44, 6, ash)
            box(6, 78, -56, 7, 2, 2, brass)
            for h in (82, 95, 107, 114):
                box(11, h, -57, 8, 1, 8, dark)
            box(13, 109, -51, 4, 4, 1, amber)

        for (x, y, z), m in blocks.items():
            if y > 79 or not protected(x, z):
                put(x, y, z, m)
