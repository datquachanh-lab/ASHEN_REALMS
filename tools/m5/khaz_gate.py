"""Khaz Nexus return gate. The gear axle runs north to south."""
from math import atan2, hypot, pi


def build(put):
    stone = 'deepslate_bricks'
    trim = 'polished_blackstone'
    face = 'deepslate_tiles'
    bronze = 'waxed_cut_copper'
    brass = 'waxed_exposed_cut_copper'
    light = 'ochre_froglight'
    iron = 'polished_basalt[axis=y]'

    def box(x0, x1, y0, y1, z0, z1, mat):
        for x in range(x0, x1+1):
            for y in range(y0, y1+1):
                for z in range(z0, z1+1):
                    put(x, y, z, mat)

    for side in (-1, 1):
        def pier(a, b, lo, hi, front, back, mat):
            left, right = sorted((side*a, side*b))
            box(left, right, lo, hi, front, back, mat)

        # Deep piers carry the lintel and rise into stepped forked finials.
        pier(13, 20, 62, 89, 81, 88, stone)
        pier(15, 19, 90, 97, 82, 87, face)
        for a in (13, 18):
            pier(a, a+1, 62, 89, 80, 81, iron)
            pier(a, a+1, 62, 89, 88, 89, iron)
        for h in (62, 70, 82, 88):
            pier(13, 21, h, h+1, 80, 89, trim)
            pier(13, 21, h+1, h+1, 80, 80, brass)
        for a, h in ((16, 99), (20, 103)):
            pier(a-1, a+1, 87, h-3, 82, 87, trim)
            pier(a, a, 90, h, 83, 86, bronze)
            pier(a, a, h-3, h-2, 82, 82, light)
        for h in (66, 77, 86):
            pier(15, 17, h-1, h+1, 79, 81, bronze)
            pier(16, 16, h, h, 79, 79, light)
            pier(16, 16, h, h, 88, 88, light)
        # Recessed threshold lanterns project inward and toward the road.
        pier(13, 14, 66, 68, 82, 84, brass)
        pier(13, 14, 67, 67, 80, 83, light)
        pier(13, 14, 68, 68, 79, 82, bronze)
        for step in range(6):
            a = 12-2*step
            pier(a-1, a, 72+step, 81, 82, 87, stone)
            pier(a-1, a, 72+step, 72+step, 81, 88, bronze)
        for a in (8, 11):
            low = 70 if a == 8 else 68
            pier(a, a, low+2, 78, 80, 80, 'chain[axis=y]')
            pier(a, a, 79, 80, 80, 82, brass)
            pier(a, a, low, low+1, 80, 80, bronze)
            pier(a, a, low+1, low+1, 80, 80, light)

    box(-14, 14, 77, 82, 82, 87, stone)
    box(-14, 14, 78, 79, 81, 88, trim)
    box(-12, 12, 79, 79, 81, 81, brass)

    # Exposed sky between eight spokes. Sixteen teeth grip the stepped lintel.
    for x in range(-18, 19):
        for dy in range(-18, 19):
            r = hypot(x, dy)
            angle = atan2(dy, x) / (2*pi)
            tooth = abs(angle*16-round(angle*16)) < .25
            spoke = abs(angle*8-round(angle*8))*r*pi/4 < 1.35
            h = 96 + dy
            if 11.5 <= r <= 15.5 or (15.5 < r <= 18 and tooth):
                box(x, x, h, h, 81, 88, trim)
                mat = bronze if r < 13 or r >= 14.5 else brass
                if tooth and 13 <= r < 14:
                    mat = light
                for z in (80, 89):
                    put(x, h, z, mat)
            elif r < 11.5 and (spoke or r <= 5):
                box(x, x, h, h, 82, 87, face)
                for z in (81, 88):
                    put(x, h, z, brass if r < 5 else bronze)
            if r <= 4:
                mat = light if abs(x)+abs(dy) <= 2 else trim
                box(x, x, h, h, 79, 80, mat)
                put(x, h, 89, mat)
