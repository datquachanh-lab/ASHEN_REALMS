"""Tidewatch, the southern Valthera pilot bell tower. Coordinates are absolute."""


def build(put):
    """Emit a single final state per cell, from the foundations to the finial."""
    cells = {}
    wood = "dark_oak_log"
    stone = "deepslate_bricks"
    trim = "polished_blackstone_bricks"
    copper = "waxed_weathered_cut_copper"
    verdigris = "waxed_oxidized_cut_copper"
    gold = "gold_block"
    brass = "waxed_cut_copper"
    lamp = "lantern[hanging=true]"

    def set_at(x, h, z, block):
        cells[x, h, z] = block

    def box(x1, h1, z1, x2, h2, z2, block):
        for h in range(h1, h2 + 1):
            for x in range(x1, x2 + 1):
                for z in range(z1, z2 + 1):
                    set_at(x, h, z, block)

    def disc(h, radius, bevel, block):
        for x in range(-radius, radius + 1):
            for z in range(-radius, radius + 1):
                if abs(x) + abs(z) <= 2 * radius - bevel:
                    set_at(x, h, z, block)

    # Broad cutwater footing and a dry western approach facing the bridge.
    for h in range(-11, 1):
        disc(h, 6, 3, "cobbled_deepslate" if h < -3 else stone)
    disc(-1, 6, 3, trim)
    disc(0, 6, 3, "stone_bricks")
    box(-7, -11, -2, -7, -1, 2, stone)
    box(-7, 0, -2, -1, 0, 2, "polished_andesite")
    for h in range(1, 8):
        disc(h, 4, 1, "stone_bricks" if h < 6 else stone)
        box(-3, h, -3, 3, h, 3, "air")
    # Compass rose in the entry hall, looking through to the east lancet.
    disc(0, 3, 1, "spruce_planks")
    for rotation in range(4):
        def face(u, h, distance, block):
            x, z = -distance, u
            for _ in range(rotation):
                x, z = -z, x
            set_at(x, h, z, block)

        for d in range(1, 4):
            face(0, 0, d, brass if d < 3 else trim)
        for u in (-1, 1):
            face(u, 0, 1, "dark_oak_planks")
        # Stone plinths and battered corners. Their caps carry the gallery.
        for sign in (-1, 1):
            for h in range(1, 8):
                face(sign * 3, h, 4, trim if h in (2, 6) else stone)
                face(sign * 3, h, 5, "chiseled_stone_bricks" if h == 2 else stone if h == 1 else wood)
            face(sign * 3, 7, 6, "dark_oak_planks")
            face(sign * 3, 6, 6, lamp)
            for h in (1, 6):
                face(sign * 2, h, 4, "polished_andesite")
        if rotation:
            for h in range(2, 6):
                face(0, h, 4, "light_blue_stained_glass")
            for u in (-1, 1):
                for h in range(2, 5):
                    face(u, h, 4, "stripped_spruce_log")
            face(0, 1, 5, "stone_brick_slab[type=top]")
            face(0, 6, 4, brass)
        for u in range(-4, 5):
            face(u, 7, 4, wood + ("[axis=z]" if rotation % 2 == 0 else "[axis=x]"))
    set_at(0, 0, 0, "sea_lantern")
    box(-4, 1, -1, -4, 4, 1, "air")
    set_at(-4, 5, 0, "air")
    for sign in (-1, 1):
        box(-5, 1, sign * 2, -5, 4, sign * 2, "polished_deepslate")
        set_at(-5, 5, sign, "chiseled_stone_bricks")
    set_at(-5, 5, -2, stone)
    set_at(-5, 5, 2, stone)
    box(-5, 6, -2, -5, 6, 2, "polished_deepslate")
    set_at(-5, 6, 0, gold)
    set_at(0, 7, 0, "chain")
    set_at(0, 6, 0, lamp)

    # Open belfry. Stepped arch brackets keep all four sight lines clear.
    disc(8, 5, 2, "dark_oak_planks")
    disc(9, 5, 2, copper)
    disc(9, 4, 1, "spruce_planks")
    for a in (-1, 1):
        for b in (-1, 1):
            x, z = a * 3, b * 3
            box(x, 10, z, x, 16, z, wood)
            for h in (10, 15, 16):
                set_at(x, h, z, brass if h == 15 else trim)
            for dx, dz in ((-a, 0), (0, -b)):
                set_at(x + dx, 15, z + dz, "stripped_spruce_log")
                set_at(x + dx, 16, z + dz, wood)
                set_at(x + 2 * dx, 16, z + 2 * dz, wood)
    box(-4, 16, 0, 4, 16, 0, "stripped_dark_oak_log[axis=x]")
    box(0, 16, -4, 0, 16, 4, "stripped_dark_oak_log[axis=z]")
    # Bell with a flared lip, dark striker and bright crown.
    set_at(0, 15, 0, "chain")
    set_at(0, 14, 0, gold)
    disc(13, 1, 1, "raw_gold_block")
    disc(12, 1, 0, gold)
    disc(11, 2, 2, gold)
    disc(11, 1, 1, "raw_gold_block")
    set_at(0, 11, 0, "polished_blackstone")
    set_at(0, 10, 0, brass)
    for sign in (-1, 1):
        # A pair of long swallowtails on the bridge-facing elevation.
        z = sign * 4
        box(-5, 16, z, -3, 16, z, "spruce_log[axis=x]")
        box(-5, 16, z-1, -5, 16, z+1, "stripped_spruce_log[axis=z]")
        for u in (-1, 0, 1):
            box(-5, 10 if u else 11, z+u, -5, 15, z+u, "blue_wool")
            set_at(-5, 13, z+u, "yellow_wool")
        for h in (12, 14):
            set_at(-5, h, z, "yellow_wool")

    # Salt-patinated flared eaves, ridges and a gilded needle.
    disc(17, 5, 2, "dark_oak_planks")
    for h, r, bevel in [(18,6,2),(19,5,2),(20,4,1),(21,3,1),(22,2,1),(23,2,1),(24,1,0)]:
        disc(h, r, bevel, verdigris if h in (18, 22) else copper)
        for sign in (-1, 1):
            set_at(sign*r, h, 0, brass)
            set_at(0, h, sign*r, brass)
    for x, z in ((5, 5), (5, -5), (-5, 5), (-5, -5)):
        set_at(x, 19, z, brass)
        set_at(x, 17, z, lamp)
    set_at(0, 25, 0, gold)
    set_at(0, 26, 0, "end_rod[facing=up]")
    for (x, h, z), block in sorted(cells.items(), key=lambda item: item[0][1]):
        put(x - 50, h + 65, z + 461, block)
