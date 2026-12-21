"""Seven open Nexus gateways. Local positive u points west (screen right from north)."""

DIGITS = (
    ("010", "110", "010", "010", "111"),
    ("111", "001", "111", "100", "111"),
    ("111", "001", "111", "001", "111"),
    ("101", "101", "111", "001", "001"),
    ("111", "100", "111", "001", "111"),
    ("111", "100", "111", "101", "111"),
    ("111", "001", "010", "010", "010"),
)

# Masonry, shaft, metal, heraldic colour, light, and crown relief (top down).
GATES = (
    # Valthera: a two-sail cutter with a pennant and a curved hull.
    ("stone_bricks", "stripped_spruce_log", "waxed_cut_copper", "blue_concrete", "sea_lantern", (
        ".....TCC...", "....WM.....", "...WWMW....", "..WWWMWW...",
        ".WWWWMWWW..", "T....M....T", "STTTTTTTTTS", ".SSCCCCCSS.", "..SSSSSSS..")),
    # Sylvaris: forked boughs and a layered canopy.
    ("mossy_stone_bricks", "stripped_dark_oak_log", "gold_block", "green_concrete", "verdant_froglight", (
        ".....C.....", "...CCLCC...", ".CCCCTCCCC.", "CCLCCMCCLCC",
        ".CCMMMMMCC.", "..MM.M.MM..", "...MMMMM...", "....MTM....", "...MMTMM...")),
    # Khaz: toothed copper wheel around a white-hot axle.
    ("deepslate_tiles", "polished_basalt", "waxed_cut_copper", "polished_blackstone", "ochre_froglight", (
        "....TTT....", "..T.TTT.T..", ".TTTTCTTTT.", "..TCCMCCT..",
        "TTTCMLMCTTT", "..TCCMCCT..", ".TTTTCTTTT.", "..T.TTT.T..", "....TTT....")),
    # Beastfolk: bone horns and a long ochre skull.
    ("mud_bricks", "dark_oak_log", "bone_block", "orange_terracotta", "ochre_froglight", (
        "T.........T", "T.........T", "TT.......TT", ".TT.CCC.TT.",
        ".TTTTTTTTT.", "..CTTTTTC..", "...LTTTL...", "....TCT....", "....MMM....")),
    # Umbrakin: an open silver crescent with an inset star.
    ("polished_blackstone_bricks", "obsidian", "smooth_quartz", "purple_concrete", "pearlescent_froglight", (
        "....TTTT...", "...TTT.....", "..TTT......", "..TT....C..",
        "..TT...CLC.", "..TTT...C..", "...TTT..C..", "....TTTTT..", ".....CCC...")),
    # Drakari: swept horns, red brow and a split jaw.
    ("deepslate_bricks", "polished_blackstone", "waxed_cut_copper", "red_nether_bricks", "shroomlight", (
        ".T.......T.", ".TT..T..TT.", "..TTCTCTT..", "C.CCCTCCC.C",
        "CCCCCTCCCCC", ".MMLCCCLMM.", "..CCMMMCC..", "...CTCTC...", "...WCCCW...")),
    # Seraphim: rising feather vanes surrounding a gold halo.
    ("quartz_bricks", "quartz_pillar", "gold_block", "light_blue_concrete", "sea_lantern", (
        "W.........W", "WW.TTTTT.WW", "WWWT...TWWW", ".WWT.L.TWW.",
        "WWWT.L.TWWW", ".WWWTTTWWW.", "..WWWTWWW..", ".WCWWTWWCW.", "...CCTCC...")),
)


def build(put):
    for i, (stone, shaft, metal, cloth, light, crown) in enumerate(GATES):
        center = (i - 3) * 12
        blocks = {}

        def box(a, b, low, high, front, back, material):
            for u in range(a, b + 1):
                for h in range(low, high + 1):
                    for z in range(front, back + 1):
                        blocks[center - u, 100 + h, z] = material

        spring = (7, 9, 6, 7, 9, 8, 8)[i]
        deck = spring + 3
        for side in (-1, 1):
            def pier(a, b, low, high, front, back, material):
                box(*sorted((a * side, b * side)), low, high, front, back, material)

            pier(3, 5, 0, 0, 48, 55, stone)
            pier(3, 5, 1, 1, 49, 54, metal)
            pier(3, 4, 2, spring, 50, 53, stone)
            pier(4, 4, 2, spring, 49, 54, shaft)
            for h in (2, spring - 1):
                pier(4, 4, h, h, 49, 54, metal)
            for z in (49, 54):
                pier(4, 4, 3, spring - 2, z, z, cloth)
                pier(4, 4, spring - 2, spring - 2, z, z, light)
            pier(5, 5, 2, 3, 51, 52, shaft)
            pier(3, 5, spring, spring, 49, 54, stone)
            pier(2, 5, spring + 1, spring + 1, 49, 54, metal)
            pier(1, 4, spring + 2, spring + 2, 49, 54, stone)
            pier(4, 4, deck, deck + 2, 50, 53, shaft)
            pier(4, 4, deck + 3, deck + 3, 50, 53, metal)
            pier(4, 4, deck + 4, deck + 4, 51, 52, light)

        # Recess the dark numeral panel between the buttresses.
        box(-3, 3, deck, deck + 6, 50, 53, stone)
        box(-2, 2, deck, deck + 6, 49, 49, "black_concrete")
        for u in (-3, 3):
            box(u, u, deck, deck + 6, 49, 49, metal)
        for h in (deck, deck + 6):
            box(-3, 3, h, h, 48, 49, metal)
        for row, line in enumerate(DIGITS[i]):
            h = deck + 5 - row
            for col, bit in enumerate(line):
                if bit == "1":
                    box(col - 1, col - 1, h, h, 49, 49, light)

        for h in range(deck + 1,deck + 6):
            for u in range(-2,3):
                box(u,u,h,h,54,54,"black_concrete")
            for col,bit in enumerate(DIGITS[i][deck+5-h]):
                if bit=="1":box(1-col,1-col,h,h,54,54,light)
        palette = dict(S=stone, M=shaft, T=metal, C=cloth, W="smooth_quartz", L=light)
        for row, line in enumerate(reversed(crown)):
            h = deck + 7 + row
            for col, key in enumerate(line):
                if key != ".":
                    box(col - 5, col - 5, h, h, 49 if key in "TL" else 50, 52, palette[key])
        for (x, y, z), material in blocks.items():
            put(x, y, z, material)

