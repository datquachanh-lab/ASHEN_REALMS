"""The Crimson Lord, poised to launch from the Draconis escarpment."""


def build(put):
    vox = {}
    red = "red_concrete"
    scale = "red_nether_bricks"
    hide = "red_terracotta"
    shadow = "nether_bricks"
    obsidian = "polished_blackstone"
    ivory = "bone_block"
    tooth = "calcite"
    belly = "orange_terracotta"
    gold = "yellow_terracotta"
    eye = "ochre_froglight"
    flame = "shroomlight"

    def pair(x,y,z,m):
        if y>=82:
            vox[x,y,z] = vox[-x,y,z] = m

    def stroke(m,*nodes,mirror=True):
        for a,b in zip(nodes,nodes[1:]):
            steps = max(abs(i-j) for i,j in zip(a,b))
            last = a
            for k in range(steps+1):
                x,y,z,r = (round(i+(j-i)*k/steps) for i,j in zip(a,b))
                if not r:
                    if mirror:
                        pair(x,last[1],last[2],m)
                        pair(x,y,last[2],m)
                    else:
                        vox[x,last[1],last[2]]=vox[x,y,last[2]]=m
                last = x,y,z
                for u in range(-r,r+1):
                    for v in range(-r,r+1):
                        d = min(r,2*r-abs(u)-abs(v))
                        for j in range(-d,d+1):
                            if mirror:
                                pair(x+u,y+v,z+j,m)
                            elif y+v>=82:
                                vox[x+u,y+v,z+j]=m

    # Each batlike wing has four sails cut into deep concave scallops.
    # Piecewise edges keep deliberate negative space under the wrists.
    upper = [(12,116),(26,131),(40,149),(49,152),(63,145),(70,137),(73,129)]
    lower = [(12,103),(22,108),(27,113),(31,111),(36,97),(39,112),(44,119),
             (49,116),(55,102),(56,118),(60,126),(64,125),(69,115),(70,128),(73,129)]

    def height(points,x):
        for (u,h),(v,k) in zip(points,points[1:]):
            if u<=x<=v:
                return round(h+(k-h)*(x-u)/(v-u))

    for x in range(12,74):
        high,low = height(upper,x),height(lower,x)
        for y in range(low,high+1):
            z=991+round((high-y)*.27)+abs(x-44)//5
            m = shadow if y<=low+1 else red if y>high-6 else hide
            for j in range(3):
                pair(x,y,z+j,m)
    stroke(scale,(11,114,993,5),(25,130,992,4),(40,148,989,3),
           (49,151,990,2),(63,145,993,2),(70,137,995,1),(73,129,996,0))
    stroke(red,(14,119,988,2),(27,134,988,2),(41,149,986,1),(49,152,988,1))
    stroke(ivory,(42,148,987,2),(42,154,986,1),(46,158,985,0))
    for x,y,z in [(36,97,1002),(55,102,1004),(69,115,1001)]:
        stroke(scale,(45,149,989,2),((x+45)//2,(y+149)//2+5,992,1),(x,y,z,0))
        stroke(red,(45,149,987,1),((x+45)//2,(y+149)//2+5,991,0),(x,y,z-1,0))

    # Hindquarters and swept tail, tucked behind the front talons.
    stroke(shadow,(0,93,998,11),(0,113,993,11))
    stroke(scale,(1,95,998,6),(-19,89,1003,5),(-37,86,1002,4),
           (-53,88,997,3),(-61,97,989,2),(-60,109,980,1),mirror=False)
    stroke(ivory,(-60,109,980,1),(-56,114,977,0),mirror=False)
    for i in range(5):
        stroke(red,(-22-i*6,88,1001,1),(-26-i*6,95+i,998,0),mirror=False)
    stroke(scale,(10,99,997,7),(17,95,993,6),(20,85,986,4))
    stroke(hide,(0,91,990,9),(0,111,987,9),(0,126,983,8))
    for j in range(7):
        y=88+4*j
        stroke(belly,(0,y,980-j//2,1),(7,y+3,982-j//2,1))
        stroke(gold,(0,y-1,979-j//2,0),(7,y+2,981-j//2,0))
    # Shoulder plates, wrists and hooked claws around the cliff edge.
    stroke(scale,(9,110,990,7),(21,113,987,6),(29,105,984,5),
           (32,91,978,4),(30,86,973,4))
    for i in range(4):
        x,y,z=14+i*4,115-i*3,982-i*2
        stroke(red,(x,y,z,3),(x+6,y+2,z+1,1),(x+10,y+7,z+3,0))
        stroke(shadow,(x,y-3,z-1,1),(x+5,y-1,z,0))
    for j in range(3):
        stroke(red,(28,92+j*3,975+j,1),(35,94+j*3,979+j,1))
    for x in (24,29,34):
        stroke(scale,(x,87,974,2),(x,86,969,2))
        stroke(ivory,(x,86,967,1),(x+1,84,965,1),(x+1,82,964,0))
    stroke(ivory,(26,90,972,1),(22,89,969,1),(20,86,968,0))

    # Crown of paired antlers, temporal spurs and layered cheek plates.
    stroke(scale,(0,120,979,10),(0,131,979,9))
    stroke(ivory,(8,132,979,3),(15,138,983,3),(20,148,989,2),
           (19,154,991,1),(16,158,991,0))
    stroke(gold,(10,134,979,3),(12,136,981,3))
    stroke(ivory,(12,128,981,2),(22,133,983,1),(29,141,988,0))
    for i in range(3):
        x,y=10,127-i*6
        stroke(scale,(x,y,978,4),(17,y+1,980,2),(25-i*2,y+6,982,0))
        stroke(red,(x,y+1,974,2),(17,y+2,978,1),(24-i*2,y+6,981,0))
        stroke(ivory,(16,y,979,1),(22-i,y+3,982,0))

    # Open jaws and a bright throat seen through two rows of teeth.
    stroke(obsidian,(0,112,974,6),(0,106,974,5))
    stroke(flame,(0,107,969,3),(0,113,969,3))
    stroke(eye,(0,109,966,1),(0,111,966,1))
    stroke(scale,(10,118,977,3),(9,108,974,2),(6,102,969,2),(0,101,966,3))
    stroke(red,(0,100,963,1),(7,102,966,1))
    for x in (1,4,7):
        y=101+x//3
        stroke(tooth,(x,y+2,965,1),(x,y+5,965,0))
        stroke(ivory,(x,115,965,1),(x,111-(2 if x==7 else 0),965,0))
    stroke(red,(0,126,974,5),(0,118,968,5),(5,117,968,3))
    stroke(shadow,(2,120,963,1),(5,121,964,1))
    stroke(gold,(0,121,963,0),(0,119,961,0),(0,116,962,0))
    stroke(scale,(0,116,963,1),(7,116,966,1))
    stroke(shadow,(5,126,970,3),(12,129,973,3))
    stroke(red,(2,130,969,2),(11,134,971,2),(17,136,975,0))
    for x in range(4,13):
        y=125+(x-4)//2
        for v in range(-1,2):
            for z in range(966,974):
                pair(x,y+v,z,obsidian if x==8 else eye if v==0 else flame)
    stroke(gold,(2,132,967,0),(11,136,969,0),(17,137,975,0))
    stroke(red,(0,128,969,2),(0,138,973,3),(0,148,981,0))
    stroke(gold,(0,128,966,0),(0,138,969,1),(0,147,980,0))
    for pos,m in vox.items():
        put(*pos,m)

