"""Ancient Sylvaris canopy trees. All positions are local until emission."""
from functools import lru_cache
from math import ceil, cos, sin, tau
from random import Random


@lru_cache(maxsize=64)
def _brush(q):
    r = q // 4
    return [(i, j, k) for i in range(-r, r + 1) for j in range(-r, r + 1)
            for k in range(-r, r + 1) if 16 * (i*i + j*j + k*k) <= q*q]


def tree(put, x, y, z, seed, scale=1.0):
    """Grow a knotted, three-leader tree from feet level, inside a 20s radius."""
    if scale <= 0:
        raise ValueError('scale must be positive')
    rng = Random(seed)
    blocks = {}
    lights = []
    radius2 = (20 * scale)**2
    height = int(46 * scale)
    phase = rng.random() * tau
    twist = rng.choice((-1, 1))

    def point(angle, radius, level):
        return (round(cos(angle)*radius*scale), round(level*scale),
                round(sin(angle)*radius*scale))

    def limb(*nodes):
        # Walk one lattice edge at a time, even for the thinnest twigs.
        for (start, thick), (end, thin) in zip(nodes, nodes[1:]):
            p = list(start)
            n = max(1, max(abs(b-a) for a, b in zip(start, end)))
            for t in range(n+1):
                brush = _brush(round(4*scale*(thick+(thin-thick)*t/n)))
                for axis in (1, 0, 2):
                    v = round(start[axis]+(end[axis]-start[axis])*t/n)
                    if p[axis] == v and (t or axis != 1):
                        continue
                    p[axis] = v
                    a, h, b = p
                    for i, j, k in brush:
                        blocks[a+i, h+j, b+k] = 'dark_oak_wood'

    def crown(center, size):
        a, h, b = center
        r = size * scale
        width = ceil(r)
        for i in range(-width, width+1):
            for k in range(-width, width+1):
                depth = r*r-i*i-k*k
                if depth < 0:
                    continue
                d = depth**0.5
                top = round(.55*d + rng.uniform(-.45, .45))
                for j in range(-round(.32*d), top+1):
                    leaf = 'oak'
                    if j == top and rng.random() < .13:
                        leaf = 'flowering_azalea'
                    elif j >= 0:
                        leaf = 'azalea'
                    blocks.setdefault((a+i, h+j, b+k), leaf+'_leaves[persistent=true]')

    for i in range(8):
        angle = phase + i*tau/8
        reach = rng.uniform(6, 10)
        limb(((0, round(5*scale), 0), 2.4), (point(angle, 4, 1), 1.6),
             (point(angle+.22*twist, reach, -1), .85),
             (point(angle+.22*twist, reach, -5), .4))

    for i in range(3):
        angle = phase + i*tau/3
        peak = 41 - 4*i + rng.uniform(-1, 1)
        tip = point(angle+1.25*twist, 3+2*i, peak)
        spine = [(0, 0, 0), point(angle, 2.6, 8),
                 point(angle+.65*twist, 1.7, 16),
                 point(angle+twist, 4, 23), point(angle+1.5*twist, 5, 29), tip]
        limb(*zip(spine, (2.9, 1.95, 1.65, 1.25, 1, .45)))
        crown(tip, 5.8)
        for level in range(3):
            direction = angle + twist*(.38 + .72*level + rng.uniform(-.16, .16))
            h = 19 + 6*level + rng.uniform(-1.6, 1.6)
            reach = rng.uniform(13, 15) - level*1.5
            elbow = point(direction, 8, h-4)
            end = point(direction+.14*twist, reach, h)
            fork = point(direction-.34*twist, reach-1, h+2)
            limb((spine[level+1], 1.45), (elbow, 1),
                 (point(direction, reach-1, h-2), .75), (end, .35))
            limb((elbow, .95), (fork, .35))
            crown(end, rng.uniform(4.3, 5.3))
            crown(fork, 3.7)
            lights.append(end)

    # Start vines beneath the final wood surface. Stop at crossing branches.
    for a, h, b in lights:
        while blocks.get((a, h-1, b)) == 'dark_oak_wood':
            h -= 1
        length = round(scale*rng.randint(4, 8))
        for j in range(1, length+1):
            if blocks.get((a, h-j, b)) == 'dark_oak_wood':
                length = j-1
                break
        for j in range(1, length+1):
            blocks[a, h-j, b] = ('cave_vines[age=25,berries=true]' if j == length
                                  else 'cave_vines_plant[berries=false]')

    for (a, h, b), block in blocks.items():
        if -6 <= h < height and a*a+b*b <= radius2:
            put(x+a, y+h, z+b, block)
