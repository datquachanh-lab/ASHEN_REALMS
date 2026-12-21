"""Selene's court, looking north along the processional road."""


def build(put):
    blocks = {}
    bark = "dark_oak_wood"
    wood = "spruce_wood"
    sap = "stripped_spruce_wood"
    white = "smooth_quartz"
    pearl = "calcite"
    gold = "gold_block"
    bronze = "waxed_exposed_cut_copper"
    green = "dark_prismarine"
    jade = "waxed_oxidized_cut_copper"
    sea = "sea_lantern"
    lamp = "ochre_froglight"

    def pair(x,y,z,m):
        blocks[x,y,z] = blocks[-x,y,z] = m

    def stroke(m,*path):
        # Tapering square sections with bevelled corners. Bridge every diagonal.
        for start,end in zip(path,path[1:]):
            n = max(abs(p-q) for p,q in zip(start,end))
            last = start
            for i in range(n+1):
                x,y,z,r = (round(a+(b-a)*i/n) for a,b in zip(start,end))
                if not r:
                    pair(x,last[1],last[2],m)
                    pair(x,y,last[2],m)
                last = x,y,z
                for a in range(-r,r+1):
                    for b in range(-r,r+1):
                        h = min(r,2*r-abs(a)-abs(b))
                        for c in range(-h,h+1):
                            pair(x+a,y+b,z+c,m)

    def disk(x,y,z,r,m,rim=None):
        for a in range(-r,r+1):
            for b in range(-r,r+1):
                d = max(abs(a),abs(b),0.7*(abs(a)+abs(b)))
                if d <= r:
                    pair(x+a,y,z+b,rim if rim and d > r-1 else m)

    def drop(x,y,z,length):
        for j in range(length):
            pair(x,y-j,z,bronze if j%4 else gold)
        disk(x,y-length,z,1,green,gold)
        pair(x,y-length-1,z,lamp)
        pair(x,y-length-2,z,sea)
        pair(x,y-length-3,z,gold)

    # Splayed roots, twisted fluting and the vaulted underside of the skybridge.
    stroke(bark,(36,69,-91,9),(34,86,-92,6),(38,105,-91,6),(36,128,-92,3))
    for x,z in [(22,-77),(30,-70),(49,-71),(53,-91),(48,-106),(24,-108)]:
        u,v = round((x-36)*0.43),round((z+91)*0.43)
        stroke(wood,(36+u,92,-91+v,2),(35+u,78,-91+v,4),
               ((x+36+u)//2,73,(z-91+v)//2,2),(x,70,z,0))
    stroke(sap,(30,72,-78,1),(33,84,-84,1),(39,98,-85,1),(40,109,-87,1))
    stroke(wood,(33,82,-92,5),(25,91,-92,4),(16,98,-92,3),(0,102,-92,2))
    stroke(wood,(39,88,-92,4),(46,97,-85,3),(48,107,-83,2))
    stroke(bark,(38,90,-94,4),(46,112,-99,3),(47,125,-99,2))
    stroke(wood,(38,100,-91,4),(29,107,-86,3),(24,115,-84,2))
    for x,y,z,r in [(45,99,-91,8),(49,106,-95,5),(28,101,-97,7),
                    (38,89,-98,8),(46,123,-99,8),(48,116,-102,6),
                    (24,108,-86,5),(44,94,-80,5),(30,92,-85,5)]:
        for j in range(-3,4):
            disk(x,y+j,z,r-abs(j), "moss_block" if j>=1 else
                 "green_terracotta" if j>=-1 else "green_concrete")
    for x,y,z,n in [(46,94,-78,10),(50,99,-89,8),(26,92,-84,5),(48,121,-95,10)]:
        drop(x,y,z,n)

    # Twin pointed arches, golden tracery and a colonnaded walk.
    for z in (-97,-85):
        stroke(white,(32,81,z,1),(27,91,z,1),(17,98,z,1),(6,101,z,1),(0,104,z,1))
        stroke(gold,(32,81,z+2,0),(27,91,z+2,0),(17,98,z+2,0),
               (6,101,z+2,0),(0,104,z+2,0))
        for x in range(5,30,4):
            base = 104-round(x*0.55)
            stroke(pearl,(x,base,z,0),(x,105,z,0))
    for x in range(35):
        for z in range(-98,-83):
            for y,m in [(104,green),(105,bronze),(106,white)]:
                pair(x,y,z,m)
        for z in (-98,-84):
            pair(x,108,z,gold)
            pair(x,107,z,sea if x%4==0 else jade)
    for x,y,n in [(0,102,9),(7,100,6),(15,98,8),(23,94,6)]:
        drop(x,y,-85,n)

    def pavilion(x,y,z,r,h,spire):
        # Open lancet windows, flared roof, gilt ribs and a luminous finial.
        for j,t,m in [(-3,r-1,green),(-2,r+1,bronze),(-1,r+2,white),(0,r+1,jade)]:
            disk(x,y+j,z,t,m,gold if j==-2 else None)
        for j in range(h):
            disk(x,y+j,z,r-2,green)
            for a in (-1,1):
                for b in range(-r+2,r-1):
                    if abs(b) <= max(0,min(2,h-j-2)):
                        pair(x+b,y+j,z+a*(r-1),lamp if j>1 else bronze)
                        pair(x+a*(r-1),y+j,z+b,lamp if j>1 else bronze)
                for b in (-1,1):
                    p = min(r-1,max(1,h-j))
                    pair(x+b*min(p+1,r-1),y+j,z+a*r,white)
                    pair(x+a*r,y+j,z+b*min(p+1,r-1),white)
                    pair(x+b*p,y+j,z+a*r,white)
                    pair(x+a*r,y+j,z+b*p,white)
                    pair(x+a*(r-1),y+j,z+b*(r-1),pearl)
            if j in (1,h-1):
                disk(x,y+j,z,r,bronze,gold)
        top = y+h
        disk(x,top,z,r+1,white)
        for j in range(spire):
            t = round((r+2)*(1-j/spire)**1.65)
            disk(x,top+j+1,z,t,green if j%4 else jade, jade if j else gold)
            for a in (-1,1):
                pair(x+a*t,top+j+1,z,bronze)
                pair(x,top+j+1,z+a*t,bronze)
        for j,m in enumerate((gold,sea,gold),1):
            pair(x,top+spire+j,z,m)
        for a in (-1,1):
            u=x+a*(r+1)
            stroke(white,(u,y-1,z,0),(u,y+h-1,z,0),
                   (u+a*2,y+h+4,z,0),(u+a*2,y+h+8,z,0))
            pair(u+a*2,y+h+8,z,sea)
            drop(u,y-1,z,5)

    pavilion(36,108,-92,7,21,24)
    pavilion(47,101,-82,4,12,13)
    pavilion(24,112,-83,4,12,15)
    pavilion(46,125,-100,4,10,13)

    # Astronomical dais with two ivory arms curling around the open sky.
    for y,r,m in [(107,11,white),(108,10,green),(109,8,gold),(110,6,white),(111,4,sea)]:
        disk(0,y,-91,r,m)
    stroke(white,(6,108,-90,1),(15,115,-90,1),(20,125,-90,1),
           (20,136,-90,0),(16,143,-90,0),(10,148,-90,0))
    stroke(jade,(9,109,-88,0),(16,115,-88,0),(21,125,-88,0),
           (21,135,-89,0),(17,143,-89,0),(10,148,-89,0))
    for x,y in [(20,134),(17,142),(10,148)]:
        pair(x,y,-89,sea)
    # A slender glass armature supports the floating-looking star.
    for y in range(111,144):
        pair(0,y,-90,"light_blue_stained_glass")
    for x in range(-16,17):
        for y in range(-16,17):
            outer = x*x+y*y
            inner = (x-6)**2+(y-4)**2
            if outer<=256 and inner>=201:
                for z in range(-93,-88):
                    blocks[x,127+y,z] = (lamp if z==-89 and
                        (outer>=223 or inner<=228) else gold if z>=-90 else bronze)
    for a in range(-9,10):
        for b in range(-11,12):
            u,v = abs(a),abs(b)
            if (u+v*0.31<=3.5 or v+u*0.4<=3.5 or (abs(u-v)<=1 and max(u,v)<=5)):
                for z in range(-91,-87):
                    blocks[5+a,130+b,z] = (sea if u+v<=3 else lamp if min(u,v)==0 else white)
    for pos,m in blocks.items():
        if pos[1] >= 69:
            put(*pos,m)


