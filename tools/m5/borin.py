"""The Guild of the Sapphire Hammer, Forgemaster Borin's audience hall."""


def build(put):
    stone = 'deepslate_bricks'
    steel = 'polished_andesite'
    dark = 'polished_blackstone_bricks'
    iron = 'iron_block'
    gold = 'gold_block'
    brass = 'waxed_exposed_cut_copper'
    amber = 'shroomlight'
    blue = 'lapis_block'
    vox = {}

    # Local coordinates measure depth from the plaza and height from paving.
    def box(x, y, z, w, h, d, m, twin=False):
        for u in range(x, x+w):
            for v in range(y, y+h):
                for t in range(z, z+d):
                    vox[u,v,t] = m
                    if twin:
                        vox[-u,v,t] = m

    box(-11, 0, 0, 23, 1, 31, stone)
    box(-3, 0, 0, 7, 1, 25, brass)
    box(-2, 0, 0, 5, 1, 25, 'blue_wool')
    for z in (3, 10, 17, 24):
        for x in range(-2, 3):
            box(x, 0, z-abs(x), 1, 1, 1, iron)
        box(4, 0, z, 1, 1, 1, amber, True)

    # Deep barrel vault with four stepped ribs and twin side aisles.
    box(10, 1, 4, 2, 16, 27, stone, True)
    box(-10, 1, 29, 21, 16, 2, stone)
    for x in range(11):
        h = 21-max(0, x-4)
        box(x, h, 4, 1, 2, 27, dark, True)
        box(x, 16, 29, 1, h-15, 2, stone, True)
        for z in (8, 14, 20, 26):
            box(x, h-1, z, 1, 1, 2, brass, True)
    for z in (8, 14, 20, 26):
        box(5, 1, z, 2, 14, 2, steel, True)
        for y in (1, 3, 12, 14):
            box(5, y, z, 2, 1, 2, brass, True)
        box(5, 6, z-1, 1, 3, 1, amber, True)
        for i in range(5):
            box(5-i, 14+i, z, 2, 6-i, 2, dark, True)
        box(6, 14, z, 4, 1, 2, iron, True)
        box(-1, 18, z, 3, 2, 2, brass)
        box(0, 11, z, 1, 7, 1, 'chain')
        box(-1, 10, z, 3, 1, 1, amber)
        box(0, 9, z, 1, 1, 1, gold)
        box(9, 1, z, 1, 12, 2, dark, True)
        box(9, 4, z, 1, 5, 2, amber, True)

    # Council benches and backlit hammer behind the forging dais.
    for z in (11, 17, 23):
        box(7, 1, z, 2, 1, 1, 'dark_oak_planks', True)
        box(7, 2, z, 2, 1, 1, 'dark_oak_slab', True)
    box(-4, 1, 25, 9, 1, 4, steel)
    box(-1, 2, 26, 3, 1, 2, dark)
    box(0, 3, 26, 1, 1, 2, iron)
    box(-2, 4, 26, 5, 1, 2, iron)
    box(-5, 2, 28, 11, 14, 1, blue)
    box(5, 2, 28, 1, 14, 1, amber, True)
    box(0, 6, 27, 1, 6, 1, brass)
    box(-3, 11, 27, 7, 3, 1, iron)
    box(0, 12, 27, 1, 1, 1, amber)

    # Recessed gate under the sculpted king and two sapphire standards.
    box(-10, 9, 3, 21, 17, 4, dark)
    box(4, 1, 3, 7, 8, 4, stone, True)
    for k in range(3):
        box(4-k, 6+k, 2, 1, 3-k, 5, brass, True)
    box(-2, 9, 2, 5, 1, 5, iron)
    box(4, 1, 2, 1, 5, 1, iron, True)
    for y in range(1, 29):
        m = brass if y in (2, 8, 23, 27) else steel
        box(8, y, 1, 4, 1, 6, m, True)
    box(9, 29, 2, 2, 2, 4, amber, True)
    box(8, 31, 1, 4, 1, 6, dark, True)
    for k in range(3):
        box(8+k, 5+abs(k-1), 0, 1, 17-abs(k-1), 1, blue, True)
        for y in (8, 15):
            box(8+k, y+abs(k-1), 0, 1, 1, 1, gold, True)
            box(8+k, y+4-abs(k-1), 0, 1, 1, 1, iron, True)
    for k in range(4):
        box(-8+k*2, 26+k, 3, 17-k*4, 1, 4, brass if k == 0 else steel)

    # Centre to right half of the relief. Raised nose, brows and beard rings.
    rows = [
        'G.......', 'GG..G..G', 'GLGGGGGG', 'GGGIIIII',
        'GDDDDDDI', 'NIAADDDI', 'NSSSSBII', 'NNSBBBBI',
        'DDBBDBB.', 'BBDDBBG.', 'DBBDBBB.', 'GBBDBG..',
        'DBGBB...', 'BBBD....', 'DGG.....', 'BB......', 'G.......',
    ]
    relief = {'G':gold, 'L':blue, 'I':iron, 'D':dark,
              'N':brass, 'A':amber, 'S':steel, 'B':'waxed_cut_copper'}
    for i, row in enumerate(rows):
        for x, key in enumerate(row):
            if key == '.':
                continue
            depth = 3 if key == 'N' or (i == 4 and x < 5) else 1 if key in 'ADS' else 2
            box(x, 26-i, 3-depth, 1, 1, depth, relief[key], True)

    for (x, y, z), m in vox.items():
        put(x-32, y+61, -26-z, m)

