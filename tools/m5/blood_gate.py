"""The Red Maw, Drak'Gor return arch and the rope-bound bridge approach."""


def build(put, protected):
    hide = "brown_terracotta"
    wood = "dark_oak_wood"
    rope = "stripped_spruce_wood"
    dark = "polished_blackstone"
    ivory = "smooth_sandstone"
    bone = "bone_block"
    brass = "waxed_exposed_cut_copper"
    red = "red_concrete"
    fold = "red_terracotta"
    ochre = "yellow_terracotta"
    amber = "shroomlight"
    light = "ochre_froglight"
    blocks = {}

    def pair(x,y,z,m):
        blocks[x,y,z] = blocks[-x,y,z] = m

    def beam(m,*nodes):
        for a,b in zip(nodes,nodes[1:]):
            steps = max(abs(p-q) for p,q in zip(a,b))
            prev = a
            for i in range(steps+1):
                x,y,z,r = (round(p+(q-p)*i/steps) for p,q in zip(a,b))
                if r==0:
                    pair(x,prev[1],prev[2],m)
                    pair(x,y,prev[2],m)
                prev = x,y,z
                for dx in range(-r,r+1):
                    for dy in range(-r,r+1):
                        d = min(r,2*r-abs(dx)-abs(dy))
                        for dz in range(-d,d+1):
                            pair(x+dx,y+dy,z+dz,m)

    # Bridge ropes and lashings stay on the outermost planks.
    for x in (-10,14):
        for z in range(46,76):
            d = min((z-46)%7,(74-z)%7)
            blocks[x,66,z] = wood
            blocks[x,67,z] = rope
            if d<2:
                blocks[x,68,z] = rope
            if d==0:
                for y,m in enumerate((wood,brass,wood,amber),66):
                    blocks[x,y,z] = m

    # Paired totems carry the ridge beam and the arch's sloping braces.
    beam(wood,(17,68,86,3),(17,93,86,3),(10,99,86,2),(0,100,86,3))
    beam(hide,(14,68,83,2),(14,81,83,2),(10,87,83,2),(0,91,83,2))
    beam(wood,(16,84,88,2),(8,92,88,2),(0,93,88,2))
    for y in (69,78,89):
        beam(brass,(17,y,86,3),(17,y+1,86,3))
        beam(rope,(14,y,82,1),(17,y,82,1))
    beam(ochre,(14,67,80,0),(14,80,80,0),(9,87,80,0),(0,90,80,0))
    for y in (72,83):
        beam(dark,(18,y,82,1),(18,y+1,81,1))
        beam(amber,(18,y+2,81,1),(18,y+5,81,0))
        pair(18,y+2,80,light)

    # Long split cloth panels ripple behind the outer horn tips.
    beam(wood,(12,98,87,1),(22,101,87,1))
    for x in range(17,23):
        for y in range(76+abs(x-20)*2+(5 if x==19 else 0),101):
            z = 87 + (0,1,2,1,0,-1)[((101-y)//3+x//3)%6]
            m = fold if x in (17,21) else red
            if abs(x-20)+abs(y-90)==3 or y==84:
                m = ochre
            pair(x,y,z,m)
            pair(x,y,z+1,m)
    # Bone crown and upward-curving horns framing the skull.
    beam(ivory,(6,100,85,3),(14,105,85,2),(19,111,85,2),
         (20,117,84,1),(18,122,83,0))
    beam(brass,(13,104,85,2),(15,106,85,2))
    for x,y in ((0,124),(5,120),(10,115)):
        beam(fold,(x//2,104,86,2),(x,112,86,2),(x,y,86,0))
        beam(ochre,(x//2,106,84,0),(x,y-2,85,0))

    # Heavy brow, black eye sockets, red paint and a long pair of sabres.
    beam(ivory,(0,93,84,4),(0,105,84,6))
    beam(bone,(4,96,84,3),(8,102,84,3),(6,106,84,3))
    beam(dark,(4,99,80,2),(8,101,80,2))
    beam(amber,(3,99,78,1),(8,101,78,1))
    beam(light,(4,99,77,0),(7,100,77,0))
    beam(bone,(1,102,79,1),(9,106,79,2),(13,108,80,0))
    beam(red,(1,105,78,1),(8,108,78,1))
    beam(ochre,(0,103,77,0),(0,112,84,0))
    beam(bone,(0,100,80,1),(0,93,80,3),(4,92,80,2))
    beam(dark,(1,96,77,0),(2,93,77,0))
    for x in (1,4):
        beam(ivory,(x,90,80,1),(x,87,80,0))
    beam(bone,(7,96,81,2),(9,90,80,1),(8,84,79,1),(5,80,78,0))
    beam(brass,(8,94,81,2),(8,93,81,2))
    for (x,y,z),m in blocks.items():
        if 66<=y<=76 and protected(x,z):
            continue
        put(x,y,z,m)
    return [(-6,100,77,light),(8,93,79,brass)]
