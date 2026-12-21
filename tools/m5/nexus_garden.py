"""Mirrored gardens of the Council. Coordinates are local to each bank."""
from math import hypot

IVORY = "smooth_quartz"
GOLD = "gold_block"
JADE = "waxed_oxidized_cut_copper"
LIGHT = "sea_lantern"
PEARL = "pearlescent_froglight"
WOOD = "dark_oak_wood"
LEAF = "_leaves[distance=7,persistent=true,waterlogged=false]"
GREEN = "azalea" + LEAF
BLOOM = "flowering_azalea" + LEAF
PINK = "cherry" + LEAF


def disk(radius):
    for u in range(-radius, radius + 1):
        for v in range(-radius, radius + 1):
            d = hypot(u, v)
            if d <= radius + .35:
                yield u, v, d


def build(put):
    for side in (-1, 1):
        def block(x, y, z, material):
            put(side * x, y, z, material)

        # Pool, starburst mosaic beneath the glass and raised pearl lip.
        for u, v, d in disk(8):
            x, z = 33 + u, 18 + v
            ray = not u or not v or abs(u) == abs(v)
            block(x, 100, z, LIGHT if ray else JADE)
            block(x, 101, z, IVORY if d > 7 else
                  "light_blue_stained_glass" if ray else "cyan_stained_glass")
            if d > 7:
                block(x, 102, z, GOLD if ray else IVORY)
        for y, radius, material in [(102, 3, JADE), (103, 2, GOLD), (104, 1, LIGHT),
                                    (105, 2, IVORY), (106, 1, PEARL), (107, 0, GOLD)]:
            for u, v, _ in disk(radius):
                block(33 + u, y, 18 + v, material)

        # Fluted pedestals flare out to carry the overhanging garden beds.
        for x, z, top, radius in [(43, 8, 106, 6), (43, 28, 106, 6), (51, 18, 112, 8)]:
            for y in range(100, top + 1):
                depth = top - y
                width = radius - min(4, max(0, depth - 1))
                for u, v, d in disk(width):
                    if depth == 0:
                        m = "moss_block" if d < radius - 1 else IVORY
                    elif depth == 1:
                        m = GOLD if d > radius - 1 else JADE
                    else:
                        m = LIGHT if not u or not v else JADE if depth == 3 else IVORY
                    block(x + u, y, z + v, m)
            for u, v, d in disk(radius):
                if d <= radius - .6 or abs(v) < 3:
                    continue
                n = (u * 7 + v * 13 + z + side) % 11
                for i in range(1 + n % 4):
                    block(x + u, top - i, z + v, BLOOM if i == 0 and n < 5 else GREEN)
                block(x + u, top + 1, z + v, GREEN if n > 2 else BLOOM)

            # Crooked limbs with layered clouds of blossom and pendant lights.
            for h in range(1, 11):
                for u, v, _ in disk(1 if h <= 6 else 0):
                    block(x + u, top + h, z + v, WOOD)
            for dx, dz, height in [(-5, 1, 7), (2, -4, 8), (3, 3, 9), (0, 0, 11)]:
                prev = 0
                for t in range(6):
                    a, b = round(dx * t / 5), round(dz * t / 5)
                    block(x + prev, top + height - 5 + t, z + b, WOOD)
                    prev = a
                    for h in (height - 5 + t, height - 4 + t):
                        block(x + a, top + h, z + b, WOOD)
                cx, cy, cz = x + dx, top + height, z + dz
                for h, r in [(-1, 2), (0, 4), (1, 3), (2, 1)]:
                    for u, v, d in disk(r):
                        n = (u * 13 + v * 7 + dx + side * h) % 17
                        if d > r - .3 and n < 5:
                            continue
                        block(cx + u, cy + h, cz + v, BLOOM if h < 0 or n == 0 else PINK)
                        if h == 0 and d > 3 and n in (7, 12):
                            block(cx + u, cy - 1, cz + v, PINK)
                            block(cx + u, cy - 2, cz + v, PEARL if n == 7 else PINK)

        # Two flights climb from the processional side to the lower beds.
        for z in (8, 28):
            for step in range(7):
                for v in range(-2, 3):
                    for h in range(step + 1):
                        m = GOLD if abs(v) == 2 and h == step else IVORY
                        block(32 + step, 100 + h, z + v, m)

        # Tapered pinnacles cradle faceted luminous pearls in four gold claws.
        for x, z, base in [(56, 5, 132), (56, 34, 126), (30, 36, 114)]:
            for y in range(100, base + 1):
                r = 3 if y < 103 else 2 if y < base - 8 or y >= base - 2 else 1
                for u, v, d in disk(r):
                    m = GOLD if y in (102, base - 9, base - 2, base) else IVORY
                    if m == IVORY and d >= 2 and (not u or not v):
                        m = JADE
                    block(x + u, y, z + v, m)
            for h, r in enumerate((0, 1, 2, 1, 0), 1):
                for u, v, _ in disk(r):
                    block(x + u, base + h, z + v, PEARL)
            for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                last = 2
                for h, r in enumerate((2, 3, 3, 3, 3, 2, 1, 0)):
                    block(x + u * last, base + h, z + v * last, GOLD)
                    block(x + u * r, base + h, z + v * r, GOLD)
                    last = r
            for h in range(8, 13):
                block(x, base + h, z, LIGHT if h == 12 else GOLD)
