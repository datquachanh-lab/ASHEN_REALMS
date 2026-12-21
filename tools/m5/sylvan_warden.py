"""The Hart of the Grove. All positions are in world blocks, facing north."""


def build(put):
    blocks = {}
    bark = "dark_oak_wood"
    ridge = "spruce_wood"
    cedar = "stripped_spruce_wood"
    amber = "stripped_oak_wood"
    jade = "dark_prismarine"
    patina = "waxed_oxidized_cut_copper"
    bronze = "waxed_exposed_cut_copper"
    ivory = "bone_block"
    glow = "sea_lantern"
    shade = "polished_blackstone"

    def pair(x, y, z, material):
        blocks[x, y, z] = blocks[-x, y, z] = material

    def limb(material, *nodes):
        # Swept, chamfered timber or tine. Terminal radius zero gives a sharp tip.
        for a, b in zip(nodes, nodes[1:]):
            steps = max(abs(i-j) for i, j in zip(a, b))
            previous = a
            for k in range(steps + 1):
                x, y, z, r = (round(i+(j-i)*k/steps) for i, j in zip(a, b))
                if r == 0:
                    pair(x, previous[1], previous[2], material)
                    pair(x, y, previous[2], material)
                previous = x, y, z
                for dx in range(-r, r+1):
                    for dy in range(-r, r+1):
                        width = min(r, 2*r-abs(dx)-abs(dy))
                        for dz in range(-width, width+1):
                            pair(x+dx, y+dy, z+dz, material)

    # Nave and twin aisles. The forked outer trunks meet the central crown.
    limb(bark, (0,71,925,11), (0,94,926,10), (0,119,926,11), (0,134,927,5))
    limb(bark, (39,71,925,8), (40,94,926,5), (37,115,925,4),
         (26,128,927,4), (7,132,927,5))
    limb(ridge, (10,81,925,5), (17,105,926,3), (25,116,926,2),
         (35,105,926,3), (38,86,925,5))
    limb(bark, (39,97,926,4), (44,118,926,3), (48,124,927,1))
    limb(ridge, (7,111,925,5), (13,128,926,4), (24,138,928,2))
    limb(ridge, (0,126,926,5), (3,142,927,2))
    for x, y, z, r in [(4,141,927,10), (15,138,927,10), (24,135,928,8),
                       (34,128,927,9), (43,123,926,7), (47,112,928,3)]:
        # Dense evergreen boughs use stable full blocks to avoid leaf decay.
        for dx in range(-r, r+1):
            for dz in range(-r, r+1):
                depth = r*r - dx*dx - dz*dz
                if depth < 0:
                    continue
                h = round(depth**0.5 * 0.48)
                top = h + ((dx//3 + dz//3 + x) % 3)
                for dy in range(-h, top+1):
                    pair(x+dx, y+dy, z+dz, "moss_block" if dy >= top-1 else
                         "green_terracotta" if dy >= 0 else "green_concrete")

    # Fluted buttresses and finger roots clasp the arena edge.
    for x, offset in [(0,0), (38,1)]:
        for u, v in [(0,-4), (5,10), (-5,-14)]:
            if x == 0 and u <= 0:
                continue
            limb(ridge, (x+u,112-offset*7,920,2), (x+u,92,918,3),
                 (x+u,79,915,4), (x+v,73,909,2), (x+v,72,905,0))
            limb(cedar, (x+u,100,915,1), (x+u,80,911,1),
                 (x+v,74,907,0))
    limb(bark, (8,90,922,5), (16,77,918,4), (26,72,914,2))
    limb(ridge, (6,80,915,4), (13,74,910,3), (19,72,905,0))
    for x, y in [(25,115), (21,111), (29,111)]:
        length = 17 if x == 25 else 9
        for n in range(length):
            pair(x,y-n,926,bronze if n % 4 == 0 else jade)
        limb(bronze, (x,y-length,926,1), (x,y-length-3,926,0))
        pair(x,y-length,925,"shroomlight")
        pair(x,y-length-1,925,"shroomlight")

    # Antler beams and three rising tines on each side of the crown.
    limb(ivory, (9,119,914,3), (17,126,913,2), (30,129,913,2),
         (39,137,914,1), (42,146,914,0))
    limb(ivory, (16,125,913,2), (14,136,912,1), (16,146,912,0))
    limb(ivory, (24,128,913,2), (28,137,912,1), (27,148,912,0))
    limb(ivory, (34,133,914,1), (35,143,914,0))
    limb(ivory, (29,129,913,1), (40,129,912,1), (47,133,912,0))
    limb(bronze, (10,120,914,3), (13,123,914,3))
    limb(jade, (9,109,918,3), (16,113,917,2), (23,121,916,0))
    limb(patina, (12,111,915,1), (21,119,916,0))

    # Carved heartwood mask with split beard and recessed, angled eyes.
    for y in range(93,126):
        width = min(12, 2+(y-93)*2//3, 4+(125-y))
        for x in range(width+1):
            front = 912+x//4+max(0,101-y)//3
            for z in range(front,920):
                pair(x,y,z,cedar if x < width-2 else ridge)
    limb(ridge, (9,109,915,2), (7,102,913,2), (4,94,912,1), (2,90,912,0))
    limb(amber, (10,108,912,1), (7,104,911,1), (5,98,911,0))
    limb(shade, (4,111,912,2), (10,113,913,2))
    limb(jade, (2,114,911,2), (9,118,912,2), (14,121,912,1))
    limb(patina, (2,113,909,1), (10,117,910,1), (15,121,911,0))
    for x in range(3,10):
        y = 110+(x-3)//3
        pair(x,y,909,glow)
        pair(x,y,910,glow)
        if 4 <= x <= 8:
            pair(x,y+1,909,glow)
            pair(x,y+1,910,glow)
    limb(amber, (0,115,911,1), (0,106,909,2), (0,104,909,1))
    limb(bark, (0,101,911,1), (5,100,911,0))
    limb(jade, (0,116,914,2), (0,123,914,4), (0,134,915,0))
    limb(bronze, (0,116,911,0), (3,123,910,1), (0,131,914,0))
    limb(glow, (0,120,911,0), (0,123,910,1), (0,127,912,0))

    # Nested diamond reliquary with a lantern-bright seed.
    for y in range(74,95):
        for x in range(9):
            d = abs(y-84)+1.35*x
            if d > 10:
                continue
            material = (bronze if d >= 8.5 else jade if d >= 6 else
                        patina if d >= 4 else glow)
            for z in range(907+int(d//4),917):
                pair(x,y,z,material)
    for pos, material in blocks.items():
        if pos[1] >= 66:  # Trim the buried end of each trunk.
            put(*pos, material)


