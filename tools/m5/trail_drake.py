"""Draconis trail monuments. Local +z follows the trail."""


def build(put, variant):
    dark = "polished_blackstone"
    brick = "polished_blackstone_bricks"
    edge = "polished_deepslate"
    brass = "waxed_cut_copper"
    gold = "gold_block"
    ember = "shroomlight"
    light = "ochre_froglight"
    shade = "black_concrete"
    bone = "bone_block"
    ivory = "calcite"
    red = "red_nether_bricks"
    blocks = {}

    # Model the right half, sharing the centre seam.
    def box(x0, x1, y0, y1, z0, z1, mat):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    blocks[x, y, z] = mat

    def stroke(points, radius, depth, mat):
        for a, b in zip(points, points[1:]):
            n = max(abs(u - v) for u, v in zip(a, b))
            for i in range(n + 1):
                x, y, z = (round(u + (v - u) * i / n) for u, v in zip(a, b))
                box(max(0, x - radius), x + radius, y - radius, y + radius,
                    z - depth, z + depth, mat)

    next_row = 0
    for lo, hi, top, depth, mat in (
        (7, 12, 1, 4, brick), (7, 11, 2, 3, edge), (7, 10, 3, 3, brass),
        (7, 10, 12, 2, brick), (7, 11, 13, 3, dark), (7, 11, 14, 3, brass)
    ):

        box(lo, hi, next_row, top, -depth, depth, mat)
        next_row = top + 1
    for face in (-3, 3):
        box(8, 9, 4, 12, face, face, dark)
        box(8, 8, 6, 10, face, face, ember)
        for y in (5, 11):
            box(8, 8, y, y, face, face, gold)
    for y, x in enumerate((6, 6, 5, 4, 2, 0, 0), 10):
        box(x, 9, y, y, -2, 2, brick)
        for face in (-3, 3):
            box(x, x + 1, y, y, face, face, edge)
            box(x + 2, x + 2, y, y, face, face, brass)

    if variant == 0:
        # Paired ribs recede along the trail, behind the long snout.
        for z, height in ((0, 23), (3, 21), (5, 19)):
            stroke([(10, 4, z), (12, 11, z), (10, 16, z),
                    (5, height, z), (0, height, z)], 1, 1, bone)
            for x, y in ((11, 8), (12, 12), (10, 16)):
                box(x, x + 1, y, y, z - 1, z + 1, brass)
        for y, w in enumerate((4, 5, 6, 7, 7, 7, 6, 5, 4, 2), 17):
            box(0, w, y, y, -3, 3, bone)
        stroke([(5, 23, 0), (10, 26, 1), (12, 31, 3)], 2, 2, bone)
        stroke([(12, 31, 3), (12, 34, 4), (11, 36, 5)], 1, 1, ivory)
        stroke([(6, 20, 0), (12, 21, 1), (15, 24, 2)], 1, 1, ivory)
        for y, x in enumerate((2, 2, 3, 4), 19):
            box(x, 6, y, y, -4, -4, shade)
        box(3, 4, 20, 20, -4, -4, ember)
        box(5, 5, 21, 21, -4, -4, light)
        stroke([(1, 22, -4), (7, 25, -4)], 1, 1, ivory)
        box(0, 3, 15, 18, -6, -3, bone)
        box(1, 2, 17, 17, -6, -6, shade)
        box(0, 0, 18, 25, -5, -3, ivory)
        for x, y in ((1, 14), (3, 11), (5, 14)):
            box(x, x, y, 18 if x == 5 else 14, -5, -3, ivory)
    elif variant == 1:
        # Banded stacks flank a furnace with a hammer striking the anvil.
        for y in range(15, 32):
            band = y in (16, 24, 29, 31)
            w = 3 if band else 2
            box(10 - w, 10 + w, y, y, -w, w, brass if band else brick)
            if not band:
                for face in (-2, 2):
                    box(10, 10, y, y, face, face, ember)
        for x, h in ((9, 34), (10, 36), (11, 33)):
            box(x, x, 32, h, -1, 1, light if x == 10 else ember)
        stroke([(11, 8, 0), (15, 15, 0), (12, 22, 0)], 1, 1, edge)
        box(0, 7, 16, 25, -2, 2, red)
        for face in (-3, 3):
            for y, w in enumerate((3, 4, 5, 6, 6, 6, 5, 4, 3), 17):
                box(0, w, y, y, face, face, ember)
            for y, w in enumerate((4, 2, 2, 4, 5), 16):
                box(0, w, y, y, face, face, dark)
            box(0, 4, 22, 24, face, face, dark)
            box(3, 3, 22, 24, face, face, gold)
        box(0, 7, 26, 26, -3, 3, edge)
        box(0, 1, 25, 33, -1, 1, dark)
        box(0, 1, 30, 31, -1, 1, brass)
    else:
        # Open crown with a vertical pupil and swept wing blades.
        for y, x in enumerate((3, 5, 7, 8, 9, 10, 10, 10, 9, 8, 7, 5, 3), 16):
            box(x - 2, x + 1, y, y, -2, 2, dark)
            for face in (-3, 3):
                box(x - 2, x, y, y, face, face, brass)
                box(x - 2, x - 2, y, y, face, face, gold)
            if 19 <= y <= 25:
                box(0, x - 3, y, y, -1, 1, ember)
                box(0, 3 - abs(y - 22), y, y, -1, 1, light)
                box(0, int(abs(y - 22) <= 1), y, y, -1, 1, shade)
        box(0, 2, 28, 30, -2, 2, dark)
        box(0, 0, 28, 36, -2, 2, gold)
        for i in range(3):
            x = 15 - 3 * i
            stroke([(9 - 3 * i, 21 + 3 * i, 0),
                    (x, 26 + 3 * i, 1), (x, 30 + 3 * i, 2)], 1, 1, brick)
            stroke([(x, 26 + 3 * i, 0), (x, 30 + 3 * i, 1)], 0, 1, brass)

    for (x, y, z), material in blocks.items():
        put(x, y, z, material)
        if x:
            put(-x, y, z, material)

