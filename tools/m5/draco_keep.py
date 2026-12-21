"""Draconis twin citadels. The open canyon between them follows the north road."""


def build(put, protected):
    dark = 'polished_blackstone_bricks'
    basalt = 'smooth_basalt'
    ash = 'deepslate_bricks'
    slate = 'deepslate_tiles'
    stone = 'polished_andesite'
    copper = 'waxed_cut_copper'
    bronze = 'waxed_exposed_cut_copper'
    red = 'red_nether_bricks'
    gold = 'gold_block'
    lamp = 'shroomlight'
    flame = 'ochre_froglight'
    steel = 'iron_block'
    ivory = 'calcite'
    wood = 'dark_oak_wood'

    for sign in (-1, 1):
        blocks = {}

        def box(x, y, z, w, h, d, m):
            for i in range(x, x+w):
                for k in range(z, z+d):
                    for j in range(y, y+h):
                        blocks[sign*i, j, k] = m

        def tower(cx, cz, r, top, steep):
            # Octagonal shells with inset fire slits and a corbelled crown.
            for i in range(-r-1, r+2):
                for k in range(-r-1, r+2):
                    a, b = sorted((abs(i), abs(k)))
                    cut = r+r//2
                    if b > r+1 or a+b > cut+2:
                        continue
                    x, z = cx+i, cz+k
                    if b <= r and a+b <= cut:
                        if b == r or a+b == cut:
                            box(x, 80, z, 1, top-80, 1, basalt if b == r and a == r//2 else ash)
                            if b == r and a <= 1:
                                for h in range(85, top-7, 12):
                                    box(x, h+a, z, 1, 6-a*2, 1, lamp if a else flame)
                                    box(x, h+6-a, z, 1, 1, 1, bronze)
                        if b >= r-1 or a+b >= cut-1:
                            for h in (82, 94, top-6):
                                box(x, h, z, 1, 2, 1, dark)
                    if b >= r or a+b >= cut:
                        box(x, top-2, z, 1, 2, 1, dark)
                        box(x, top, z, 1, 1, 1, bronze)
                        if b == r+1 and a == r//2:
                            box(x, 80, z, 1, top-79, 1, dark)
                            for h in (84, 96, top-3):
                                box(x, h, z, 1, 2, 1, copper)
                    box(x, top+1, z, 1, 1, 1, slate)
            for t in range(r+1):
                q = r+1-t
                for i in range(-q, q+1):
                    for k in range(-q, q+1):
                        a, b = sorted((abs(i), abs(k)))
                        if a+b > q+q//2 or (b < q-1 and a+b < q+q//2-2):
                            continue
                        m = bronze if a == 0 else copper if a+b == q+q//2 else red
                        box(cx+i, top+2+t*steep, cz+k, 1, steep, 1, m)
            tip = top+2+(r+1)*steep
            for j, m in enumerate((gold, flame, bronze, dark, dark)):
                box(cx, tip+j, cz, 1, 1, 1, m)

        # Each row is the right half of a crowned, horned dragon's face.
        def dragon(cx, y, z):
            rows = (
                'G.......G', 'GG..G..GG', 'RGGGG.GG.', 'RRRRGGG..',
                'DDRRRG..G', 'RDDDGGGG.', 'RRFDDGG..', 'RRGFFDG..',
                'RRGDDG...', 'GGRGG....', 'DRRG.....', 'GDDG.....',
                'GIGI.....', 'DIDI.....', 'GGG......', 'RG.......',
            )
            for h, row in enumerate(rows):
                for i, key in enumerate(row):
                    if key == '.':
                        continue
                    m = dict(G=gold, R=copper, D=dark, F=flame, I=ivory)[key]
                    for s in (-1, 1):
                        box(cx+s*i, y-h, z, 1, 1, 3 if i < 3 else 2, m)

        # Main hall. Leave the existing terrain under the apron untouched.
        for x in range(21, 44):
            d = abs(x-32)
            peak = 121-d
            box(x, peak, -71, 1, 2, 45, red if d%4 else copper)
            box(x, peak, -26, 1, 2, 1, bronze)
            box(x, 80, -69, 1, peak-80, 2, ash)
            base = 98-d if d < 5 else 80
            box(x, base, -29, 1, peak-base, 3, dark)
            if d <= 5:
                box(x, 98-d, -26, 1, 2, 2, bronze)
                box(x, 100-d, -26, 1, 1, 2, copper)
            for z in (-64, -53, -42, -32):
                box(x, peak-3, z, 1, 3, 2, basalt)
        box(32, 123, -71, 1, 1, 46, bronze)
        dragon(32, 117, -26)
        for s in (-1, 1):
            x = 32+11*s
            box(x, 80, -67, 1, 31, 38, ash)
            for z in (-58, -47, -36):
                for j in range(-3, 4):
                    box(x, 87+abs(j), z+j, 1, 15-2*abs(j), 1,
                        lamp if j == 0 else 'orange_stained_glass' if abs(j) < 3 else basalt)
            for z in (-64, -53, -42, -32):
                box(32+8*s-1, 80, z, 3, 32, 2, basalt)
                for h in (81, 91, 105):
                    box(32+8*s-1, h, z, 3, 2, 2, bronze)
                box(32+6*s, 85, z, 1, 4, 2, lamp)
                for i in range(7):
                    box(32+s*(7-i), 105+i*2, z, 1, 4, 2, stone)
            # Splayed entry piers, braziers and forked crimson standards.
            box(32+6*s-1, 80, -26, 3, 19, 3, basalt)
            box(32+6*s-1, 82, -26, 3, 2, 3, bronze)
            box(32+6*s-1, 90, -26, 3, 2, 3, bronze)
            box(32+6*s, 85, -23, 1, 3, 1, flame)
            for j in range(5):
                x = 32+s*(8+j)
                box(x, 88+abs(j-2), -25, 1, 17-abs(j-2), 1, 'red_wool')
                for h in (92, 99):
                    box(x, h+abs(j-2), -25, 1, 1, 1, gold)
                box(x, 105, -26, 1, 1, 2, bronze)
            box(32+7*s-1, 80, -23, 3, 4, 3, dark)
            box(32+7*s-1, 84, -23, 3, 1, 3, copper)
            box(32+7*s, 85, -22, 1, 2, 1, lamp)

        for z in (-53, -42, -32):
            box(32, 99, z, 1, 19, 1, bronze)
            box(29, 98, z, 7, 1, 1, bronze)
            for i in (-3, 0, 3):
                box(32+i, 96, z, 1, 2, 1, flame)

        if sign > 0:
            # Ignis's twin flues and incandescent furnace lining.
            box(24, 80, -67, 17, 14, 5, dark)
            for s in (-1, 1):
                x = 32+5*s
                box(x-2, 94, -67, 5, 37, 5, ash)
                for h in (98, 115, 126, 131):
                    box(x-2, h, -67, 5, 1, 5, bronze)
                box(x-1, 127, -63, 3, 4, 1, lamp)
                for z in (-59, -48, -37):
                    box(x-1, 80, z, 3, 2, 3, wood)
                    box(x, 82, z, 1, 1, 3, steel)
                    box(x, 83, z+1, 1, 1, 1, copper)
            for j in range(-6, 7):
                box(32+j, 81, -62, 1, 10-abs(j), 1, lamp if abs(j)>2 else flame)
                box(32+j, 91-abs(j), -62, 1, 1, 1, bronze)
            box(29, 80, -56, 7, 1, 4, steel)
            box(31, 81, -56, 3, 2, 4, dark)
            box(28, 83, -56, 9, 1, 4, steel)
        else:
            # Vaelor's war council, high seat and wall-mounted swords.
            for j in range(3):
                box(25+j, 80+j, -66, 15-2*j, 1, 8-j, stone)
            box(29, 83, -65, 7, 9, 2, dark)
            box(30, 83, -63, 5, 7, 1, 'red_wool')
            box(29, 83, -62, 7, 1, 2, bronze)
            dragon(32, 109, -67)
            for s in (-1, 1):
                box(32+s*3, 84, -63, 1, 2, 3, gold)
                for z in (-56, -45, -34):
                    box(32+5*s-1, 80, z, 3, 1, 3, wood)
                    box(32+5*s, 81, z, 1, 1, 3, 'red_wool')
                for z in (-58, -47, -36):
                    x = 32+10*s
                    box(x, 82, z, 1, 14, 1, steel)
                    box(x, 84, z-2, 1, 1, 5, gold)
                    box(x, 81, z, 1, 1, 1, flame)

        # Guard towers and a second, taller silhouette above the rear court.
        tower(15, -33, 6, 114, 2)
        tower(49, -33, 6, 120, 2)
        tower(14, -63, 6, 127, 2)
        tower(50, -63, 6, 115, 2)
        tower(17, -103, 9, 132, 2)
        tower(46, -103, 9, 126, 2)
        # Elevated galleries with tooth battlements span protected roads.
        for x in (15, 48):
            box(x-4, 96, -96, 9, 4, 28, ash)
            for s in (-1, 1):
                box(x+4*s, 99, -96, 1, 2, 28, bronze)
                for z in range(-95, -69, 4):
                    box(x+4*s, 101, z, 1, 2, 2, dark)
                for j in range(9):
                    box(x+4*s, 80+2*j, -94+j, 1, 18-2*j, 1, basalt)
                    box(x+4*s, 80+2*j, -70-j, 1, 18-2*j, 1, basalt)
        box(17, 99, -106, 30, 5, 8, ash)
        for x in range(18, 46, 4):
            box(x, 104, -100, 2, 3, 2, dark)
            box(x, 105, -98, 2, 1, 1, lamp)

        for (x, y, z), mat in blocks.items():
            if y > 92 or not protected(x, z):
                put(x, y, z, mat)
