"""Elder Lyra's open reading pavilion in Aethelgard."""


def build(put):
    wood = 'dark_oak_wood'
    ivory = 'smooth_quartz'
    bronze = 'waxed_cut_copper'
    gold = 'gold_block'
    light = 'ochre_froglight'

    def p(x, h, z, material):
        put(x - 32, h + 69, z - 36, material)

    def face(i, x, h, z, material):
        for _ in range(i):
            x, z = -z, x
        p(x, h, z, material)

    # Octagonal parquet and an eight-point compass set flush into the floor.
    for x in range(-10, 11):
        for z in range(-10, 11):
            a, b = sorted((abs(x), abs(z)))
            ring = max(b, (5 * (a + b) + 6) // 7)
            if ring <= 8:
                m = 'spruce_planks' if ring < 7 else ivory if ring == 7 else wood
                if b <= 4 and (a == 0 or (a == b and b <= 3)):
                    m = gold if b == 0 else 'quartz_block'
                elif a + b <= 5:
                    m = 'purple_wool'
                p(x, 0, z, m)
            if z >= 5 and abs(x) <= 2:
                p(x, 0, z, bronze if abs(x) == 2 else 'birch_planks')

    for i in range(4):
        # Paired supports, forked carved arch and hanging pendant.
        for s in (-1, 1):
            for h in range(1, 11):
                m = ivory if h in (1, 8) else bronze if h in (2, 9) else wood
                face(i, 3*s, h, 7, m)
                if 3 <= h <= 7:
                    face(i, 3*s, h, 8, 'quartz_pillar' if h != 5 else light)
            for j in range(3):
                for h in range(6+j, 11):
                    face(i, s*(2-j), h, 7, ivory if h == 6+j else wood)
            for j in range(1, 4):
                for h in range(10-min(j, 4-j), 11):
                    face(i, s*(3+j), h, 7-j, wood)
                    face(i, s*(2+j), h, 7-j, wood)
        for h in (6, 7):
            face(i, 0, h, 7, 'chain')
        face(i, 0, 5, 7, 'lantern[hanging=true]')
        for x in range(-3, 4):
            for z in range(7, 11):
                face(i, x, 10, z, wood)
        # Diagonal alcove bookcases with stepped crowns.
        for j in range(5):
            top = 6 - abs(j-2)
            for h in range(1, top+1):
                face(i, 3+j, h, 7-j, wood if h in (1, top) else 'bookshelf')
            face(i, 3+j, top+1, 7-j, bronze if j != 2 else light)

    # A luminous lozenge over the rear storyteller's seat.
    for x in range(-2, 3):
        for h in range(1, 9):
            d = 2*abs(x) + abs(h-5)
            p(x, h, -7, light if d <= 1 else gold if d == 3 else 'purple_wool')
    for s in (-1, 1):
        for z in range(-2, 3):
            p(s*6, 1, z, 'dark_oak_stairs[facing=' + ('east' if s > 0 else 'west') + ']')
        p(s*2, 1, -5, wood)
        p(s*2, 2, -5, 'lantern')
        for z in (8, 9):
            for x in range(5, 8):
                p(s*x, 0, z, wood)
                p(s*x, 1, z, 'cherry_leaves[persistent=true]')
                if x == 6:
                    p(s*x, 2, z, 'cherry_leaves[persistent=true]')
    p(0, 1, -5, 'cherry_stairs[facing=north]')

    # Hollow faceted rose canopy. Each tier overlaps the next at its seam.
    def footprint(r):
        return {(x, z) for x in range(-r, r+1) for z in range(-r, r+1)
                if abs(x)+abs(z) <= (7*r+2)//5}

    tiers = [10, 10, 9, 7, 6, 5, 4, 4, 3, 3, 2, 2, 2, 1, 1, 1, 0]
    for h, r in enumerate(tiers[:-1], 10):
        inner = footprint(tiers[h-9])
        for x, z in sorted(footprint(r)):
            if all(q in inner for q in ((x+1,z), (x-1,z), (x,z+1), (x,z-1))):
                continue
            a, b = sorted((abs(x), abs(z)))
            m = 'cherry_planks' if h % 3 else 'pink_terracotta'
            if h == 10:
                m = wood
            elif h in (11, 20, 23):
                m = bronze
            elif a == 0 or a == b:
                m = ivory
            elif h in (21, 22):
                m = light
            p(x, h, z, m)
    for h, m in enumerate((gold, light, gold, 'dark_oak_fence', 'dark_oak_fence'), 26):
        p(0, h, 0, m)


