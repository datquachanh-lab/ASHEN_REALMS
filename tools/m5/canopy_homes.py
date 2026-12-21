"""Paired lantern-tree quarters. All balconies connect to the southern stair."""
from math import cos, sin, pi


def build(put, protected):
    wood = 'dark_oak_wood'
    bark = 'spruce_wood'
    ivory = 'smooth_quartz'
    gold = 'gold_block'
    bronze = 'waxed_exposed_cut_copper'
    teal = 'waxed_oxidized_cut_copper'
    deep = 'dark_prismarine'
    glass = 'yellow_stained_glass'
    glow = 'ochre_froglight'
    leaf = 'azalea_leaves[persistent=true]'
    floral = 'flowering_azalea_leaves[persistent=true]'
    rails = 'dark_oak_fence'
    lamp = 'lantern[hanging=true]'
    homes = [-47, -21, 5, 31]

    for side in (-1, 1):
        levels = [84, 88, 85, 82] if side == 1 else [87, 84, 86, 82]
        blocks = {}

        def p(x, y, z, m):
            blocks[side*(67+x), y, z] = m

        def post(x, lo, hi, z, m):
            for y in range(lo, hi+1):
                p(x, y, z, m)

        def pendant(x, y, z, n):
            post(x, y-n, y-1, z, 'chain')
            p(x, y-n-1, z, lamp)

        def foliage(x, y, z, r):
            for u in range(-r, r+1):
                for v in range(-r, r+1):
                    for h in range(-2, 3):
                        if u*u+v*v+3*h*h <= r*r:
                            p(x+u, y+h, z+v, floral if h >= 1 else leaf)

        for index, (z, deck) in enumerate(zip(homes, levels)):
            tall = index in ((0, 2) if side > 0 else (1, 3))
            # Twisted trunks and forked, load-bearing roots.
            for y in range(70, deck):
                a = round(1.3*sin((y-70)/4))
                r = 3 if y < 73 or deck-y < 4 else 2
                for u in range(-r, r+1):
                    for v in range(-r, r+1):
                        if u*u+v*v <= r*r+1:
                            p(a+u, y, z+v, bark if (u-v)%3 else wood)
            for j in range(8):
                c, s = cos(pi*j/4), sin(pi*j/4)
                for t in range(1, 10):
                    x, v = round(t*c), z+round(t*s)
                    for u in (-1, 0, 1):
                        dx, dv = round(s*u), round(-c*u)
                        post(x+dx, 70, 76-t//2-abs(u), v+dv, bark if u else wood)
                        post(x+dx, deck-11+t, min(deck-1, deck-8+t), v+dv, wood)
                        if j%2:
                            post(x+dx, deck-11+t, min(deck-1, deck-8+t), v+dv-round(s), wood)
                if j%2:
                    foliage(round(10*c), deck-3, z+round(10*s), 3)
                else:
                    pendant(round(9*c), deck-1, z+round(9*s), 3)

            # A second living bough frames the skyline behind the lantern.
            for k in (-1, 1):
                h = deck+(24 if tall else 17)+k*3
                for y in range(70, h+1):
                    x = min(11, 5+(y-70)//3)
                    for v in (-1, 0, 1):
                        post(x+v, y, y+1, z+k*7, wood if v else bark)
                foliage(10, h, z+k*7, 4)
                foliage(9, h+2, z+k*5, 3)
                foliage(11, h-3, z+k*9, 3)
                for x in range(8, 12):
                    p(x, h-1, z+k*7, wood)
                pendant(8, h-1, z+k*7, 4)

            # Chamfered balcony with inlaid floor and planter balustrades.
            for x in range(-10, 11):
                for v in range(-10, 11):
                    a, b = sorted((abs(x), abs(v)))
                    if a+b > 15:
                        continue
                    edge = b == 10 or a+b == 15
                    p(x, deck-1, z+v, wood)
                    p(x, deck, z+v, bronze if edge else ivory if b == 6 or a+b == 9 else 'birch_planks')
                    if edge and not (abs(x) <= 2 and abs(v) == 10):
                        if b == 10 and a in (0, 5):
                            p(x, deck+1, z+v, wood)
                            p(x, deck+2, z+v, 'lantern')
                        else:
                            p(x, deck+1, z+v, rails if b == 10 else floral)

            def face(i, x, y, v, m):
                for _ in range(i):
                    x, v = -v, x
                p(x, y, z+v, m)

            # Two-storey observatories alternate with low reading houses.
            for floor in range(2 if tall else 1):
                base = deck+floor*9
                for x in range(-6, 7):
                    for v in range(-6, 7):
                        if abs(x)+abs(v) <= 9:
                            p(x, base+9, z+v, wood)
                for i in range(4):
                    for x in range(-3, 4):
                        a = abs(x)
                        for h in range(1, 9):
                            if floor == 0 and i != 3 and a <= 1 and h <= 5-a:
                                continue
                            m = glass
                            if a == 3 or h == 8:
                                m = wood
                            elif h in (1, 7-a) or a == 2 or (a == 0 and h < 5):
                                m = ivory
                            elif h > 7-a:
                                m = teal
                            face(i, x, base+h, 6, m)
                        if a == 3:
                            for h in range(1, 10):
                                face(i, x, base+h, 7, bronze if h in (2, 8) else 'quartz_pillar')
                        # Peaked, projecting dormer above each lancet.
                        for h in range(9, 13-a):
                            face(i, x, base+h, 7, glow if a == 0 and h == 10 else wood)
                        for v in range(6, 9):
                            face(i, x, base+12-a, v, ivory if v == 8 else deep)
                            face(i, x, base+13-a, v, teal)
                    for t in (1, 2):
                        for h in range(1, 9):
                            face(i, 3+t, base+h, 6-t, glow if h in (3, 4) else bronze if h in (2, 5) else wood)
                            face(i, 3+t, base+h, 5-t, wood)
                post(0, base+1, base+8, z, wood)
                for k in (-1, 1):
                    post(3*k, base+1, base+3, z+3, 'bookshelf')
                    p(3*k, base+4, z+3, 'lantern')
                    post(k, base+6, base+8, z, glow)
                    p(3, base+1, z+k, 'spruce_planks')
                    p(3, base+2, z+k, 'lantern')

            # Swept copper shingle bell with a glazed clerestory and gold finial.
            eave = deck+(18 if tall else 9)
            radii = [9, 9, 8, 7, 6, 5, 5, 4, 4, 3, 3, 3, 3, 4, 3, 2, 2, 1, 1, 1]
            for h, r in enumerate(radii):
                limit = (3*r+1)//2
                for x in range(-r, r+1):
                    for v in range(-r, r+1):
                        a, b = sorted((abs(x), abs(v)))
                        if a+b > limit or (h and b < r-1 and a+b < limit-2):
                            continue
                        m = deep if h in (0, 4, 9, 13, 17) else teal
                        if 10 <= h <= 12:
                            m = glow if b == 3 and a < 2 else ivory
                        elif b == r and a == limit-r:
                            m = bronze if h < 9 else gold
                        elif h == 1:
                            m = 'prismarine_bricks'
                        # Keep the projecting gable faces visible.
                        if 0 < h <= 4 and b >= 7 and a <= 3 and h <= 4-a:
                            continue
                        p(x, eave+h, z+v, m)
            post(0, eave+20, eave+21, z, gold)
            p(0, eave+22, z, glow)
            post(0, eave+23, eave+25, z, rails)

        # Link each terrace to the next with a stair flight and lamp brackets.
        for i in range(3):
            lo, hi = levels[i:i+2]
            for j in range(1, 6):
                y = lo+round((hi-lo)*j/6)
                z = homes[i]+10+j
                for x in range(-2, 3):
                    p(x, y-1, z, wood)
                    p(x, y, z, 'spruce_planks' if abs(x) < 2 else bronze)
                    if abs(x) == 2:
                        p(x, y+1, z, rails)
                        if j == 3:
                            pendant(x, y-1, z, 3)
        # Access from the southern garden, facing the central square.
        for i in range(16):
            z = 17+i
            y = min(82, 70+i)
            for x in range(-14, -9 if i >= 13 else -10):
                post(x, max(70, y-2), y-1, z, wood)
                p(x, y, z, 'spruce_stairs[facing=south]' if i < 12 else 'spruce_planks')
                if x == -14 or (x == -11 and i < 13):
                    p(x, y+1, z, rails)
                    if i in (5, 11):
                        post(x, 70, y, z, wood)
            if i >= 13:
                blocks.pop((side*57, 83, z), None)
                blocks.pop((side*57, 84, z), None)

        for (x, y, z), material in blocks.items():
            if y > 78 or not protected(x, z):
                put(x, y, z, material)


