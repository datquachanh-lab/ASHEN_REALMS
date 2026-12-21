"""Warhound court. The broken watch wall stands outside the entire combat apron."""
import json
from math import atan2, degrees, hypot
from pathlib import Path


def build(put, ground):
    """Emit solid inlays at grade and freestanding structures on dry land."""
    book = Path(__file__).resolve().parents[2] / 'review/m4/grade-book.json'
    floor = json.loads(book.read_bytes())['floors'][0]
    site = next(m for m in floor['minis'] if m['id'] == 'valthera_gilded_warhound')
    cx, _, cz = site['boss']
    if (cx, cz) != (-340, 260) or site['radius'] != 60:
        raise ValueError("Recheck B3 geometry against new grades")
    roads = [(a, b) for route in floor['roads_xz'] for a, b in zip(route, route[1:])]

    def clearance(x, z):
        for (ax, az), (bx, bz) in roads:
            dx, dz = bx-ax, bz-az
            t = ((x-ax)*dx + (z-az)*dz) / max(1, dx*dx + dz*dz)
            t = max(0, min(1, t))
            if hypot(x-ax-t*dx, z-az-t*dz) <= 9:
                return False
        return True

    cells = {}
    slate = 'deepslate_bricks'
    gold = 'gold_block'
    brass = 'waxed_cut_copper'
    light = 'polished_diorite'
    lintel = 'stripped_dark_oak_log[axis=x]'

    def stone(x, y, z):
        value = (31*x + 43*z + 7*y + x*z) % 19
        if value < 3:
            return 'cracked_stone_bricks'
        if value < 6 and y < 70:
            return 'mossy_stone_bricks'
        return 'andesite' if value == 7 else 'stone_bricks'

    # The stand is northeast of the rune. Both pale ribbons flank the charge.
    vx, _, vz = site['stand']
    length = hypot(vx-cx, vz-cz)
    vx, vz = (vx-cx)/length, (vz-cz)/length
    for i in range(-65, 66):
        for j in range(-65, 66):
            r = hypot(i, j)
            if r > 65:
                continue
            side = abs(i*vz-j*vx)
            along = i*vx+j*vz
            block = None
            if r > 9 and -48 <= along <= 59 and abs(side-5) <= 1.4:
                block = 'smooth_sandstone' if abs(side-5) < .66 else 'sandstone'
            if 7.9 <= r <= 9.3:
                block = 'ochre_froglight' if i*j==0 else brass if min(abs(i), abs(j)) <= 1 else slate
            if max(abs(i), abs(j)) <= 2:
                block = 'polished_andesite'
            if abs(i)+abs(j) == 5 or (abs(i) == 2 and -3 <= j <= -1):
                block = slate
            if abs(i) == abs(j) and abs(i) <= 2:
                block = gold if i == 0 else brass
            if block:
                x, z = cx+i, cz+j
                cells[x, ground(x,z), z] = block

    # Small paw tracks lead from the approach. Only the pads catch the light.
    for step, distance in enumerate((49, 39, 29, 19)):
        side = -1 if step % 2 else 1
        px = cx + round(distance*vx + side)
        pz = cz + round(distance*vz + side)
        for i,j in ((0,0),(1,0),(0,1),(-2,-1),(-1,-2),(1,-2),(2,0)):
            x, z = px+i, pz+j
            cells[x,ground(x,z),z] = 'ochre_froglight' if (i,j)==(0,0) else brass

    # Vary both the height and circumference of the surviving curtain wall.
    for x in range(cx-74, cx+75):
        for z in range(cz-74, cz+75):
            r = hypot(x-cx,z-cz)
            if not 71 <= r <= 74 or not clearance(x,z):
                continue
            a = degrees(atan2(z-cz,x-cx)) % 360
            y = ground(x,z)
            if y < 62:
                continue
            for start, end, crown in ((10,31,5),(57,85,7),(95,137,6),
                                      (151,171,4),(193,222,7),(244,258,3),(317,341,5)):
                if not start <= a <= end:
                    continue
                height = min(crown, 1+int(min(a-start,end-a)/1.5))
                if a % 5 < 2:
                    height += 1
                for k in range(1,height+1):
                    cells[x,y+k,z] = slate if k == 1 else stone(x,y+k,z)
                break

    # Two jaws flank the ruined south gate. A staggered dark core supports
    # each pale, inward-curving tip. Bases hug the measured terrain.
    for sign,height in ((-1,19),(1,14)):
        x,z = cx+sign*9,cz+72
        footprint = [(x+i,z+j) for i in range(-3,4) for j in range(-3,4)
                     if abs(i)+abs(j) <= 5]
        base = max(ground(a,b) for a,b in footprint)
        if min(ground(a,b) for a,b in footprint) < 62:
            raise ValueError('B3 south gate needs dry ground')
        for a,b in footprint:
            for y in range(ground(a,b)+1, base+8):
                h = y-base
                if 3 <= h <= 6 and max(abs(a-x),abs(b-z)) > 2:
                    continue
                cells[a,y,b] = (slate if h <= 2 or h == 7 else
                                brass if h == 4 else stone(a,y,b))
        for h in range(8,height+1):
            t = (h-8)/(height-8)
            axis = x-sign*round(4*t*t)
            width = 2 if t < .4 else 1 if t < .97 else 0
            for i in range(-width,width+1):
                for j in range(-width,width+1):
                    if width == 2 and abs(i)+abs(j) == 4:
                        continue
                    cells[axis+i,base+h,z+j] = (light if i*sign <= 0 else 'andesite')
        # Banner beam, split cloth, and two hanging braziers.
        for i in range(-4,5):
            cells[x+i,base+8,z-3] = lintel
        cells[x,base+8,z-2] = 'stripped_dark_oak_log[axis=z]'
        for i in range(-1,2):
            for k in range(5 if i else 4):
                cells[x+i,base+7-k,z-4] = 'yellow_wool' if k==abs(i)+1 else 'blue_wool'
            cells[x+i,base+8,z-4] = lintel
        for i in (-4,4):
            for k in (6,7):
                cells[x+i,base+k,z-3] = 'chain[axis=y]'
            cells[x+i,base+5,z-3] = 'lantern[hanging=true]'
        # Broken chain hanging from the inner jaw.
        for k in range(3 if sign > 0 else 5):
            cells[x-sign*3,base+6-k,z] = 'chain[axis=y]'

    for (x,y,z), block in cells.items():
        r = hypot(x-cx,z-cz)
        if r <= 65:
            assert y == ground(x,z)
        elif not (67 <= r <= 80 and clearance(x,z) and y > ground(x,z)):
            raise ValueError(f'B3 clearance violation at {(x,y,z)}')
        put(x,y,z,block)
