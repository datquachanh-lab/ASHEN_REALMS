"""The Split Derrick, Valthera south quay. All heights denote block Y."""


def build(put):
    oak = "dark_oak_planks"
    pine = "spruce_planks"
    post = "dark_oak_log"
    slate = "deepslate_bricks"
    roof = "deepslate_tiles"
    teal = "waxed_oxidized_cut_copper"
    brass = "waxed_cut_copper"
    linen = "white_wool"
    dye = "yellow_terracotta"

    def box(x, y, z, xx, yy, zz, block):
        for i in range(x, xx + 1):
            for j in range(y, yy + 1):
                for k in range(z, zz + 1):
                    put(i, j, k, block)

    def beam(x, y, z, xx, zz):
        box(x, y, z, xx, y, zz, post + ("[axis=x]" if xx != x else "[axis=z]"))

    def light(x, y, z):
        put(x, y, z, brass)
        put(x, y + 1, z, "shroomlight")
        put(x, y + 2, z, teal + "_slab")

    def cargo(x, y, z):
        box(x, y, z, x + 2, y, z + 1, "stripped_spruce_log[axis=x]")
        box(x, y + 1, z, x + 1, y + 1, z, "stripped_oak_log[axis=z]")
        put(x + 2, y + 1, z + 1, "hay_block[axis=z]")

    # Pile-supported quay, broad central pier and a western loading finger.
    for x, xx, z, zz in [(-145, -79, 597, 607), (-118, -108, 608, 636),
                          (-141, -119, 620, 626)]:
        box(x, 65, z, xx, 65, zz, pine)
        for i in (x, xx):
            beam(i, 64, z, i, zz)
        for k in sorted({z, zz, *range(z + 4, zz, 5)}):
            beam(x, 64, k, xx, k)
            beam(x, 65, k, xx, k)
        for i in sorted({x, xx, *range(x + 7, xx - 3, 8)}):
            for k in (z, zz):
                box(i, 49, k, i, 61, k, "spruce_log")
                box(i, 62, k, i, 63, k, post)
                put(i, 64, k, slate)
    for x, z in [(-144, 607), (-126, 607), (-80, 607), (-141, 620),
                 (-141, 626), (-118, 636), (-108, 636), (-108, 611)]:
        box(x, 66, z, x, 68, z, post)
        light(x, 69, z)
    for x, z in [(-136, 601), (-132, 602), (-138, 622), (-123, 624),
                 (-105, 599), (-87, 603), (-128, 589)]:
        cargo(x, 66, z)

    # Tide warehouse. Paired open gates, exposed collar ties and a high loft eye.
    box(-143, 65, 576, -123, 65, 592, pine)
    for x in (-143, -123):
        for z in range(576, 593):
            h = 8 - abs(z - 584)
            box(x, 66, z, x, 68, z, slate)
            box(x, 69, z, x, 74 + h, z, "terracotta")
            if abs(z - 584) <= 2:
                box(x, 66, z, x, 71, z, "air")
            if abs(z - 584) <= 1:
                box(x, 76, z, x, 78, z, "honeycomb_block")
        for z in (581, 587):
            box(x, 66, z, x, 79, z, post)
        for y in (72, 74):
            beam(x, y, 576, x, 592)
        for z in (579, 589):
            light(x + (1 if x == -123 else -1), 69, z)
    for z in (576, 592):
        box(-143, 66, z, -123, 68, z, slate)
        box(-143, 69, z, -123, 73, z, "terracotta")
        for x in (-141, -136, -131, -126):
            box(x, 69, z, x + 1, 71, z, "orange_stained_glass")
            beam(x - 1, 72, z, x + 2, z)
            put(x, 70, z + (1 if z == 576 else -1), "shroomlight")
    for x in range(-143, -122, 5):
        for z in (576, 592):
            box(x, 66, z, x, 74, z, post)
        beam(x, 74, 576, x, 592)
        box(x, 75, 584, x, 82, 584, post)
        box(x, 72, 584, x, 73, 584, "chain")
        put(x, 71, 584, "lantern[hanging=true]")
    for dz in range(-10, 11):
        y = 83 - abs(dz)
        z = 584 + dz
        box(-145, y - 1, z, -121, y, z, roof)
        if abs(dz) in (0, 1, 10):
            box(-145, y, z, -121, y, z, teal)
        for x in (-145, -121):
            put(x, y - 1, z, post)
            put(x, y, z, brass if abs(dz) == 1 else slate)
    for x in (-145, -121):
        box(x, 84, 584, x, 85, 584, teal)
        put(x, 86, 584, "lightning_rod")
    # Stripe awning sloping out from the east arch.
    for x in range(-122, -117):
        for z in range(580, 589):
            cloth = linen if z % 4 < 2 else dye
            put(x, 73 - (x + 122) // 3, z, cloth)
            if x == -120:
                put(x, 72, z, cloth)
    for z in (580, 588):
        box(-118, 66, z, -118, 71, z, post)
        put(-118, 72, z, teal)

    # Snapped derrick. Counterweight to north, split spars and slack chain south.
    box(-98, 66, 599, -90, 66, 606, slate)
    box(-97, 67, 600, -91, 67, 605, "polished_deepslate")
    for x in (-96, -92):
        for z in (601, 604):
            box(x, 68, z, x, 81, z, post)
            for y in (68, 75, 81):
                put(x, y, z, brass)
            put(x, 82, z, teal)
        for y in (71, 79):
            beam(x, y, 601, x, 604)
    for y in (69, 76, 80):
        for z in (601, 604):
            beam(-96, y, z, -92, z)
    box(-96, 71, 595, -92, 74, 597, slate)
    for x in (-95, -93):
        for i in range(17 if x == -95 else 15):
            y = 74 + i // 2
            box(x, y, 595 + i, x, y + 1, 595 + i, "spruce_log[axis=z]")
            if i % 4 == 1:
                beam(-95, y + 1, 595 + i, -93, 595 + i)
        for i in range(6):
            box(x, 70 + 2*i, 604 + i, x, 72 + 2*i, 604 + i, post)
    box(-95, 74, 611, -95, 81, 611, "chain")
    put(-95, 73, 611, "iron_block")
    put(-94, 73, 611, "iron_bars")
    put(-95, 83, 611, "stripped_spruce_log[axis=z]")
    light(-96, 83, 604)

    # Fishing smack. Rounded transom north, swept stem and bowsprit south.
    for z in range(614, 645):
        w = min(5, 2 + (z - 614)//2, (645 - z)//2)
        sheer = max(0, (618 - z)//2, (z - 637)//2)
        for dx in range(-w, w + 1):
            x = -100 + dx
            edge = abs(dx) == w or z == 614
            bottom = 58 + (abs(dx) + 1)//2
            box(x, bottom, z, x, 64, z, oak)
            put(x, 62, z, teal)
            put(x, 65, z, pine)
            if edge or sheer:
                box(x, 65, z, x, 65 + sheer + int(edge), z, oak)
                put(x, 65 + sheer + int(edge), z, brass if z % 6 == 0 else "stripped_spruce_log[axis=z]")
    beam(-100, 69, 643, -100, 649)
    light(-100, 70, 648)
    for z in (619, 634):
        box(-108, 66, z, -105, 66, z, "chain[axis=x]")
        for x in (-108, -105):
            box(x, 66, z, x, 67, z, post)
    box(-108, 65, 628, -104, 65, 630, pine)
    box(-105, 66, 628, -105, 66, 630, "air")
    box(-103, 66, 617, -97, 69, 621, "stripped_spruce_log")
    box(-103, 68, 618, -97, 68, 620, "orange_stained_glass")
    box(-102, 68, 619, -98, 68, 619, "shroomlight")
    box(-104, 70, 616, -96, 70, 622, teal)
    box(-103, 71, 617, -97, 71, 621, slate)
    light(-100, 72, 618)
    cargo(-102, 66, 633)
    box(-100, 66, 626, -100, 88, 626, "spruce_log")
    # Billowing ochre-edged canvas with a teal lozenge and brass heart.
    for y, span in ((72, 8), (84, 7)):
        beam(-100 - span, y, 627, -100 + span, 627)
    for i in range(11):
        z = 627 + min(3, i, 10-i)
        w = 7 if i > 2 else 8
        for dx in range(-w, w + 1):
            d = abs(dx) + abs(i - 5)
            cloth = dye if abs(dx) >= w - 1 or i in (1, 9) else linen
            if d <= 3:
                cloth = brass if d == 0 else "cyan_wool"
            put(-100 + dx, 73 + i, z, cloth)
            if i in (1, 2, 3, 7, 8, 9):
                put(-100 + dx, 73 + i, z - 1, cloth)
    for i in range(7):
        box(-100 + i, 87 - i//4, 626, -100 + i, 88 - i//4, 626, dye)
    put(-100, 89, 626, teal)

