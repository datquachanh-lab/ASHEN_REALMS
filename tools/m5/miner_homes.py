"""Khazrund ore terraces, facing inward toward the central forge."""


def build(put, protected):
    slate = 'deepslate_bricks'
    rock = 'tuff_bricks'
    trim = 'polished_blackstone_bricks'
    steel = 'polished_andesite'
    iron = 'iron_block'
    bronze = 'waxed_exposed_cut_copper'
    copper = 'waxed_cut_copper'
    green = 'waxed_oxidized_cut_copper'
    wood = 'dark_oak_wood'
    lamp = 'shroomlight'
    fire = 'ochre_froglight'
    coal = 'coal_block'

    for sign in (-1, 1):
        town = {}

        def box(x, y, z, w, h, d, material):
            for a in range(x, x+w):
                for b in range(y, y+h):
                    for c in range(z, z+d):
                        town[sign*a, b, c] = material

        def gear(x, y, z, r):
            for u in range(-r-1, r+2):
                for v in range(-r-1, r+2):
                    a, b = sorted((abs(u), abs(v)))
                    radius = max(b, .72*(a+b))
                    if radius < 1.5:
                        m = fire if not b else iron
                    elif r-1 <= radius <= r:
                        m = copper
                    elif radius <= r+1 and min(a, b-a) == 0:
                        m = bronze
                    else:
                        continue
                    box(x, y+u, z+v, 1, 1, 1, m)

        def house(x, y, z, n, floors):
            # Soot-dark posts, inset amber windows and open ground-floor bays.
            body = ('bricks', rock, slate, 'red_terracotta')[n % 4]
            roof = (green, copper, bronze)[n % 3]
            box(x, y, z-7, 13, 1, 15, steel)
            for i in range(floors):
                h = y+7*i
                box(x, h+1, z-7, 13, 6, 1, body)
                box(x, h+1, z+7, 13, 6, 1, body)
                box(x+12, h+1, z-6, 1, 6, 13, body)
                box(x-1, h+7, z-8, 15, 1, 17, trim)
                for v in range(-7, 8):
                    a = abs(v)
                    if i or a > 1:
                        box(x, h+1, z+v, 1, 6, 1, body)
                    else:
                        box(x, h+5, z+v, 1, 2, 1, bronze)
                        continue
                    if a in (2, 7):
                        box(x-1, h+1, z+v, 2, 6, 1, wood)
                        for k in (1, 6):
                            box(x-1, h+k, z+v, 1, 1, 1, bronze)
                    elif a in (3, 4, 5, 6) or a < 2:
                        box(x, h+2, z+v, 1, 3, 1, lamp if a in (0, 4, 5) else 'orange_stained_glass')
                        box(x-1, h+1, z+v, 1, 1, 1, steel)
                        box(x-1, h+5, z+v, 1, 1, 1, roof)
                for s in (-1, 1):
                    for k in (3, 6, 9):
                        box(x+k, h+2, z+s*7, 2, 3, 1, lamp)
                    box(x+4, h+1, z+s*4, 6, 1, 2, 'spruce_planks')
                    box(x+7, h+2, z+s*4, 1, 1, 1, fire)
            top = y+7*floors
            for v in range(-9, 10):
                rise = (9-abs(v))//2
                box(x, top+1, z+v, 13, rise, 1, wood)
                box(x-2, top+rise+1, z+v, 17, 1, 1, trim if abs(v) in (9, 0) else roof)
                box(x-2, top+rise+1, z+v, 1, 1, 1, bronze)
            gear(x-1, top+2, z, 2)
            # Banded smokestack with a lit vent below the cap.
            cap = min(124, top+10+n%5)
            box(x+7, top+1, z+2, 4, cap-top, 4, slate)
            for k in (top+6, cap-3, cap):
                box(x+7, k, z+2, 4, 1, 4, bronze)
            box(x+7, cap-2, z+3, 4, 2, 2, lamp)
            box(x+8, cap, z+3, 2, 1, 2, coal)

        # Raised smelter row, a stone viaduct over the two ore roads.
        box(78, 73, -65, 23, 3, 121, slate)
        box(78, 76, -65, 23, 1, 121, rock)
        box(78, 75, -65, 1, 1, 121, bronze)
        box(81, 76, -65, 2, 1, 121, 'spruce_planks')
        for z in range(-64, 55, 10):
            box(78, 62, z, 22, 11, 4, rock)
            box(78, 62, z, 2, 11, 4, trim)
            box(78, 66, z+1, 1, 4, 2, lamp)
            box(78, 77, z, 1, 2, 1, trim)
            box(78, 79, z, 1, 1, 1, lamp)
            for k in range(3):
                box(78, 70+k, max(-65,z-1-k), 2, 1, 6+2*k, steel)
        for i, z in enumerate((-54, -30, -6, 18, 42)):
            house(86, 76, z, i+sign, (3, 2, 4, 2, 3)[(i+sign)%5])

        # Retain a broad gate on the lower street, offset on each bank.
        gate = -30 if sign > 0 else 18
        for i, z in enumerate((-54, -30, -6, 18, 42)):
            if z == gate:
                continue
            house(60, 61, z, i+2*sign, 1+(i%2))
            # Street furnace, clinker bins and stacked ingots.
            box(57, 62, z-7, 3, 5, 5, trim)
            box(57, 63, z-6, 1, 2, 3, lamp)
            box(57, 63, z-5, 1, 2, 1, fire)
            box(57, 66, z-7, 3, 1, 5, copper)
            box(56, 62, z+4, 3, 1, 3, wood)
            box(56, 63, z+4, 2, 1, 3, coal if i%2 else iron)
            box(57, 64, z+5, 1, 1, 2, coal if i%2 else bronze)

        # Mine headframe and winding drum above each passage.
        for v in (-10, 10):
            box(60, 62, gate+v-1, 6, 36, 3, trim)
            for h in (65, 73, 81, 89, 97):
                box(59, h, gate+v-1, 8, 1, 3, bronze)
        box(59, 75, gate-11, 20, 2, 23, slate)
        box(59, 76, gate-11, 1, 1, 23, copper)
        box(60, 96, gate-11, 6, 2, 23, trim)
        box(60, 85, gate-10, 6, 2, 21, steel)
        for k in range(9):
            for s in (-1, 1):
                box(61, 77+k, gate+s*(9-k)-1, 3, 1, 3, wood)
                box(61, 95-k, gate+s*(9-k)-1, 3, 1, 3, wood)
        for t in range(-6, 7):
            for s in (-1, 1):
                box(60, 86+t, gate+s*t-1, 1, 1, 3, trim)
        gear(59, 86, gate, 8)
        box(58, 85, gate-1, 2, 3, 3, bronze)
        box(58, 86, gate, 1, 1, 1, fire)

        # A full-block stair to the high walk on the quiet side of town.
        start = 26 if sign > 0 else -51
        for k in range(16):
            box(74, 62, start+k, 4, k, 1, slate)
            box(74, 61+k, start+k, 4, 1, 1, steel)
            box(74, 62+k, start+k, 1, 1, 1, bronze)
        for (x, y, z), m in town.items():
            if y > 72 or not protected(x, z):
                put(x, y, z, m)

