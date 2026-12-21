"""Four Sylvaris votive sculptures. Local coordinates are right, up, toward stand."""
from math import hypot

BARK = 'dark_oak_wood'
WOOD = 'stripped_spruce_wood'
BONE = 'calcite'
MOSS = 'moss_block'
JADE = 'dark_prismarine'
TEAL = 'prismarine_bricks'
GILT = 'gold_block'
LIGHT = 'sea_lantern'
EMBER = 'shroomlight'


def build(put, d):
    for mini in d['minis']:
        bx, y, bz = mini['boss']
        sx, _, sz = mini['stand']
        dx, dz = sx-bx, sz-bz
        length = hypot(dx, dz)
        fx, fz = dx/length, dz/length
        # Inverse sampling fills diagonal seams. A second pass retains thin tips.
        shape = {}

        def oval(m, u, h, v, a, b, c):
            for i in range(-int(a), int(a)+1):
                for j in range(-int(b), int(b)+1):
                    q = (i/a)**2 + (j/b)**2
                    if q > 1:
                        continue
                    r = int(c*(1-q)**.5+1e-8)
                    for k in range(-r, r+1):
                        shape[u+i, h+j, v+k] = m

        def stroke(m, r, *pts):
            for p, q in zip(pts, pts[1:]):
                n = max(1, 2*max(abs(a-b) for a,b in zip(p,q)))
                for t in range(n+1):
                    xyz = [round(a+(b-a)*t/n) for a,b in zip(p,q)]
                    oval(m, *xyz, r,r,r)

        # Worn plinth, inlaid roots and low paired offerings.
        oval('mossy_cobblestone', 0,-1,0, 17,4,6)
        oval(JADE, 0,1,0, 15,2,5)
        for s in (-1,1):
            for i in (6,12):
                u = s*i
                stroke(BARK, 1.6, (u,-2,4),(u,3,4),(u-s,5,3))
                stroke(WOOD, .8, (u,0,6),(u,3,6),(u-s,4,5))
                oval(TEAL, u,1,6, 1.5,1.5,1)
                shape[u,1,7] = LIGHT
                shape[u,3,6] = GILT

        if mini['name'] == 'Ancient Shellback':
            # Domed carapace with raised scutes, slab feet and an elder's beak.
            oval(JADE, 0,7,-1, 16,12,7)
            for i in range(-3,4):
                h = 17-i*i
                oval(TEAL, i*4,h,1, 3,3,3)
                oval(MOSS, i*4,h+2,1, 3,1,2)
                shape[i*4,h+1,4] = EMBER
            for s in (-1,1):
                stroke(GILT, 1, (0,15,5),(s*6,14,5),(s*12,10,4),(s*16,8,1))
                stroke(BARK, 3, (s*10,7,2),(s*13,2,3))
                for i in range(3):
                    oval(BONE, s*(11+2*i),1,5, 1,1.6,2)
            oval('tuff', 0,8,4, 6,5,4)
            oval(WOOD, 0,6,7, 4,2,2)
            for s in (-1,1):
                oval(BARK, s*3,9,7, 2,2,1)
                oval(EMBER, s*3,9,8, 1,1,.8)
                stroke(JADE, 1, (s,10,8),(s*5,12,6))
            stroke(BONE, 1, (0,8,8),(0,6,9))
        elif mini['name'] == 'Archdruid Queen':
            # Leaf mantle surrounding an open, fluted crown and suspended seed.
            oval(JADE, 0,7,0, 10,8,4)
            oval(BARK, 0,16,0, 7,9,4)
            oval(BONE, 0,16,2, 5,7,3)
            for s in (-1,1):
                for i in range(3):
                    u = 7+i*4
                    stroke(JADE, 2.3, (s*4,4,0),(s*u,10-i*2,0),(s*(u+3),19-i*3,-1))
                    stroke(TEAL, 1, (s*5,5,3),(s*u,10-i*2,2),(s*(u+3),19-i*3,0))
                stroke(GILT, 1.5, (0,18,5),(s*7,22,3),(s*11,29,0),(s*9,34,0))
                stroke(GILT, 1.5, (s*5,21,3),(s*5,27,2))
                stroke(JADE, .7, (s,16,5),(s*4,17,4))
                shape[s*2,16,6] = LIGHT
                stroke(GILT, .8, (0,3,5),(s*7,10,4),(s*7,15,3))
                oval(LIGHT, s*7,13,4, 1,2,1)
            stroke('iron_bars', .6, (0,22,1),(0,26,1))
            oval(TEAL, 0,29,1, 3,5,2)
            oval(LIGHT, 0,29,3, 1,3,1)
        elif mini['name'] == 'Heartwood Hydra':
            for s,h in ((-1,17),(1,21),(0,28)):
                u = 13*s
                neck = [(4*s,2,0),(11*s,8,-1),(8*s,h-6,-1),(u,h,1)]
                stroke(BARK, 3, *neck)
                stroke(WOOD, 1.7, *((a,b,c+2) for a,b,c in neck))
                oval(MOSS, u,h,2, 5,4,4)
                oval(BARK, u,h-2,5, 4,3,2)
                oval(WOOD, u,h-4,5, 4,1,3)
                oval(JADE, u,h,5, 4,2,3)
                for k in (-1,1):
                    stroke(BONE, 1, (u+k*3,h+2,1),(u+k*6,h+6,-1))
                    stroke(BONE, .7, (u+k*3,h-1,7),(u+k*3,h-3,7))
                    oval(EMBER, u+k*3,h+2,5, 1,1,1)
                    shape[u+k,h+1,8] = BARK
        elif mini['name'] == 'Verdant Stag Lord':
            stroke(BARK, 5, (0,3,-1),(0,16,0))
            oval(WOOD, 0,15,2, 6,8,4)
            oval(BONE, 0,12,5, 3,6,3)
            oval(BARK, 0,9,8, 3,2,1)
            for s in (-1,1):
                stroke(MOSS, 2, (s*4,17,0),(s*11,20,-1))
                stroke(JADE, 1, (s*2,14,6),(s*5,17,4))
                oval(LIGHT, s*4,15,6, 1,1,1)
                stroke(GILT, 1, (0,17,6),(s*7,24,1))
                stroke(BONE, 1.6, (s*4,20,0),(s*9,25,0),(s*17,28,-1),(s*20,34,-2))
                for u,h,t in ((8,24,32),(13,27,37),(18,30,39)):
                    stroke(BONE, 1, (s*u,h,0),(s*(u-2),t-3,0),(s*u,t,0))
                    shape[s*u,t+1,0] = EMBER
                stroke(GILT, 1, (0,3,5),(s*5,7,2))
            oval(LIGHT, 0,19,6, 1,2,1)
        else:
            raise ValueError(mini['name'])

        columns = {}
        for (u,h,v),m in shape.items():
            columns.setdefault((u,v), {})[h] = m
        world = {}
        for (u,v),col in columns.items():
            x = round(fx*(v-52)-fz*u)
            z = round(fz*(v-52)+fx*u)
            world.setdefault((x,z), {}).update(col)
        for x in range(-62,63):
            for z in range(-62,63):
                col = columns.get((round(-fz*x+fx*z), round(fx*x+fz*z+52)))
                if col:
                    world.setdefault((x,z), {}).update(col)
        for (x,z),col in world.items():
            assert 41 <= hypot(x,z) <= 62, (mini['name'], x,z)
            for h,m in col.items():
                put(bx+x, y+h, bz+z, m)
