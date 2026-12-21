"""Paired gryphons face the Nexus clock. Local u runs inward toward spawn."""

SLATE = 'polished_blackstone_bricks'
BRONZE = 'waxed_cut_copper'
TEAL = 'waxed_oxidized_cut_copper'
IVORY = 'smooth_quartz'
GOLD = 'gold_block'
AMBER = 'ochre_froglight'
SPRAY = 'light_blue_stained_glass'


def build(put):
    for side in (-1, 1):
        def block(u, h, v, mat):
            put(side * (24 - u), 100 + h, v, mat)

        # Octagonal basin with a submerged compass rose.
        for u in range(-7, 8):
            for v in range(-7, 8):
                a, b = sorted((abs(u), abs(v)))
                if a + b > 10:
                    continue
                if b == 7 or a + b == 10:
                    block(u, 0, v, SLATE)
                    block(u, 1, v, GOLD if a in (0, 3) else BRONZE)
                    if a == b == 5:
                        block(u, 2, v, AMBER)
                        block(u, 3, v, SLATE)
                else:
                    tile = 'sea_lantern' if a + b == 5 else TEAL if a == 0 or a == b else 'lapis_block'
                    block(u, 0, v, tile)
                    block(u, 1, v, SPRAY)

        # Raised plinth and seated lion haunches.
        for u in range(-4, 3):
            for v in range(-2, 3):
                if abs(u + 1) + abs(v) <= 4:
                    block(u, 2, v, SLATE)
                    block(u, 3, v, BRONZE if abs(v) == 2 else TEAL)
        for v in range(-1, 2):
            for u in range(-3, 2):
                for h in range(4, 7):
                    block(u, h, v, 'polished_blackstone' if h == 4 else TEAL)
            for h in range(7, 10):
                for u in range(0, 3):
                    block(u, h, v, IVORY if h >= 8 else GOLD)
        for s in (-1, 1):
            for h in range(4, 7):
                block(1, h, s, BRONZE)
            block(2, 4, s, GOLD)
            block(-2, 4, 2*s, TEAL)
            block(-2, 5, 2*s, TEAL)
            block(-1, 4, 2*s, BRONZE)
            # Splayed flight feathers, brass leading edges and ivory tips.
            for d, bottom, top in ((2, 6, 8), (3, 6, 9), (4, 7, 10), (5, 9, 11), (6, 11, 12)):
                for h in range(bottom, top+1):
                    u = 2 - d
                    block(u, h, s*d, IVORY if h == top else TEAL)
                    block(u+1, h, s*d, GOLD if h == top else BRONZE)
                    if h < top:
                        block(u-1, h, s*d, SLATE)
            block(2, 9, s, SLATE)
            block(1, 10, s, IVORY)
            block(0, 11, s, GOLD)
            block(0, 10, s, IVORY)
        block(1, 10, 0, IVORY)
        block(2, 10, 0, IVORY)
        for u, h in ((3, 9), (4, 9), (4, 8)):
            block(u, h, 0, GOLD)
        # Hooked beak pours a continuous glass ribbon.
        block(4, 7, 0, SPRAY)
        for h in range(2, 8):
            block(5, h, 0, SPRAY)
        for v in (-1, 1):
            block(5, 2, v, SPRAY)
        for u, h in ((-4, 5), (-5, 5), (-5, 6), (-6, 6), (-6, 7)):
            block(u, h, 0, GOLD if h == 7 else TEAL)

        # Inward-facing benches with two warm reading lamps each.
        for s in (-1, 1):
            for u in range(-3, 4):
                block(u, 0, 11*s, 'spruce_planks')
                block(u, 0, 12*s, SLATE)
                block(u, 1, 12*s, 'dark_oak_planks')
            for u in (-4, 4):
                block(u, 0, 11*s, SLATE)
                block(u, 1, 11*s, BRONZE)
                for h, mat in enumerate((SLATE, TEAL, BRONZE, AMBER, SLATE)):
                    block(u, h, 12*s, mat)
