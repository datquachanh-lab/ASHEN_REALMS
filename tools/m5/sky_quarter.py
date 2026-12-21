"""Seraphim street modules. Origin at the centre of the paved plot."""
from functools import lru_cache
from math import cos, sin, hypot, pi, sqrt


@lru_cache(maxsize=4)
def _quarter(variant):
    ivory = 'smooth_quartz'
    pearl = 'calcite'
    column = 'quartz_pillar'
    gold = 'gold_block'
    trim = 'waxed_exposed_cut_copper'
    jade = 'waxed_oxidized_cut_copper'
    lapis = 'lapis_block'
    blue = 'blue_concrete'
    sky = 'light_blue_stained_glass'
    glass = 'cyan_stained_glass'
    light = 'sea_lantern'
    warm = 'ochre_froglight'
    oak = 'dark_oak_wood'
    seat = 'birch_planks'
    tile = (lapis, jade, 'prismarine_bricks', blue)[variant]
    vox = {}

    def box(x, y, z, w, h, d, mat):
        for i in range(x, x+w):
            for k in range(z, z+d):
                for j in range(y, y+h):
                    vox[i, 107+j, k] = mat

    def p(x, y, z, mat):
        vox[x, 107+y, z] = mat

    def pillar(x, z, h):
        box(x, 1, z, 1, h, 1, column)
        for y in (1, h-2):
            p(x, y, z, trim)
        p(x, h-1, z, light)
        p(x, h, z, gold)

    def dome(x, y, z, r, rise, color):
        # Adjacent curved courses overlap vertically, even near the spring line.
        for i in range(-r, r+1):
            for k in range(-r, r+1):
                d = hypot(i, k)
                if d > r+.22:
                    continue
                def profile(t):
                    return round(rise*sqrt(max(0, 1-(t/r)**2)))
                a, b = profile(d+1), profile(d)
                m = gold if not i*k else ivory if abs(i) == abs(k) else color
                box(x+i, y+a, z+k, 1, b-a+1, 1, m)
                if d >= r-1:
                    p(x+i, y, z+k, trim)
        for j, m in enumerate((gold, light, gold, column), 1):
            p(x, y+rise+j, z, m)

    def leaf(x, y, z, radius, length, color):
        # Tapered leaf roof with a raised midrib, curved flanks and turned-up tips.
        for v in range(-length, length+1):
            w = max(1, round(radius*(1-(v/length)**2)))
            for i in range(-w, w+1):
                h = y+radius-abs(i)+int(abs(v) == length)
                m = gold if not i else ivory if abs(i) == w else color
                box(x+i, h-1, z+v, 1, 2, 1, m)
        p(x, y+radius+2, z+length, light)

    def arch(x, z, r, h):
        for s in (-1, 1):
            pillar(x+s*r, z, h)
            for i in range(r+1):
                y = h-i
                box(x+s*i, y, z, 1, i+1, 1, ivory)
                p(x+s*i, y, z+1, gold if i == 0 else trim)
        box(x, h-2, z, 1, 2, 1, gold)
        p(x, h-3, z, warm)

    # Radial paving, border and paired street lanterns.
    for i in range(-10, 11):
        for k in range(-10, 11):
            a, b = sorted((abs(i), abs(k)))
            m = pearl if b == 10 else ivory
            if b == 9 or a == b:
                m = trim
            if a == 0 or a+b in (5, 6):
                m = tile
            if b == 0 or (b == 9 and a == 0):
                m = light
            p(i, 0, k, m)
    for s in (-1, 1):
        for y, m in enumerate((trim, column, gold, warm, ivory), 1):
            p(7*s, y, 9, m)

    if variant == 0:
        # Archive with tall bookcases, accessible mezzanine and twin gilded bays.
        arch(0, 8, 4, 12)
        for s in (-1, 1):
            box(s*8, 1, -8, 1, 15, 16, ivory)
            box(s*6-1, 1, 7, 3, 15, 1, ivory)
            box(s*6, 3, 7, 1, 10, 1, sky)
            box(s*6, 3, 6, 1, 10, 1, warm)
            for z in (-7, -2, 3, 7):
                pillar(s*9, z, 16)
                box(8 if s > 0 else -9, 14, z, 2, 2, 1, trim)
            for z in (-6, -1, 4):
                box(s*8, 3, z, 1, 10, 3, sky)
                box(s*7, 1, z, 1, 6, 3, 'bookshelf')
                box(s*7, 9, z, 1, 5, 3, 'bookshelf')
                box(s*7, 4, z, 1, 1, 3, oak)
            box(4 if s>0 else -7, 8, -7, 4, 1, 14, seat)
            box(s*4, 9, -3, 1, 1, 10, trim)
            box(s*4, 10, 5, 1, 1, 1, light)
            box(s*3-1, 1, -2, 3, 1, 5, oak)
            p(s*3, 2, -1, warm)
            box(s*3-1, 1, 4, 3, 1, 1, seat)
            leaf(s*6, 15, 0, 4, 9, jade)
            box(s*6-1, 14, -9, 3, 4, 18, ivory)
        box(-8, 1, -8, 17, 15, 1, ivory)
        box(-6, 9, -7, 13, 5, 1, 'bookshelf')
        box(-7, 8, -7, 15, 1, 4, seat)
        for i in range(8):
            box(-2, 1, 3-i, 2, i+1, 1, seat)
        box(-7, 15, -8, 15, 2, 17, ivory)
        box(-4, 12, 7, 9, 4, 1, lapis)
        for i in range(-3, 4):
            p(i, 13+abs(i)//2, 8, gold)
            p(i, 14+abs(i)//2, 8, warm)
        dome(0, 17, 0, 8, 9, lapis)
        for s in (-1, 1):
            box(s*6, 16, 6, 1, 6, 1, column)
            dome(s*6, 21, 6, 3, 4, jade)

    elif variant == 1:
        # Open courtyard house. Two sleeping wings flank a flowering tree.
        arch(0, 8, 3, 8)
        box(-9, 1, -8, 19, 10, 1, ivory)
        box(-8, 9, -8, 17, 2, 5, ivory)
        for s in (-1, 1):
            box(9*s, 1, -8, 1, 9, 16, pearl)
            for z in (-6, -1, 5):
                pillar(s*4, z, 9)
                box(s*9, 3, z, 1, 4, 3, sky)
            box(s*6-2, 9, -8, 5, 1, 16, seat)
            box(s*6-2, 1, 7, 5, 8, 1, ivory)
            box(s*6-1, 3, 7, 3, 4, 1, glass)
            box(s*6, 3, 6, 1, 4, 1, warm)
            box(s*6-1, 1, -2, 3, 1, 4, oak)
            box(s*6-1, 2, -2, 3, 1, 3, 'cyan_wool')
            box(s*6-1, 2, 1, 3, 1, 1, pearl)
            box(s*6-1, 9, -8, 3, 3, 16, ivory)
            leaf(s*6, 10, 0, 4, 9, jade)
            box(s*3, 7, 6, 1, 3, 3, gold)
            box(s*2, 1, -6, 1, 1, 3, seat)
        dome(0, 11, -6, 4, 5, jade)
        box(-1, 1, -3, 3, 1, 3, trim)
        box(0, 2, -2, 1, 9, 1, oak)
        for i in range(-3, 4):
            for k in range(-3, 4):
                if i*i+k*k <= 10:
                    h = 9-(i*i+k*k)//4
                    box(i, h-1, k-2, 1, 3, 1, 'cherry_leaves[persistent=true]')
                    if i*i+k*k == 5:
                        p(i, h-2, k-2, warm)

    elif variant == 2:
        # Reflecting pools of layered glass. Walkable crossing through the middle.
        for s in (-1, 1):
            for x in range(3, 9):
                for z in range(-7, 7):
                    if x == 8 and abs(z) >= 5:
                        continue
                    edge = x in (3, 8) or z in (-7, 6)
                    p(s*x, 0, z, light if (x+z)%4 == 0 else tile)
                    p(s*x, 1, z, ivory if edge else glass)
                    if abs(z) <= 1:
                        p(s*x, 1, z, trim if z else pearl)
            for z in (-7, 6):
                pillar(s*8, z, 10)
                pillar(s*3, z, 10)
                box(s*5-1, 9, z, 4, 2, 1, gold)
            box(s*5, 10, -7, 1, 2, 14, ivory)
            leaf(s*5, 10, 0, 5, 9, 'prismarine_bricks')
            for z in (-4, 4):
                box(s*6, 2, z, 1, 4, 1, sky)
                box(s*6-1, 5, z, 3, 1, 1, pearl)
                box(s*6, 5, z-1, 1, 1, 3, pearl)
                p(s*6, 6, z, light)
        arch(0, -7, 3, 13)
        for i in range(-3, 4):
            box(i, 1, -8, 1, 12-abs(i), 1, sky if i%2 else glass)
            box(i, 1, -9, 1, 12-abs(i), 1, light if not i else jade)
        dome(0, 13, -7, 3, 5, lapis)

    else:
        # Celestial rotunda with an orrery, twelve spokes and a rooftop meridian.
        arch(0, 8, 4, 12)
        for j in range(12):
            if j == 0:
                continue
            x, z = round(8*sin(j*pi/6)), round(8*cos(j*pi/6))
            pillar(x, z, 14)
        for x in range(-9, 10):
            for z in range(-9, 10):
                r = hypot(x, z)
                if 7.6 < r <= 8.7 and z <= 4:
                    box(x, 1, z, 1, 2, 1, ivory)
                    box(x, 3, z, 1, 10, 1, glass if (x+z)%4 else column)
                if 7 <= r <= 9.5:
                    box(x, 13, z, 1, 2, 1, trim)
                    p(x, 15, z, ivory)
                if r <= 3:
                    p(x, 1, z-1, lapis if r <= 2 else gold)
        dome(0, 16, 0, 9, 11, blue)
        for j in range(360):
            angle = j*pi/180
            x, y = round(6*cos(angle)), round(6*sin(angle))
            box(x, 30+y, 0, 2, 2, 1, gold)
            i, k = round(4*cos(angle)), round(4*sin(angle))
            box(i, 6+round(2*cos(angle)), k-1, 2, 1, 2, trim)
        box(0, 2, -1, 1, 12, 1, gold)
        box(-1, 5, -2, 3, 3, 3, warm)
        box(0, 26, 0, 1, 12, 1, gold)
        box(-1, 29, -1, 3, 3, 3, light)
        for j in range(4):
            x, z = round(4*cos(j*pi/2)), round(4*sin(j*pi/2))
            box(x, 6+x//2, z-1, 2, 2, 2, light if j%2 else lapis)

    return tuple((*pos, m) for pos, m in vox.items())


def build(put, x, z, turn, variant):
    """0 archive, 1 courtyard, 2 glass pools, 3 observatory. South faces +Z."""
    a, b = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn % 4]
    for i, h, k, m in _quarter(variant):
        put(x+a*i-b*k, h, z+b*i+a*k, m)

