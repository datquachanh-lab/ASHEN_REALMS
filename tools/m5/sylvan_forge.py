"""Sylvan smithy. The south door looks down a three-block aisle into the workshop."""


def build(put):
    ivory = 'smooth_quartz'
    gold = 'gold_block'
    jade = 'waxed_oxidized_cut_copper'
    dark = 'dark_prismarine'
    iron = 'deepslate_bricks'
    wood = 'dark_oak_log'
    light = 'ochre_froglight'
    bronze = 'waxed_cut_copper'

    def post(x, z, low, high, material):
        for y in range(low, high + 1):
            put(x, y, z, material)

    # A stone apron folds around the hot shop. Brass lines flank the clear aisle.
    for z in range(-34, -20):
        for x in range(26, 44 if -33 <= z <= -25 else 39):
            d = abs(x - 32)
            tile = 'stone_bricks' if d <= 1 else 'polished_andesite'
            if d == 2:
                tile = gold if z in (-32, -27, -22) else dark
            put(x, 69, z, tile)

    # Timber ribs, pointed springers and open gallery windows.
    for x, sign in ((27, 1), (37, -1)):
        for z in range(-34, -22):
            if z in (-34, -29, -23):
                post(x, z, 70, 71, iron)
                post(x, z, 72, 76, wood)
                put(x, 76, z, gold)
                for n in range(1, 5):
                    post(x + sign*n, z, 75+n, 76+n, ivory)
            elif x == 27 or z >= -26:
                put(x, 70, z, iron)
                put(x, 71, z, bronze)
            put(x, 77, z, wood)
        for z in (-32, -26):
            post(x, z, 75, 76, 'chain')
            put(x, 74, z, 'lantern[hanging=true]')

    # A continuous stepped canopy with upward-curving tips and gilded hip edges.
    heights = (87, 85, 83, 81, 80, 79, 78, 78)
    for z in range(-36, -20):
        edge = min(z + 36, -21 - z)
        for x in range(25, 40):
            d = abs(x - 32)
            lift = max(0, 2 - edge) if d in (0, 6, 7) else int(edge == 0)
            y = heights[d] + lift
            tile = dark if d in (3, 7) or z in (-34, -23) else jade
            if edge == 0 or d == 0:
                tile = gold if d in (0, 7) and edge in (0, 5) else ivory
            post(x, z, y - 2, y, tile)
            if z in (-34, -23) and d <= 5:
                post(x, z, 77, y - 3, dark)
                put(x, 77, z, wood)
            if edge == 0 and d in (0, 7):
                put(x, y + 1, z, light)
                put(x, y + 2, z, gold)

    # Paired gable signs depict a bright upright sword above the entry arch.
    for z, face in ((-23, -22), (-34, -35)):
        for sign in (-1, 1):
            x = 32 + 3*sign
            post(x, z, 70, 76, ivory)
            put(x, 71, z, bronze)
            put(x, 75, z, gold)
            put(x - sign, 76, z, ivory)
            put(x, 73, face, light)
            put(x, 74, face, bronze)
        post(32, face, 78, 84, ivory)
        put(32, 78, face, light)
        for x in range(30, 35):
            put(x, 80, face, gold)
        put(32, 81, face, light)

    # An enclosed amber hearth shows through three faces. Solid emissive blocks
    # simulate flames without placing ticking fire, lava or block entities.
    for x in range(37, 44):
        for z in range(-33, -26):
            u, v = abs(x - 40), abs(z + 30)
            r = max(u, v)
            post(x, z, 70, 76, iron)
            put(x, 71, z, bronze)
            put(x, 76, z, bronze)
            if r == 3 and min(u, v) < 2:
                post(x, z, 72, 74 if min(u, v) == 0 else 73, 'orange_stained_glass')
            elif r < 3:
                post(x, z, 72, 74, 'shroomlight')
                if (u + v) % 2:
                    put(x, 74, z, 'red_stained_glass')
                    put(x, 72, z, light)
            elif u == v:
                post(x, z, 71, 76, wood)
                put(x, 75, z, gold)
            if r <= 2:
                post(x, z, 77, 79, iron)
                put(x, 80, z, jade)
            if r <= 1:
                post(x, z, 81, 90, iron)
                for y in (81, 88):
                    put(x, y, z, bronze)
                put(x, 89, z, gold if u == v else 'shroomlight')
                put(x, 90, z, dark)
                if u == v == 1:
                    put(x, 91, z, ivory)

    # Anvil, quenching and finishing stations around a clear working court.
    for z in (-31, -26):
        put(35, 70, z, 'polished_andesite')
        put(35, 71, z, 'anvil[facing=east]')
    for z in range(-33, -24):
        put(28, 70, z, 'spruce_planks')
    for z, tool in ((-33, 'lantern'), (-31, 'grindstone'), (-28, 'raw_gold_block'),
                    (-27, 'iron_block'), (-25, 'lantern')):
        put(28, 71, z, tool)
    put(29, 70, -30, 'smithing_table')
    put(29, 70, -29, 'water_cauldron[level=3]')
    for x in (30, 34):
        post(x, -33, 70, 72, 'bookshelf')
        put(x, 73, -33, 'lantern')
