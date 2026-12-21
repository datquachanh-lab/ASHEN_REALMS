"""Khaz elevated ore line with a west loading spur at the transfer hall."""

STONE = 'deepslate_bricks'
RIM = 'polished_blackstone'
RIB = 'polished_basalt'
COPPER = 'waxed_cut_copper'
BRASS = 'waxed_exposed_cut_copper'
LIGHT = 'ochre_froglight'
WOOD = 'dark_oak_planks'


def build(put, protected):
    def span(west, length):
        def point(i, u):
            return (-130-i, 94+u) if west else (-130+u, i-120)

        def post(i, u, low, high, material):
            x, z = point(i, u)
            for y in range(low, high+1):
                put(x, y, z, material)

        # Displace whole footings around protected roads. Corbels always
        # start above the seven-block headroom even on unsupported spans.
        piers = []
        for target in range(10, length, 18):
            for offset in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5):
                p = target + offset
                if p < 6 or p > length-3 or (piers and p-piers[-1] < 11):
                    continue
                if not west and abs(p-214) < 7:
                    continue
                if any(protected(*point(i, u)) for i in range(p-1, p+2)
                       for u in range(-4, 5)):
                    continue
                piers.append(p)
                break

        for p in piers:
            for i in range(p-1, p+2):
                for u in range(-4, 5):
                    post(i, u, 62, 63, STONE)
                    post(i, u, 64, 64, RIM)
                    if 2 <= abs(u) <= 3:
                        post(i, u, 65, 70, RIB if i == p else STONE)
                    if abs(u) == 4 and i == p:
                        post(i, u, 65, 69, RIM)
                        post(i, u, 67, 67, BRASS)
                    post(i, u, 71, 71, RIM)
                    post(i, u, 72, 73, STONE)
            for sign in (-1, 1):
                for step in range(-6, 7):
                    i = p + step
                    if i < (5 if west else 0) or i > length:
                        continue
                    if not west and abs(i-214) <= 4:
                        continue
                    base = 69 + max(0, abs(step)-2)
                    for u in (2, 3):
                        post(i, sign*u, base, 73, STONE)
                    post(i, sign*4, base, 73, RIM)
                    post(i, sign*4, base, base, COPPER if not step else BRASS)

        direction = 'east_west' if west else 'north_south'
        for i in range(5 if west else 0, length+1):
            end = i == length or i == 0
            hall = not west and abs(i-214) <= 4
            for u in range(-4, 5):
                if abs(u) in (0, 3, 4) or i % 4 == 0 or hall or end:
                    post(i, u, 74, 74, RIM if abs(u) == 4 else STONE)
                deck = RIM if abs(u) == 4 else WOOD
                if abs(u) <= 1 and i % 2 == 0:
                    deck = 'spruce_planks'
                post(i, u, 75, 75, deck)
                if end or (abs(u) == 4 and not (hall and u == -4 and abs(i-214) < 4)):
                    post(i, u, 76, 77, RIM)
                    if i in piers or (end and abs(u) == 3):
                        post(i, u, 77, 77, COPPER)
                        post(i, u, 78, 78, LIGHT)
                        post(i, u, 79, 79, RIM)
            if not end:
                post(i, 0, 76, 76, f'rail[shape={direction},waterlogged=false]')

        # Riveted portal frames break up the long sightlines.
        for p in piers[::3]:
            for sign in (-1, 1):
                post(p, sign*4, 79, 83, RIB)
                post(p, sign*3, 81, 83, RIM)
                post(p, sign*2, 82, 83, BRASS)
            for u in range(-4, 5):
                post(p, u, 83, 83, RIM)
                post(p, u, 84, 84, COPPER if abs(u) >= 3 else STONE)
            post(p, 0, 82, 82, LIGHT)

    span(False, 324)
    span(True, 182)
    for x in range(-134, -131):
        put(x, 76, 94, 'rail[shape=east_west,waterlogged=false]')
    put(-131, 76, 94, BRASS)
