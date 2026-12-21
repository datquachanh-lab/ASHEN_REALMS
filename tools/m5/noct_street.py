"""Noctharis street kit. Variants 0..4 are homes, 5 is a funerary court."""
from functools import lru_cache

ASH = 'deepslate_bricks'
SLATE = 'deepslate_tiles'
BEAM = 'dark_oak_wood'
PLANK = 'spruce_planks'
CREAM = 'calcite'
TRIM = 'polished_andesite'
BRASS = 'waxed_exposed_cut_copper'
LAMP = 'ochre_froglight'
GLOW = 'shroomlight'
VIOLET = 'purple_stained_glass'
DARK = 'polished_blackstone_bricks'


@lru_cache(maxsize=6)
def _model(variant):
    blocks = {}

    def box(x, y, z, w, h, d, material):
        for i in range(x, x+w):
            for j in range(y, y+h):
                for k in range(z, z+d):
                    blocks[i, y0+j, k] = material

    def spire(x, y, z, r, color):
        for a in range(r, 0, -1):
            box(x-a, y, z-a, 2*a+1, 1, 2*a+1, DARK)
            box(x-a, y+1, z-a, 2*a+1, 2, 2*a+1, color)
            for s in (-1, 1):
                box(x+s*a, y+1, z+s*a, 1, 2, 1, SLATE)
            y += 3
        for i, m in enumerate((BRASS, LAMP, BEAM, BEAM)):
            box(x, y+i, z, 1, 1, 1, m)

    y0 = 69
    if variant == 5:
        # Low wall, paired entrance obelisks and a vaulted family tomb.
        box(-8, 0, -9, 17, 1, 19, 'mossy_stone_bricks')
        box(-1, 0, -4, 3, 1, 15, TRIM)
        box(-8, 1, -9, 17, 2, 1, ASH)
        for s in (-1, 1):
            box(s*8, 1, -9, 1, 2, 19, ASH)
            box(-8 if s < 0 else 3, 1, 9, 6, 2, 1, ASH)
            for z in (-8, -2, 4, 9):
                box(8*s, 1, z, 1, 3, 1, DARK)
                box(8*s, 4, z, 1, 1, 1, BRASS)
            box(3*s, 1, 9, 1, 5, 1, DARK)
            box(3*s, 5, 9, 1, 1, 1, LAMP)
            spire(3*s, 6, 9, 1, SLATE)
            for i, z in enumerate((-5, -1, 3, 6)):
                x = s*(6 if i%2 else 5)
                box(x-1, 1, z, 3, 1, 3, 'stone_bricks')
                box(x, 2, z, 1, 2+i%2, 1, TRIM)
                box(x-1, 3, z, 3, 1, 1, TRIM)
                box(x, 2, z+1, 1, 1, 2, DARK)
            box(3*s, 1, -8, 1, 6, 6, ASH)
            box(2*s, 1, -3, 1, 5, 1, CREAM)
            box(2*s, 4, -2, 1, 1, 1, GLOW)
        box(-3, 1, -8, 7, 6, 1, ASH)
        box(-1, 1, -7, 3, 2, 3, DARK)
        box(0, 3, -6, 1, 1, 1, LAMP)
        for x in range(-4, 5):
            box(x, 5, -8, 1, 5-abs(x), 6, TRIM)
            box(x, 10-abs(x), -9, 1, 2, 8, SLATE)
        box(0, 12, -3, 1, 4, 1, CREAM)
        box(-1, 14, -3, 3, 1, 1, CREAM)
        return tuple((*p, m) for p, m in blocks.items())

    # Indigo inn, twin ruby gables, copper watchhouse, plum manor, blue guild.
    color, floors, peaks = (
        ('blue_terracotta', 2, (0,)),
        ('red_terracotta', 3, (-4, 4)),
        ('waxed_oxidized_cut_copper', 2, (0,)),
        ('purple_terracotta', 4, (0,)),
        ('cyan_terracotta', 3, (-4, 4)),
    )[variant]
    roof = 7*floors
    box(-7, 0, -7, 15, 1, 15, PLANK)
    box(-2, 0, 5, 5, 1, 6, TRIM)
    for n in range(floors):
        y = 7*n
        fill = CREAM if n else ASH
        for s in (-1, 1):
            box(s*7, y+1, -7, 1, 6, 15, fill)
            box(-7, y+1, s*7, 15, 6, 1, fill)
            for a in (-7, -2, 2, 7):
                box(a, y+1, s*7, 1, 6, 1, BEAM)
                box(s*7, y+1, a, 1, 6, 1, BEAM)
            for v in (-5, -4, 4, 5):
                glass = VIOLET if (n+variant+int(v>0))%3 == 1 else GLOW
                box(v, y+2, s*7, 1, 3, 1, glass)
                box(s*7, y+2, v, 1, 3, 1, glass)
                if glass == VIOLET:
                    box(v, y+2, s*6, 1, 3, 1, LAMP)
                    box(s*6, y+2, v, 1, 3, 1, LAMP)
            box(4*s-1, y+1, 8, 3, 1, 1, BEAM)
            box(4*s-1, y+5, 8, 3, 1, 1, color)
            if n:
                for j in range(4):
                    box(s*(6-j), y+1+j, 7, 1, 1, 1, BEAM)
        box(-7, y+7, -7, 15, 1, 15, PLANK)
        for s in (-1, 1):
            box(-8, y+7, s*8, 17, 1, 1, BEAM)
            box(s*8, y+7, -8, 1, 1, 17, BEAM)
        if n:
            box(-1, y+2, 7, 3, 3, 1, VIOLET)
            box(0, y+2, 6, 1, 3, 1, LAMP)
            box(0, y+2, 7, 1, 3, 1, BEAM)
        # Reading table and book wall opposite the open entrance.
        box(-4, y+1, -2, 3, 1, 4, BEAM)
        box(-3, y+2, -1, 1, 1, 1, GLOW)
        box(-5, y+1, -5, 7, 3, 1, 'bookshelf')
        if n+1 < floors:
            for i in range(7):
                z = (3-i)*(1 if n%2 == 0 else -1)
                x = 2 if n%2 == 0 else 4
                box(x, y+max(1, i), z, 2, min(2, i+1), 1, PLANK)
                if 3 <= i < 6:
                    for u in (x, x+1):
                        blocks.pop((u, y0+y+7, z), None)

    # Recessed doorway, projecting pointed porch and amber sconces.
    for x in range(-1, 2):
        for h in range(1, 6-abs(x)):
            blocks.pop((x, y0+h, 7), None)
    for x in range(-3, 4):
        box(x, 7-abs(x), 8, 1, 2, 3, color)
        box(x, 7-abs(x), 10, 1, 1, 1, BRASS)
    for s in (-1, 1):
        box(3*s, 1, 9, 1, 4, 1, BEAM)
        box(3*s, 3, 10, 1, 1, 1, LAMP)

    # Roof valleys are shared between neighboring gables.
    for x in range(-9, 10):
        rise = (10 if len(peaks) == 1 else 6)-min(abs(x-a) for a in peaks)
        y = roof+rise
        if abs(x) <= 7:
            for z in (-7, 7):
                box(x, roof+1, z, 1, rise, 1, CREAM)
        box(x, y, -9, 1, 2, 19, SLATE)
        box(x, y, 9, 1, 2, 1, BEAM)
        box(x, y+1, 9, 1, 1, 1, color)
        if x in peaks:
            box(x, y+2, -9, 1, 1, 19, DARK)
    for c in peaks:
        box(c, roof+1, 7, 1, 5, 1, BEAM)
        for s in (-1, 1):
            box(c+s, roof+1, 7, 1, 3, 1, LAMP)
            box(c+s, roof+1, 8, 1, 3, 1, VIOLET)
        for j in range(-2, 3):
            box(c+j, roof+5-abs(j), 8, 1, 2, 3, color)
            box(c+j, roof+5-abs(j), 10, 1, 1, 1, TRIM)

    if variant in (2, 4):
        x = -6 if variant == 2 else 6
        box(x-2, 1, 4, 5, roof+7, 5, DARK)
        for h in range(3, roof+6, 7):
            box(x, h, 8, 1, 3, 1, LAMP)
            box(x-2, h+3, 8, 5, 1, 1, BRASS)
        spire(x, roof+8, 6, 3, color)
    if variant in (0, 3):
        box(-5, 7, 8, 11, 1, 3, PLANK)
        box(-5, 8, 10, 11, 1, 1, BEAM)
        for x in (-5, 5):
            box(x, 8, 10, 1, 2, 1, BRASS)
            box(x, 10, 10, 1, 1, 1, LAMP)
    for x in ((-5, 5) if variant == 3 else (5,)):
        box(x-1, roof, -6, 2, 12, 2, ASH)
        box(x-1, roof+11, -6, 2, 1, 2, BRASS)
    return tuple((*p, m) for p, m in blocks.items())


def build(put, x, z, turn, variant):
    """Place a cached local model. Each turn rotates +Z toward -X."""
    a, b = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn % 4]
    for i, y, k, material in _model(variant):
        put(x+a*i-b*k, y, z+b*i+a*k, material)

