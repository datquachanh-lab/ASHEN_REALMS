"""Runesmith Dain's vaulted foundry and monumental hammer, facing south."""


def build(put):
    ash = 'deepslate_bricks'
    black = 'polished_blackstone'
    grey = 'polished_andesite'
    brass = 'waxed_cut_copper'
    gold = 'gold_block'
    lamp = 'ochre_froglight'
    glow = 'shroomlight'
    glass = 'orange_stained_glass'
    iron = 'iron_block'

    def column(x, z, lo, hi, block):
        for y in range(lo, hi + 1):
            put(x, y, z, block)

    def square(radius, low, high, block):
        for x in range(32 - radius, 33 + radius):
            for z in range(-46 - radius, -45 + radius):
                column(x, z, low, high, block)

    # Andesite forecourt with a chevron path between raised casting races.
    for z in range(-54, -25):
        for x in range(20, 43):
            d = abs(x - 32)
            tile = 'stone_bricks' if d <= 1 else grey
            if d == 2 or (d < 2 and (z - d) % 6 == 0):
                tile = 'deepslate_tiles'
            put(x, 61, z, tile)
            if -44 <= z <= -29 and 3 <= d <= 5:
                put(x, 62, z, glow if d == 4 else black)
                put(x, 63, z, glass if d == 4 else brass if z % 4 == 0 else ash)
                if z in (-44, -29):
                    put(x, 62, z, black)
                    put(x, 63, z, brass)

    # The barrel vault sits on transverse ribs. Narrow glowing lancets pierce
    # the dark outer wall between its buttresses.
    for z in range(-53, -32):
        rib = (z + 53) % 5 == 0
        for x in range(22, 43):
            d = abs(x - 32)
            roof = 80 - max(0, d - 3)
            column(x, z, roof - 2, roof, grey if rib else ash)
            if d >= 9 or z == -53:
                column(x, z, 62, roof - 1, black if rib else ash)
                put(x, 64, z, grey)
                put(x, 72, z, brass)
                if (z + 53) % 5 == 2 and d >= 9:
                    column(x, z, 66, 70, glass if d == 10 else glow)
            if rib and 6 <= d <= 8:
                column(x, z, roof - 5, roof - 3, grey)
                put(x, roof - 5, z, brass)
            if rib and d == 2:
                column(x, z, 74, 77, 'chain')
                put(x, 73, z, lamp)
                put(x, 72, z, brass)

    # Three receding, chamfered archivolts frame a luminous central keystone.
    for z, span, crown, stone in ((-27, 7, 76, grey), (-30, 6, 75, black),
                                  (-33, 5, 74, grey)):
        for x in range(22, 43):
            d = abs(x - 32)
            soffit = crown - max(0, d - 2)
            for depth in range(3):
                front = depth == 0
                if d >= span:
                    column(x, z-depth, 62, 74, ash)
                    if d in (span, 9) and front:
                        column(x, z, 62, 73, stone)
                        for y in (63, 70, 73):
                            put(x, y, z, brass)
                        column(x, z, 66, 68, lamp)
                    if d == 8 and front:
                        column(x, z, 65, 71, black)
                if d < span:
                    column(x, z-depth, soffit, crown+2, ash)
                    if front:
                        column(x, z, soffit, soffit+1, stone)
                        put(x, soffit+2, z, brass)
                if z == -33:
                    column(x, z-depth, 75, 80-max(0, d-3), ash)
        column(32, z+1, crown-1, crown+2, gold)
        column(32, z+1, crown, crown+1, lamp)

    # Twin copper-banded vents flank the portal.
    for cx in (24, 40):
        for x in range(cx-2, cx+3):
            for z in range(-33, -28):
                r = max(abs(x-cx), abs(z+31))
                if r <= 1:
                    column(x, z, 75, 85, black)
                    column(x, z, 82, 84, glow if x == cx or z == -31 else ash)
                for y in (75, 81, 85):
                    put(x, y, z, brass if r == 2 else ash)
                if r == 1:
                    put(x, 86, z, grey)

    # A glowing crucible takes the central load, with an apron on all sides.
    square(4, 62, 63, black)
    square(4, 64, 64, brass)
    square(3, 65, 69, glass)
    square(2, 65, 69, glow)
    for sx in (-1, 1):
        for sz in (-1, 1):
            column(32+3*sx, -46+3*sz, 65, 69, black)
        for z in (-38, -42, -49):
            x = 32+7*sx
            put(x, 62, z, grey)
            put(x, 63, z, 'anvil[facing=east]')
            put(x+sx, 62, z, 'smithing_table')
    square(4, 70, 70, brass)
    square(4, 71, 72, ash)
    square(3, 73, 82, black)
    square(4, 83, 84, grey)
    square(4, 85, 85, brass)
    square(3, 86, 87, ash)

    # A wrapped haft and two broad striking faces read in silhouette above
    # the vents. The diamond rune repeats on the reverse.
    square(2, 88, 102, black)
    for y in (88, 92, 96, 100, 102):
        square(2, y, y, brass)
    for x in range(22, 43):
        d = abs(x-32)
        bevel = 1 if d in (4, 5, 10) else 0
        for z in range(-50, -41):
            edge = abs(z+46)
            if edge == 4 and d < 7:
                continue
            trim = bevel + int(edge >= 3)
            lo, hi = 103 + trim, 113 - trim
            column(x, z, lo, hi, iron if d >= 9 else ash)
            for y in (lo, hi):
                put(x, y, z, grey)
            if d in (6, 8):
                column(x, z, lo, hi, brass)
        if d <= 3:
            for z in (-50, -42):
                for y in range(104, 113):
                    if abs(y-108) + d == 3:
                        put(x, y, z, gold)
                    elif d == 0:
                        put(x, y, z, lamp)
