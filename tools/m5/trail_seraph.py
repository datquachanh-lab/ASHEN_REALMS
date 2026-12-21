"""Seraphim bridge monuments in local bridge coordinates."""

from math import cos, pi, sin


def build(put, variant):
    ivory, stone, shaft = 'smooth_quartz', 'calcite', 'quartz_pillar'
    gold, brass, blue = 'gold_block', 'waxed_exposed_cut_copper', 'lapis_block'
    glow, pearl, glass = 'sea_lantern', 'pearlescent_froglight', 'light_blue_stained_glass'

    def box(x, y, z, rx, ry, rz, mat):
        for i in range(x-rx, x+rx+1):
            for j in range(y-ry, y+ry+1):
                for k in range(z-rz, z+rz+1):
                    put(i, j, k, mat)

    def oval(cx, cy, a, b, z, mat, tilt=0):
        # Oversampling keeps steep sections of the dial continuous.
        for n in range(240):
            t = n*pi/120
            u, v = a*cos(t), b*sin(t)
            put(cx+round(u*cos(tilt)-v*sin(tilt)),
                cy+round(u*sin(tilt)+v*cos(tilt)), z, mat)

    def star(cx, cy, z, r):
        for i in range(-r, r+1):
            for j in range(-r, r+1):
                d = max(abs(i), abs(j))
                if d+2*min(abs(i), abs(j)) <= r:
                    put(cx+i, cy+j, z, pearl if d == 0 else gold if d+1 >= r else glow)

    for s in (-1, 1):
        x = 8*s
        for y in range(-8, 14):
            cap = y in (-2, -1, 0, 1, 10, 11)
            depth = 3 if cap else 2 if y >= -5 else 1
            box(x, y, 0, 1 if y >= -5 else 0, 0, depth,
                brass if y in (-2, 1, 10) else ivory if cap else shaft)
            for face in (-1, 1):
                put(x, y, face*depth, gold if cap else glow if y in (-4, 6, 13) else blue)
        put(x, -9, 0, pearl)
        for i in range(8):
            h = 10 + round((7-i)**0.82*1.45)
            box(s*i, h+1, 0, 0, 1, 1, ivory)
            for face in (-1, 1):
                put(s*i, h, face, gold)
                put(s*i, h+1, face, blue)
        star(x, 11, -4, 2)
        star(x, 11, 4, 2)

    if variant == 0:
        # Overlapping flight feathers climb from the shoulders to the tips.
        for s in (-1, 1):
            for layer, length in enumerate((7, 10, 13)):
                for i in range(length+1):
                    y = 8+layer*4+round(i*i*0.075+i*0.32)
                    width = min(3, length-i)
                    x = s*(8+i)
                    box(x, y, layer-1, 0, width, 1, stone if layer == 1 else ivory)
                    for face in (-1, 1):
                        put(x, y-width, layer-1+face, brass if width else gold)
                        if width >= 2:
                            put(x, y, layer-1+face, glass if i > 2 else gold)
        for face in (-1, 1):
            oval(0, 24, 7, 7, face, gold)
            oval(0, 24, 6, 6, face, ivory)
            star(0, 24, 2*face, 6)
        star(0, 32, 0, 3)
    elif variant == 1:
        for z in (-1, 0, 1):
            oval(0, 24, 13, 13, z, brass if z == 0 else gold)
            oval(0, 24, 12, 12, z, blue)
        for face in (-1, 1):
            oval(0, 24, 11, 11, face, ivory)
            oval(0, 24, 17, 4, 2*face, gold, 0.37)
            oval(0, 24, 10, 5, 3*face, ivory, -0.85)
            for n in range(12):
                t = n*pi/6
                x, y = round(12*cos(t)), 24+round(12*sin(t))
                if n % 3:
                    put(x, y, 2*face, glow)
                else:
                    star(x, y, 2*face, 2 if n == 9 else 3)
            star(0, 24, 4*face, 5)
        box(0, 24, 0, 1, 1, 3, pearl)
    else:
        # A rose window between two narrow belfries.
        for s in (-1, 1):
            for y in range(12, 33):
                w = 2 if y < 23 else 1 if y < 29 else 0
                for dx in {-w, w}:
                    box(s*(9+dx), y, 0, 0, 0, 1, shaft if y < 29 else gold)
                if y in (13, 21, 23, 28):
                    box(s*9, y, 0, w+1, 0, 2, brass if y == 21 else ivory)
            star(s*9, 19, 0, 2)
            put(s*9, 33, 0, pearl)
            for i in range(9):
                box(s*i, 35-i, 0, 0, 1, 1, ivory)
                put(s*i, 36-i, 0, gold)
        for x in range(-7, 8):
            for y in range(-7, 8):
                if x*x+y*y <= 49:
                    put(x, 24+y, 0, glass if abs(x*y) < 10 else 'purple_stained_glass')
        for face in (-1, 1):
            oval(0, 24, 7, 7, face, gold)
            for i in range(8):
                t = i*pi/4
                oval(round(4*cos(t)), 24+round(4*sin(t)), 2, 2, face, ivory)
            star(0, 24, face*2, 3)
        star(0, 36, 0, 3)

