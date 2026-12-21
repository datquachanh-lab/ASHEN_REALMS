"""The Hours Ascendant, north sanctuary of the Eternal Nexus."""
from math import cos, pi, sin


def build(put):
    stone, white, rib = "quartz_bricks", "smooth_quartz", "quartz_pillar"
    gold, brass, light = "gold_block", "waxed_cut_copper", "sea_lantern"
    night, blue, ice = "blue_terracotta", "lapis_block", "light_blue_stained_glass"
    violet, gem = "purple_stained_glass", "amethyst_block"

    def column(x, z, low, high, material):
        for y in range(low, high + 1):
            put(x, y, z, material)

    def jewel(x, y, z, radius, height):
        for h in range(-height, height + 1):
            r = round(radius * (1 - abs(h) / height))
            for u in range(-r, r + 1):
                for v in range(abs(u) - r, r - abs(u) + 1):
                    shell = abs(u) + abs(v) == r
                    m = violet if shell else gem
                    if u == v == 0:
                        m = light
                    put(x + u, y + h, z + v, m)

    for sign in (-1, 1):
        # Stepped octave of pipes with recessed lapis flutes and gilded collars.
        for a, z, peak, r in ((26, -62, 127, 3), (33, -60, 135, 3),
                              (41, -55, 154, 5), (47, -48, 139, 3),
                              (50, -41, 130, 3), (49, -34, 123, 2)):
            x = sign * a
            for h in range(100, peak + 1):
                t = peak - h
                collar = h in (101, 105, 106) or t in (10, 12)
                w = r + 1 if h <= 105 or collar else r
                if t < 10:
                    w = round(r * t / 11)
                for u in range(-w, w + 1):
                    for v in range(-w, w + 1):
                        if abs(u) + abs(v) > w + w // 2:
                            continue
                        m = stone
                        if t < 10:
                            m = gold if not u or not v else blue
                            if t == 1:
                                m = light
                        elif collar:
                            m = gold if h != 106 else brass
                        elif h > 106:
                            m = rib if u and v else night
                            if not u and abs(v) == w:
                                m = light if t % 9 == 5 else blue
                        put(x + u, h, z + v, m)
            if r >= 3:
                jewel(x, peak - 11, z + r + 1, 2, 4)

        # Open pointed arcade beneath the wings.
        for j in range(3):
            for i in range(13):
                x = sign * (7 + j * 12 + i)
                d = min(i, 12 - i)
                top = 109 + j * 2 + (0, 1, 4, 6, 7, 8, 9)[d]
                for z in range(-58, -53):
                    column(x, z, 100 if d < 2 else top - 3, top, stone)
                    put(x, top, z, white)
                column(x, -53, 100 if d < 2 else top - 2, top - 1, rib)
                put(x, top, -53, gold)
                if d == 6:
                    jewel(x, top - 4, -53, 1, 2)

        # Swept pinions. Each shaft bows away from the viewer at its tip.
        for k in range(6):
            end = 40 - k * 2
            for a in range(12, end + 1):
                u = (a - 12) / (end - 12)
                center = round(126 - k * 2 + (23 - 5 * k) * u ** 1.65 - 4 * sin(pi * u))
                z = -45 - round(6 * u * u) + k
                width = round((2.3 - 0.14 * k) * (1 - u ** 5))
                for v in range(-width, width + 1):
                    y = center + v
                    column(sign * a, z - 1, y, y, stone)
                    put(sign * a, y, z, white)
                    if v == width:
                        put(sign * a, y, z + 1, gold if k == 0 or u > .84 else rib)
                    elif v == -width:
                        put(sign * a, y, z, brass if k == 0 else night)
                    elif v == 0 and u < .68:
                        put(sign * a, y, z + 1, gold if k % 2 == 0 else light)

    # Pierced dial with gold rims, twelve luminous hour marks and a tilted orbit.
    for x in range(-18, 19):
        for h in range(-18, 19):
            r = (x*x + h*h) ** .5
            if 14 <= r < 17.6:
                for z in range(-47, -43):
                    m = gold if r < 15 or r >= 16.6 else night
                    put(x, 125 + h, z, m)
    for i in range(12):
        angle = i * pi / 6
        x, h = round(16 * cos(angle)), round(16 * sin(angle))
        jewel(x, 125 + h, -43, 2 if i % 3 == 0 else 1, 3 if i % 3 == 0 else 2)
    for i in range(480):
        theta = i * pi / 240
        x, z = round(21 * cos(theta)), round(10 * sin(theta))
        y = 125 + round(.31 * x - .24 * z)
        column(x, -45 + z, y, y + 1, gold)

    # Five spires above the dial, stepping up to the violet keystone.
    for x, height in ((-12, 146), (-7, 151), (0, 158), (7, 151), (12, 146)):
        base = 125 + round((16**2 - x*x) ** .5)
        for y in range(base, height + 1):
            w = round(2 * (height - y) / (height - base))
            for u in range(-w, w + 1):
                for v in range(-w, w + 1):
                    put(x + u, y, -45 + v, gold if abs(u) == w else white)
        jewel(x, height - 5, -46, 2, 4)

    # Eight rays of the blue star, carried in front of the orbital band.
    for x in range(-9, 10):
        for h in range(-10, 11):
            a, b = sorted((abs(x), abs(h)))
            axial = a <= 4 * (1 - b / (10 if abs(h) > abs(x) else 9)) ** 2
            diagonal = b <= 7 and b - a <= (7 - b) / 2
            if axial or diagonal:
                depth = max(0, 3 - (a + b) // 3)
                put(x, 119 + h, -34, blue)
                for dz in range(1, depth + 2):
                    m = ice if dz > depth else blue
                    if a == 0 or (a == b and b <= 4):
                        m = light
                    put(x, 119 + h, -34 + dz, m)
