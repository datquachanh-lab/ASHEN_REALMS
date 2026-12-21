"""Aetherion. Twin reception courts and the suspended zodiac observatory."""
from math import sin, cos, pi, hypot, sqrt


def build(put, protected):
    ivory = 'smooth_quartz'
    rib = 'quartz_pillar'
    pearl = 'calcite'
    azure = 'lapis_block'
    blue = 'blue_concrete'
    teal = 'waxed_oxidized_cut_copper'
    glass = 'light_blue_stained_glass'
    gold = 'gold_block'
    brass = 'waxed_exposed_cut_copper'
    light = 'sea_lantern'
    sun = 'ochre_froglight'
    vox = {}

    def box(x, y, z, w, h, d, mat):
        for i in range(x, x+w):
            for k in range(z, z+d):
                for j in range(y, y+h):
                    vox[i,j,k] = mat

    def column(x, z, top):
        box(x-1, 108, z-1, 3, top-107, 3, rib)
        for y, m in ((108, pearl), (110, gold), (top-3, brass), (top, ivory)):
            box(x-1, y, z-1, 3, 1, 3, m)
        for a in (-1, 1):
            box(x+a, 112, z, 1, top-116, 1, azure)
            box(x, 112, z+a, 1, top-116, 1, azure)
        box(x, top-2, z+1, 1, 2, 1, light)

    def crown(x, y, z):
        for j, r in enumerate((3, 3, 2, 2, 2, 1, 1, 1)):
            for i in range(-r, r+1):
                for k in range(-r, r+1):
                    if abs(i)+abs(k) <= r+1:
                        box(x+i, y+j, z+k, 1, 1, 1,
                            gold if j == 0 else ivory if not i*k else teal)
        for j, m in enumerate((gold, light, gold, rib), 8):
            box(x, y+j, z, 1, 1, 1, m)

    for sign in (-1, 1):
        cx = 32*sign
        tile = azure if sign < 0 else teal
        # Colonnaded drum with a glazed lantern and gilded dome ribs.
        for i in range(-17, 18):
            for k in range(-17, 18):
                r = hypot(i, k)
                if r > 17:
                    continue
                x, z = cx+i, -43+k
                if r <= 15 and r >= 13.7 and k < 7:
                    box(x, 108, z, 1, 4, 1, ivory)
                    box(x, 112, z, 1, 13, 1, glass)
                    box(x, 125, z, 1, 3, 1, pearl)
                if r >= 13:
                    box(x, 127, z, 1, 3, 1, ivory)
                    box(x, 128, z, 1, 1, 1, gold)
                if r <= 16:
                    h = round(12*sqrt(1-(r/16)**2))
                    low = round(12*sqrt(max(0, 1-((r+1)/16)**2)))
                    m = tile if h < 10 else blue
                    if not i*k or abs(i) == abs(k):
                        m = gold
                    if r < 4:
                        m = light
                    box(x, 130+low, z, 1, h-low+1, 1, m)
        crown(cx, 143, -43)
        for a in range(12):
            i = round(15*sin(a*pi/6))
            k = round(15*cos(a*pi/6))
            if a:
                column(cx+i, -43+k, 127)

        # Portico. The solar wing pattern frames the NPCs from the south.
        for s in (-1, 1):
            column(cx+7*s, -24, 126)
            crown(cx+7*s, 127, -24)
            for i in range(8):
                x = cx+s*i
                y = 125-max(0, i-2)
                box(x, y, -25, 1, 127-y, 3, ivory)
                box(x, y, -22, 1, 1, 1, gold)
                box(x, 126, -32, 1, 2, 10, pearl)
                box(x, 128, -31, 1, 1, 9, tile)
                box(x, 129, -25, 1, 1, 4, gold)
            for j in range(6):
                x = cx+s*(j+2)
                box(x, 130+j//2, -24, 1, 2+j%2, 2, ivory)
                box(x, 130+j//2, -22, 1, 1, 1, gold)
            # Marble benches, glowing scroll niches and hanging lanterns.
            for z in (-48, -40):
                if sign > 0 and s > 0:
                    continue
                box(cx+7*s-1, 108, z, 3, 1, 5, ivory)
                box(cx+8*s, 109, z, 1, 1, 5, tile)
            box(cx+5*s, 121, -43, 1, 21, 1, brass)
            box(cx+5*s-1, 120, -44, 3, 1, 3, gold)
            box(cx+5*s, 118, -43, 1, 2, 1, sun)
        for i in range(-2, 3):
            for j in range(-2, 3):
                if i*i+j*j <= 5:
                    box(cx+i, 131+j, -24, 1, 1, 4, sun if i*i+j*j < 3 else gold)

        if sign > 0:
            # Aurel's luminous crucible, anvil and crystalline tools.
            box(37, 108, -49, 7, 6, 3, tile)
            for i in range(-3, 4):
                box(40+i, 109, -46, 1, 5-abs(i), 1, sun)
                box(40+i, 114-abs(i), -46, 1, 1, 1, gold)
            box(37, 108, -42, 7, 1, 3, ivory)
            box(39, 109, -42, 3, 2, 3, brass)
            box(36, 111, -42, 9, 1, 3, 'iron_block')
            for i in (-3, -1, 1, 3):
                box(40+i, 114, -48, 1, 8-abs(i), 1, 'amethyst_block')
        else:
            # Solis's reception dais with a radiant fan behind the seat.
            for j in range(3):
                box(cx-6+j, 108+j, -54, 13-2*j, 1, 7-j, ivory)
            box(cx-2, 111, -52, 5, 1, 3, azure)
            box(cx-2, 112, -52, 5, 5, 1, blue)
            for i in range(-5, 6):
                box(cx+i, 111, -53, 1, 11-abs(i), 1, gold if i%2 else light)

        # The outer towers and processional arcades form a second skyline.
        for z in (-40, -60, -80):
            column(sign*56, z, 130)
            crown(sign*56, 131, z)
        for j in range(41):
            z = -40-j
            rise = min(j%20, 20-j%20)
            box(sign*56-1, 118+rise, z, 3, 13-rise, 1, ivory)
            box(sign*56-1, 118+rise, z, 3, 1, 1, gold)
            box(sign*56-1, 131, z, 3, 1, 1, teal)
        for j in range(37):
            x = (20+j)*sign
            y = 119+min(j, 36-j, 9)
            box(x, y, -81, 1, 131-y, 3, ivory)
            box(x, y, -81, 1, 1, 3, gold)
            box(x, 131, -81, 1, 1, 3, azure)
        for z in (-63, -78, -94):
            column(sign*19, z, 136)
            crown(sign*19, 137, z)
        box(sign*19-1, 133, -95, 3, 3, 33, ivory)
        box(sign*19-1, 135, -95, 3, 1, 33, gold)
        for z in (-63, -94):
            for j in range(14):
                x = (19-j)*sign
                box(x, 113+j, z-1, 1, 3, 3, ivory)
                box(x, 115+j, z-1, 1, 1, 3, gold)

    # The viewing platform clears the processional route by eighteen blocks.
    for x in range(-19, 20):
        for z in range(-19, 20):
            r = hypot(x, z)
            if r <= 19:
                box(x, 126, -78+z, 1, 2, 1, ivory)
                box(x, 128, -78+z, 1, 1, 1, gold if r >= 18 else azure)
    # Buttressed armillary sphere. Three intersecting hoops share the same sun.
    for t in range(720):
        a = pi*t/360
        x, h = round(14*cos(a)), round(14*sin(a))
        box(x-1, 142+h, -79, 3, 2, 3, gold)
        box(round(11*cos(a)), 142+round(6*cos(a)), -78+round(13*sin(a)), 2, 2, 2, brass)
        box(round(6*sin(a)), 142+round(12*sin(a)), -78+round(12*cos(a)), 2, 2, 2, teal)
    # Five-pixel zodiac seals, clockwise from Aries at the zenith.
    seals = (
        (10, 21, 4, 4, 4), (17, 10, 14, 17, 14), (31, 10, 10, 10, 31),
        (15, 16, 27, 1, 30), (6, 9, 25, 26, 5), (21, 31, 21, 23, 3),
        (4, 10, 17, 27, 31), (21, 31, 21, 5, 7), (7, 3, 21, 8, 20),
        (18, 29, 5, 7, 3), (10, 21, 0, 10, 21), (17, 10, 31, 10, 17),
    )
    for j in range(12):
        x, y = round(14*sin(j*pi/6)), 142+round(14*cos(j*pi/6))
        box(x-2, y-2, -77, 5, 5, 2, azure)
        for row, bits in enumerate(seals[j]):
            for col in range(5):
                if bits & (16 >> col):
                    box(x-2+col, y+2-row, -75, 1, 1, 1, light if j%3 else sun)
    for s in (-1, 1):
        box(14*s-2, 129, -79, 5, 12, 3, ivory)
        box(14*s-2, 139, -79, 5, 2, 3, gold)
    box(0, 129, -78, 1, 27, 1, gold)
    for i in range(-5, 6):
        for j in range(-5, 6):
            for k in range(-5, 6):
                rr = i*i+j*j+k*k
                if rr <= 25:
                    box(i, 142+j, -78+k, 1, 1, 1, sun if rr < 22 or not i*j else gold)

    for (x, y, z), m in vox.items():
        if y > 119 or not protected(x, z):
            put(x, y, z, m)


