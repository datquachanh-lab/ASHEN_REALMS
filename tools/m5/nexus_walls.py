"""Nexus north curtain and five lantern towers, seen from the south."""


def build(put):
    stone, ash, pale = "stone_bricks", "polished_andesite", "polished_diorite"
    slate, base = "deepslate_tiles", "polished_blackstone_bricks"
    gold, red, wine = "gold_block", "red_concrete", "red_nether_bricks"
    lamp, glass = "ochre_froglight", "orange_stained_glass"

    def lancet(x, z, dx, dz, sill, height, width):
        # Recessed leaded glass with a luminous backing and raised voussoirs.
        for i in range(-width-1, width+2):
            a, b = x+i*dz, z-i*dx
            top = sill+height-abs(i)
            for y in range(sill, top+1):
                if abs(i) == width+1 or y in (top, sill):
                    put(a+dx, y, b+dz, gold if not i else pale)
                else:
                    put(a-dx, y, b-dz, lamp)
                    put(a, y, b, base if (not i and y < top-2) or y == sill+3 else glass)

    # The battlement walk binds the towers together behind the portico.
    for x in range(-41, 42):
        for z in range(-70, -62):
            for y in range(100, 116):
                m = base if y <= 102 or y == 114 else ash if y in (103, 115) else stone
                put(x, y, z, m)
            if z in (-70, -63):
                for y in range(116, 119 if abs(x)%4 < 2 else 117):
                    put(x, y, z, pale if y == 118 else stone)
    for sign in (-1, 1):
        for z, dz in ((-63, 1), (-70, -1)):
            for x in (26, 33):
                lancet(sign*x, z, 0, dz, 104, 8, 2)
            for x in (22, 30, 37):
                for y in range(100, 117):
                    for k in range(1, 4 if y < 105 else 3):
                        put(sign*x, y, z+k*dz, gold if y in (104, 113) else base)
                put(sign*x, 117, z+2*dz, lamp)

    def octagon(cx, cz, y, r, material, edge=None):
        for u in range(-r, r+1):
            for v in range(-r, r+1):
                dist = max(abs(u), abs(v), abs(u)+abs(v)-r//2)
                if dist <= r:
                    put(cx+u, y, cz+v, edge if edge and dist == r else material)

    def tower(cx, cz, r, cornice):
        for y in range(100, cornice+1):
            lip = y in (100, 101, 102, 103, 115, 116, cornice-2, cornice-1, cornice)
            m = stone
            if y < 103 or y in (115, cornice-2):
                m = base
            elif y in (103, cornice-1):
                m = gold
            elif lip:
                m = ash
            octagon(cx, cz, y, r+int(lip), m)
        for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            x, z = cx+r*dx, cz+r*dz
            lancet(x, z, dx, dz, 104, 9, r//2-1)
            if cornice >= 130:
                lancet(x, z, dx, dz, 117, cornice-120, r//2-1)
            for i in range(-(r//2)+1, r//2):
                put(x+dx+i*dz, cornice+1, z+dz+i*dx, ash)
                if abs(i)%3 == 0:
                    put(x+dx+i*dz, cornice+2, z+dz+i*dx, pale)
            for s in (-1, 1):
                a, b = x+s*(r//2)*dz, z+s*(r//2)*dx
                for y in range(104, cornice-2):
                    put(a+dx, y, b+dz, gold if y == 116 else ash)
                # Narrow lit pinnacles framing each roof.
                for h, m in enumerate((pale, pale, base, lamp, gold), 1):
                    put(a+dx, cornice+h, b+dz, m)
        for y in range(cornice+1, cornice+4):
            octagon(cx, cz, y, r-1, wine, red if y == cornice+2 else wine)
        y = cornice+4
        for w in range(r+1, 0, -1):
            for h in range(1 if w >= r-1 else 2 if w > 2 else 3):
                octagon(cx, cz, y, w, slate, wine if w == r+1 else base)
                if w == r or w == 2:
                    for u, v in ((w, 0), (-w, 0), (0, w), (0, -w)):
                        put(cx+u, y, cz+v, gold)
                y += 1
        for h, m in enumerate((gold, lamp, gold)):
            put(cx, y+h, cz, m)

    tower(0, -66, 8, 134)
    for side in (-1, 1):
        tower(16*side, -64, 6, 130)
        tower(41*side, -66, 5, 123)
        # Forked standards hanging from the upper watch galleries.
        for i in range(-2, 3):
            for y in range(106-abs(i), 116):
                crest = abs(i)+abs(y-110) == 2
                put(16*side+i, y, -56, gold if crest or y == 115 else red)
            put(16*side+i, 115, -57, base)

