"""Nexus cloth exchange. Local x runs away from the square on both banks."""


def build(put):
    oak = "dark_oak_log"
    beam = oak + "[axis=z]"
    joist = oak + "[axis=x]"
    pine = "spruce_planks"
    slate = "deepslate_tiles"
    jade = "waxed_weathered_cut_copper"
    brass = "waxed_cut_copper"
    stone = "stone_bricks"
    glow = "ochre_froglight"
    blocks = {}

    def p(x, h, z, m):
        blocks[side*x, 100+h, z] = m

    def box(a, b, low, high, c, d, m):
        for x in range(a, b+1):
            for z in range(c, d+1):
                for h in range(low, high+1):
                    p(x, h, z, m)

    def pendant(x, h, z):
        p(x, h-1, z, "chain")
        p(x, h-2, z, "lantern[hanging=true]")

    def hall(x, z, r, floors, roof, plaster, cloth, goods):
        rear = 69
        eave = floors*6
        for level in range(floors):
            h = level*6
            front = x - int(level > 0)
            if level:
                box(front, rear, h, h, z-r, z+r, pine)
            for v in range(-r, r+1):
                for wall in (front, rear):
                    frame = abs(v) in (3, r) or (level and v == 0)
                    if not level and wall == x and abs(v) <= 2:
                        continue
                    box(wall, wall, h, h+5, z+v, z+v,
                        oak if frame else plaster if level else stone)
                    if abs(v) in (r-3, r-2) or (level and abs(v) == 1):
                        for j in (2, 3, 4):
                            p(wall, h+j, z+v, glow if j == 3 else "honeycomb_block")
                        p(wall-1, h+1, z+v, pine)
            for s in (-1, 1):
                v = z+s*r
                for u in range(front+1, rear):
                    post = (u-front)%5 == 0
                    box(u, u, h, h+5, v, v, oak if post else plaster if level else stone)
                    if (u-front)%5 in (2, 3):
                        box(u, u, h+2, h+3, v, v, glow)
                box(front-2, rear+1, h+6, h+6, v, v, joist)
                # Curved entry arch and projecting gallery supports.
                for k in range(2):
                    p(front-1, h+4+k, z+s*(3-k), pine)
            for wall in (front-1, rear+1):
                box(wall, wall, h+6, h+6, z-r, z+r, beam)
            if level:
                for s in (-1, 1):
                    for k in range(3):
                        p(front-1, h+2+k, z+s*(r-1-k), oak)
        # Counter, display wall, runners and suspended lights in open shop.
        box(rear-5, rear-5, 0, 1, z-r+3, z+r-3, pine)
        for s in (-1, 1):
            box(x+3, rear-2, 0, 2, z+s*(r-1), z+s*(r-1), goods)
            p(rear-5, 2, z+s*(r-3), "lantern")
            for u in (x+2, rear-7):
                pendant(u, 6, z+s*3)
            box(x, rear-6, 0, 0, z+s*2, z+s*2, "yellow_carpet")
        box(x, rear-6, 0, 0, z-1, z+1, cloth+"_carpet")
        box(x-4, x-1, 5, 5, z-4, z+4, pine)
        for v in range(-4, 5):
            p(x-4, 5, z+v, ("white" if v%2 else cloth)+"_wool")
        for s in (-1, 1):
            box(x-4, x-4, 0, 4, z+s*4, z+s*4, oak)
            pendant(x-4, 5, z+s*3)
        box(x-1, rear, eave, eave, z-r, z+r, pine)
        # Timber gable, stepped flashing, diamond oculus and ridge finials.
        for v in range(-r-1, r+2):
            top = eave+r+2-abs(v)
            for u in (x-1, rear):
                box(u, u, eave+1, top-1, z+v, z+v, oak if v%4 == 0 else plaster)
            box(x-3, rear+2, top, top, z+v, z+v, roof if v else brass)
            for u in (x-3, rear+2):
                p(u, top-1, z+v, beam)
                p(u, top, z+v, brass if abs(v) in (0,r+1) else slate)
        for v in range(-3, 4):
            for j in range(-3, 4):
                d = abs(v)+abs(j)
                if d <= 3:
                    p(x-2, eave+4+j, z+v, brass if d == 3 else glow if d else oak)
        for u in (x-3, rear+2):
            p(u, eave+r+3, z, brass)
            p(u, eave+r+4, z, "lightning_rod")

    def turret(x, z, h, roof, cloth):
        for u in range(-5, 6):
            for v in range(-5, 6):
                radius = max(abs(u), abs(v), (abs(u)+abs(v)+1)*2//3)
                if radius <= 4:
                    box(x+u, x+u, 0, h, z+v, z+v, stone)
                    if radius == 4:
                        for j in range(3, h-1, 6):
                            if u*v == 0:
                                box(x+u, x+u, j, j+2, z+v, z+v, glow)
                            p(x+u, j+3, z+v, oak)
                if radius <= 5:
                    p(x+u, h, z+v, slate)
                    base = h+1+(5-radius)*2
                    box(x+u, x+u, base, base+1, z+v, z+v,
                        brass if radius in (0,4) else roof)
        box(x, x, h+13, h+17, z, z, "dark_oak_fence")
        for j in range(1, 6):
            box(x, x, h+15+j//3, h+17+j//3, z+j, z+j, cloth+"_wool")
        p(x, h+18, z, brass)

    def stall(z, cloth, goods):
        for x in range(36, 44):
            h = 6-abs(x-40)//2
            for v in range(-5, 6):
                p(x, h, z+v, (cloth if v%4 in (0,1) else "white")+"_wool")
        for s in (-1, 1):
            for x in (37, 42):
                box(x, x, 0, 4, z+s*4, z+s*4, "spruce_fence")
            box(37, 42, 4, 4, z+s*4, z+s*4, joist)
            pendant(38, 5, z+s*3)
            p(37, 1, z+s*3, "lantern")
        box(37, 37, 0, 0, z-3, z+3, pine)
        box(37, 37, 1, 1, z-2, z+2, goods)
        box(42, 42, 0, 1, z-3, z+3, oak)
        box(42, 42, 2, 2, z-2, z+2, goods)

    for side in (-1, 1):
        west = side < 0
        dyes = ("red", "cyan", "orange") if west else ("blue", "green", "red")
        wares = (("bookshelf", "hay_block", "pumpkin") if west else
                 ("lapis_block", "melon", "red_mushroom_block"))
        for i, (z, r) in enumerate(((-24, 7), (1, 9), (28, 8))):
            tall = i == (1 if west else 2)
            hall((51, 49, 53)[i], z, r, 3 if tall else 2,
                 jade if tall else slate, "calcite" if i != 2 else "smooth_sandstone",
                 dyes[i], wares[i])
            stall(z+(-4, 5, -3)[i]*side, dyes[i], wares[i])
        turret(60, -12 if west else 15, 26, jade, dyes[0])
        turret(63, 15 if west else -12, 18, slate, dyes[2])

    for xyz, m in blocks.items():
        put(*xyz, m)

