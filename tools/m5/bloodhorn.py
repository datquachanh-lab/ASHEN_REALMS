"""Bloodhorn encampment. Local positive x runs away from the bridge."""
from math import sqrt


def build(put, protected):
    hide, ochre, russet = 'red_wool', 'yellow_terracotta', 'red_terracotta'
    timber, planks = 'dark_oak_wood', 'spruce_planks'
    bone, ivory = 'bone_block', 'calcite'
    band, dark = 'waxed_exposed_cut_copper', 'polished_blackstone_bricks'
    coal, iron = 'coal_block', 'iron_block'
    glow, amber = 'shroomlight', 'ochre_froglight'

    for side in (-1, 1):
        camp = {}

        def box(x, y, z, w, h, d, mat):
            for u in range(x, x+w):
                for v in range(y, y+h):
                    for t in range(z, z+d):
                        camp[side*u, v, t] = mat

        def stake(x, z, top):
            box(x, 66, z, 1, top-65, 1, timber)
            for y, mat in ((67, band), (top-2, band), (top-1, glow)):
                box(x, y, z, 1, 1, 1, mat)

        def lodge(cx, cz, r, tall, color):
            # A raised ridge, low scalloped edges and contrasting sewn panels.
            eave = 77 if r > 9 else 71
            for x in range(-r, r+1):
                for z in range(-r, r+1):
                    a, b = sorted((abs(x), abs(z)))
                    dist = max(b, (a+b)*.72)
                    if dist > r+.2:
                        continue
                    u, v = cx+x, cz+z
                    box(u, 65, v, 1, 1, 1, planks if b > 3 else russet)
                    if dist >= r-1.5 and not (z > 0 and abs(x) <= 4):
                        box(u, 66, v, 1, eave-65, 1, russet if z < 0 else color)
                        box(u, 66, v, 1, 2, 1, timber)
                        if b == r and a in (1, 2, 3):
                            box(u, 69, v, 1, 2, 1, glow)
                    h = eave+round(tall*(1-sqrt(dist/r)))
                    if dist < 1:
                        h = eave+tall
                    low = eave+round(tall*(1-sqrt(min(1, (dist+1)/r))))
                    m = color
                    if a == 0 or a == b:
                        m = timber
                    elif dist > r-1 or a == 1:
                        m = band
                    elif dist > r-3 and a%3 == 0 or dist < .33*r:
                        m = ochre if color == hide else hide
                    box(u, low, v, 1, h-low+1, 1, m)
            for s in (-1, 1):
                for t in (-1, 1):
                    a = round(r*.68)
                    stake(cx+s*a, cz+t*a, eave+3)
                    for i in range(4):
                        box(cx+s*(i//2), eave+tall-1+i, cz, 1, 2, 1, timber)
                stake(cx+s*r, cz, eave+2)
                stake(cx+s*min(5, r-1), cz+r-1, eave+1)
                box(cx+s*3, 66, cz-1, 1, 1, 3, timber)
            box(cx, eave-3, cz, 1, tall+4, 1, timber)
            box(cx, eave-4, cz, 1, 1, 1, amber)

        lodge(30, -35, 13, 22 if side < 0 else 17, hide if side < 0 else ochre)
        # Forward lintel carries the split-jaw trophy over the NPC approach.
        box(15, 77, -25, 31, 2, 5, timber)
        for s in (-1, 1):
            x = 30+10*s
            box(x-1, 66, -29, 3, 12, 4, dark)
            for y in (68, 74, 77):
                box(x-1, y, -29, 3, 1, 4, band)
            # Arcing tusks flare out, then turn back toward the crown.
            for h in range(30):
                off = round(5-(h-12)**2/30)
                u = x+s*off
                z = -27+min(7, h//2)
                r = 2 if h < 6 else 1 if h < 23 else 0
                m = band if h in (2, 6, 14, 15) else bone if h < 23 else ivory
                box(u-r, 67+h, z-r, 2*r+1, 2, 2*r+1, m)
                if h >= 23:
                    box(min(u, u+s), 67+h, z-1, 2, 1, 2, ivory)
            # Chevron war cloth and braziers flank the opening.
            for j in (-1, 0, 1):
                box(30+s*7+j, 71+abs(j), -23, 1, 7-abs(j), 1, hide)
                box(30+s*7+j, 73+abs(j), -23, 1, 1, 1, ivory)
            box(30+s*6, 66, -26, 2, 3, 2, dark)
            box(30+s*6, 69, -26, 2, 1, 2, glow)

        skull = ('..#####..', '.#######.', '#########', '#oo###oo#',
                 '.oo###oo.', '..##.##..', '..#####..', '..#.#.#..')
        for j, row in enumerate(skull):
            for i, c in enumerate(row):
                if c != '.':
                    box(26+i, 83-j, -22, 1, 1, 3, ivory if c == '#' else coal)
                    if c == 'o' and j == 4:
                        box(26+i, 83-j, -20, 1, 1, 1, glow)
        if side < 0:
            # Krag's high seat and a pair of stepped horn standards.
            for i in range(3):
                box(24+i, 66+i, -45, 13-2*i, 1, 7-i, dark)
            box(28, 69, -44, 5, 9, 1, timber)
            box(29, 69, -43, 3, 7, 1, hide)
            box(28, 69, -43, 5, 1, 3, hide)
            for s in (-1, 1):
                for i in range(5):
                    box(30+s*(2+i), 71+2*i, -43, 1, 3, 1, bone)
                box(30+s*2, 70, -43, 1, 1, 3, band)
                box(30+s*5, 66, -36, 2, 1, 6, planks)
            for z in range(-38, -23):
                box(29, 65, z, 3, 1, 1, hide)
        else:
            # Zul's furnace, iron striking table and racks of unworked ribs.
            box(25, 66, -45, 11, 9, 5, dark)
            box(27, 67, -41, 7, 4, 1, glow)
            box(29, 67, -41, 3, 3, 1, amber)
            for y in (66, 71, 74):
                box(25, y, -41, 11, 1, 1, band)
            box(28, 75, -44, 5, 20, 4, dark)
            for y in (84, 91, 94):
                box(28, y, -44, 5, 1, 4, band)
            box(29, 92, -41, 3, 2, 1, glow)
            box(28, 66, -37, 5, 1, 3, iron)
            box(29, 67, -37, 3, 2, 3, dark)
            box(27, 69, -37, 7, 1, 3, iron)
            for z in range(-39, -29, 2):
                box(37, 66, z, 2, 4, 1, bone)
                box(36, 70, z, 2, 2, 1, ivory)
            box(36, 68, -39, 1, 1, 11, timber)

        # Satellite lodges and cook pits away from the main road.
        sites = ([(37, 0), (20, 34), (51, 39), (18, -56)] if side < 0 else
                 [(41, 0), (51, 21), (23, 39), (52, -53), (22, -56)])
        for n, (x, z) in enumerate(sites):
            lodge(x, z, 6, 9+n%3, hide if n%2 == 0 else ochre)
            box(x-1, 66, z-3, 3, 1, 2, dark)
            box(x, 67, z-3, 1, 1, 1, glow)
        for (x, y, z), mat in camp.items():
            if y > 76 or not protected(x, z):
                put(x, y, z, mat)



