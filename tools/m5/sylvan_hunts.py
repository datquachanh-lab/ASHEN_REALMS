"""Landmarks for the five outer Sylvaris hunts, at the supplied flat plots."""
from math import ceil, cos, sin, hypot, tau
from random import Random


def build(put, index, x, z):
    rng = Random(50200 + index)
    vox = {}
    bark = 'dark_oak_wood'
    gold = 'ochre_froglight'
    cool = 'verdant_froglight'
    vine = 'green_terracotta'
    moss = 'moss_block'
    stone = 'stone_bricks'

    def dot(a, h, b, m):
        if h >= 0:
            vox[round(a), round(h), round(b)] = m

    def radial(t, r, h):
        return round(r*cos(t)), h, round(r*sin(t))

    def disc(a, h, b, r, m, inner=0):
        n = ceil(r)
        for i in range(-n, n+1):
            for k in range(-n, n+1):
                if inner <= hypot(i, k) <= r:
                    dot(a+i, h, b+k, m)

    def limb(m, *points):
        for p, q in zip(points, points[1:]):
            steps = 3 * max(1, *(abs(p[j]-q[j]) for j in range(3)))
            for s in range(steps+1):
                a, h, b, r = (u+(v-u)*s/steps for u,v in zip(p,q))
                for j in range(ceil(h-r), int(h+r)+1):
                    # Centre each section on a whole block to keep narrow tips solid.
                    disc(round(a), j, round(b), (max(0, r*r-(j-h)**2))**0.5, m)

    def pendant(a, h, b, drop, light):
        for j in range(drop):
            dot(a, h-j, b, 'chain')
        dot(a, h-drop, b, 'waxed_oxidized_copper')
        dot(a, h-drop-1, b, light)
        dot(a, h-drop-2, b, 'waxed_cut_copper')

    if index == 2:
        # A luminous flower cup with two whorls of upswept petals.
        limb(vine, (0,0,0,3), (-2,10,1,2), (1,18,0,2), (0,23,0,3))
        for i in range(7):
            t = i*tau/7
            limb(vine, (*radial(t,10,0),1), (*radial(t,5,2),2), (0,6,0,2))
            h = 9 + i%3*3
            limb(moss, (-1,h-4,1,1), (*radial(t,7,h),2), (*radial(t,11,h+3),1))
            pendant(*radial(t,7,h-2), 3, gold)
            for offset, length, rise, color in ((0,11,29,'pink_concrete'), (.45,7,32,'pink_wool')):
                u = t+offset
                for w in (-1,0,1):
                    v = u+w*.17
                    limb(color, (0,22,0,2), (*radial(v,length-3,rise-4),2),
                         (*radial(v,length,rise-1),1), (*radial(u,length,rise),1))
                limb('cherry_planks', (*radial(u,length-4,rise-3),1),
                     (*radial(u,length-1,rise),1))
            limb('yellow_terracotta', (0,24,0,1), (*radial(t,3,33+i%3),1))
            disc(*radial(t,3,34+i%3), 1, gold)

    elif index == 3:
        # Three staggered caps with striped gills and draping spores.
        for a,b,h,r in ((-7,5,13,5),(7,4,19,6),(-2,-3,29,10)):
            limb('smooth_sandstone', (a,0,b,3), (a+2,h//2,b,1.6), (a,h,b,3))
            for j,scale in enumerate((.45,.72,.93)):
                disc(a,h-3+j,b,r*scale,'birch_planks')
            for i in range(12):
                t = i*tau/12
                u,_,v = radial(t,r*.74,0)
                limb('warped_planks', (a,h-3,b,1), (a+u,h-1,b+v,1))
                if i%2 == 0:
                    pendant(a+u,h-2,b+v,2+i%5,cool)
            for j,scale in enumerate((1,.95,.85,.70,.55,.28)):
                disc(a,h+j,b,r*scale,'warped_wart_block' if j else 'dark_prismarine')
                if j in (1,3,5):
                    for i in range(7):
                        u,_,v = radial((i+.3*j)*tau/7,r*scale,0)
                        dot(a+u,h+j,b+v,'pearlescent_froglight' if i%3 == 0 else 'calcite')

    elif index == 4:
        # Two roots vaulted over the channel, curling into forked antlers.
        for s in (-1,1):
            limb(bark, (-10,0,s*7,3), (-8,13,s*6,2.6), (-3,19,s*3,2),
                 (4,21,-s*3,2.5), (9,11,-s*6,2), (11,0,-s*7,2))
            limb('spruce_wood', (9*s,0,11,2), (7*s,7,7,2), (8*s,14,5,2),
                 (5*s,21,2,2), (10*s,27,1,1.5), (11*s,33,0,1))
            limb(bark, (9*s,26,1,1), (6*s,29,0,1), (6*s,32,0,1))
            for b in (-7,7):
                limb(moss, (12*s,0,b,1), (10*s,10,b,1), (7*s,16,b,1), (3*s,21,b//2,1))
                pendant(7*s,15,b,5,cool)
        for j in range(6):
            disc(0,18-j,0, min(j+1,6-j),gold if j in (2,3) else 'honeycomb_block')

    elif index == 5:
        # Open shrine. Four stone lancets carry an emerald seed in a gold cage.
        for i in range(4):
            t = (i+.5)*tau/4
            a,_,b = radial(t,10,0)
            for h in range(21):
                r = 3.5 if h<3 or h in (6,17,19) else 2.4
                disc(a,h,b,r, 'chiseled_stone_bricks' if r>3 else stone)
                if 7 <= h <= 16:
                    for axis in (0,1):
                        dot(a+(2 if a>0 else -2)*axis,h,b+(2 if b>0 else -2)*(1-axis),
                            gold if h in (8,15) else 'dark_prismarine')
            limb(stone, (a,20,b,2), (*radial(t,7,25),2), (0,28,0,2))
            limb('dark_prismarine', (a,18,b,2), (*radial(t,13,25),1),
                 (*radial(t,13,30),1))
            pendant(a,24,b,3,gold)
            limb('waxed_cut_copper', (0,29,0,1), (*radial(t,5,35),1), (0,42,0,1))
        for h in range(29,43):
            r = min(3, h-28, 43-h)
            disc(0,h,0,r,cool if h in (33,37,41) else 'emerald_block')
        for h in (26,27,28):
            disc(0,h,0,6,'waxed_cut_copper' if h==27 else 'dark_prismarine',4)
        pendant(0,26,0,6,gold)

    elif index == 6:
        # A lightning-split hollow trunk with a pair of spirit eyes on each face.
        for a in range(-10,11):
            for b in range(-10,11):
                r = hypot(a,b)
                if not 5.8 <= r <= 9.1:
                    continue
                height = round(21+a*.9+3*sin(a*1.4+b*.7))+rng.randrange(3)
                for h in range(height):
                    if h < 11-min(abs(a),abs(b)) and min(abs(a),abs(b)) <= 3:
                        continue
                    m = 'stripped_spruce_wood' if r<7 else bark
                    if h==height-1:
                        m = moss if rng.random()<.5 else 'stripped_oak_wood'
                    dot(a,h,b,m)
        for i in range(4):
            t = i*tau/4
            for s in (-1,1):
                limb('spruce_wood', (*radial(t+s*.48,13,0),1),
                     (*radial(t+s*.55,9,7),2), (*radial(t+s*.35,8,13),1))
                for j in (2,3,4):
                    a,h,b = radial(t,9,12+j//3)
                    dot(a-s*j*sin(t),h,b+s*j*cos(t),'sea_lantern' if j<4 else 'prismarine')
                limb('spruce_wood', (*radial(t+s*.28,9,14),1),
                     (*radial(t+s*.57,10,17),1), (*radial(t+s*.62,10,20),1))
        for h in range(7):
            disc(0,h,0,1+min(h,6-h)*.6,'sea_lantern' if h%2 else 'prismarine')
    else:
        raise ValueError(index)

    for (a,h,b),m in vox.items():
        if m==stone and rng.random()<.23:
            m=rng.choice(('mossy_stone_bricks','cracked_stone_bricks'))
        if m==bark and rng.random()<.09:
            m='spruce_wood'
        assert max(abs(a),abs(b)) <= 13 and 0 <= h <= 50
        put(x+a,70+h,z+b,m)

