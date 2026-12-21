"""Small Drakari guild buildings. Y79 is flush with the street."""
from math import hypot


def build(put,x,z,turn,variant):
    dark = "polished_blackstone_bricks"
    ash = "deepslate_bricks"
    slate = "deepslate_tiles"
    wood = "dark_oak_wood"
    boards = "spruce_planks"
    red = "red_nether_bricks"
    cloth = "red_wool"
    bronze = "waxed_exposed_cut_copper"
    copper = "waxed_cut_copper"
    brass = "gold_block"
    ivory = "calcite"
    steel = "iron_block"
    heat = "shroomlight"
    light = "ochre_froglight"
    blocks = {}

    def box(m,a,b,h,j,c,d):
        for u in range(a,b+1):
            for v in range(c,d+1):
                for y in range(h,j+1):
                    blocks[u,y,v]=m

    def pin(m,u,y,v):
        blocks[u,y,v]=m

    def horn(u,h,v,s):
        for i in range(6):
            a=u+s*min(i,3)
            box(ivory,a,a,h+i,h+i+1,v,v)
            if i<2:
                box(ivory,a,a,h+i,h+i,v-1,v+1)
        pin(brass,u,h,v)

    def pendant(u,h,v,length):
        box(bronze,u,u,h-length,h,v,v)
        pin(light,u,h-length-1,v)
        pin(brass,u,h-length-2,v)

    def pagoda(r,h,tiers):
        for i in range(tiers):
            d=r-i
            for a in range(-d,d+1):
                for b in range(-d,d+1):
                    if max(abs(a),abs(b))<d-1:
                        continue
                    lift=max(0,min(abs(a),abs(b))-d+2)
                    for dy in range(3):
                        pin(bronze if dy==0 and i%3==0 else
                            dark if dy==0 else red,a,h+2*i+lift+dy,b)
        box(blackcap,-1,1,h+2*tiers,h+2*tiers+2,-1,1)
        box(brass,0,0,h+2*tiers+3,h+2*tiers+5,0,0)
        pin(light,0,h+2*tiers+4,0)

    def gable(h):
        for a in range(-9,10):
            level=h+9-abs(a)
            box(red,a,a,level,level+1,-9,9)
            for s in (-1,1):
                box(bronze,a,a,level,level+1,s*9,s*9)
                box(wood,a,a,h,level-1,s*7,s*7)
                if abs(a)<4:
                    box("orange_stained_glass",a,a,h+1,level-2,s*7,s*7)
                if a%3==0:
                    box(wood,a,a,h,level-1,s*8,s*8)
            if abs(a)%3==0:
                box(dark,a,a,level+2,level+2,-9,9)
        for s in (-1,1):
            horn(0,h+10,s*9,s)
            for a in (-7,7):
                horn(a,h+3,s*8,a//7)

    def sign(h,symbol):
        box(dark,-2,2,h,h+4,8,8)
        for dy,row in enumerate(symbol[::-1]):
            for dx,ch in enumerate(row):
                if ch!=' ':
                    pin(light if ch=='*' else brass,dx-2,h+dy,9)

    blackcap = (slate,wood,bronze,dark)[variant]
    width = 5 if variant==3 else 7
    wall = (ash,boards,dark,ash)[variant]
    height = (9,16,13,31)[variant]
    box(dark,-width-1,width+1,0,0,-width-1,width+1)
    box(boards if variant==1 else slate,-width+1,width-1,0,0,-width+1,width-1)
    box(red,-1,1,0,0,-1,10)
    for s in (-1,1):
        box(bronze,s*2,s*2,0,0,0,10)
        box(wall,s*width,s*width,1,height,-width,width)
        box(wall,-width,width,1,height,s*width,s*width)
        for t in (-1,1):
            a,b=s*width,t*width
            box(wood,a,a,1,height,b,b)
            for j in range(1,height,7):
                box(dark,a-1,a+1,j,j+1,b-1,b+1)
                box(bronze,a-1,a+1,j+2,j+2,b-1,b+1)
        for j in range(3,height-2,7):
            for i in (-2,0,2):
                box("orange_stained_glass",s*width,s*width,j,j+2,i,i)
                box("yellow_stained_glass",i,i,j,j+2,-width,-width)
                if i:
                    pin(heat,s*width,j-1,i)
            if width==7:
                box("orange_stained_glass",s*5,s*5,j,j+2,width,width)
                pin(heat,s*5,j-1,width)
    # Recessed porch with a clear five-wide threshold, projecting guild sigil and lanterns.
    for a in range(-2,3):
        for h in range(1,7-abs(a)):
            blocks.pop((a,h,width),None)
        box(bronze,a,a,7-abs(a),7-abs(a),width,9)
        box(red,a,a,8-abs(a),8-abs(a),width,9)
    for s in (-1,1):
        box(wood,s*3,s*3,1,6,width,9)
        box(brass,s*3,s*3,2,2,9,9)
        box(wood,s*4,s*4,6,6,width,9)
        pendant(s*4,6,9,1)

    if variant==0:
        # Open forge bays, twin capped chimneys and a recessed radiant hearth.
        gable(9)
        sign(7,[" ### ","##*##","  #  ","  #  ","  #  "])
        for s in (-1,1):
            for u in (4,5,6):
                for h in range(2,7):
                    blocks.pop((s*u,h,7),None)
            a=5*s
            box(dark,a-1,a+1,1,23,-6,-4)
            for j in (5,15,20,23):
                box(bronze,a-2,a+2,j,j,-7,-3)
            box(heat,a-1,a+1,24,25,-6,-4)
            box(slate,a-2,a+2,26,26,-7,-3)
            horn(a,27,-5,s)
            box(ash,a-1,a+1,1,1,1,4)
            box(wood,a,a,2,2,2,2)
            box(steel,a-1,a+1,3,3,2,2)
            pendant(s*4,13,0,6)
        box(dark,-3,3,1,7,-6,-4)
        box(heat,-2,2,2,5,-3,-3)
        box(light,-1,1,2,3,-2,-2)
        box(bronze,-3,3,6,6,-3,-2)
        box(ash,-3,3,1,1,-3,-1)
        for i in (-2,0,2):
            pin(steel,i,2,-1)
        box("smithing_table",4,5,2,2,4,4)

    elif variant==1:
        # A gallery inn. The right stair reaches a furnished sleeping loft.
        gable(16)
        sign(7,["# * #","#   #"," ### ","  #  "," ### "])
        box(boards,-6,6,8,8,-6,6)
        for i in range(8):
            for a in (4,5):
                if i>=4:
                    blocks.pop((a,8,4-i),None)
                box(wood,a,a,1,i+1,4-i,4-i)
        box(wood,3,3,9,9,-3,5)
        box(wood,-5,1,1,2,-3,-3)
        box("bookshelf",-5,1,1,4,-6,-6)
        for i in (-4,-2,0):
            pin(light,i,3,-3)
            pin(boards,i,1,-1)
        for a in (-4,2):
            box(wood,a,a,1,1,2,2)
            box(boards,a-1,a+1,2,2,2,2)
            for b in (0,4):
                pin(boards,a,1,b)
            pendant(a,7,2,1)
        for a in (-5,-2,1):
            box(wood,a,a+1,9,9,-5,-2)
            box(cloth,a,a+1,10,10,-4,-2)
            box("white_wool",a,a+1,10,10,-5,-5)
            box(wood,a,a,9,13,-6,-6)
            pin(light,a,12,-5)
        box(cloth,-4,2,9,9,1,3)
        for a in (-4,4):
            pendant(a,21,1,6)

    elif variant==2:
        # Five differently coloured eggs on warm nests beneath a vaulted roof.
        pagoda(9,12,9)
        sign(7,["  #  "," #*# ","# * #","#   #"," ### "])
        nests=[(-4,3,"cyan_concrete"),(4,3,"green_terracotta"),
               (-4,-3,"purple_concrete"),(4,-3,"blue_concrete"),(0,-4,red)]
        for a,b,m in nests:
            for j,r in enumerate((2,2,1,1,1,0)):
                for u in range(-r,r+1):
                    for v in range(-r,r+1):
                        if hypot(u,v)>r+.45:
                            continue
                        mat=(bronze if j==0 else heat if j==1 else
                             brass if j==3 and (u+v)%3==0 else m)
                        pin(mat,a+u,j+1,b+v)
            pendant(a,21 if a==0 else 20,b,9)
        for s in (-1,1):
            for t in (-1,1):
                horn(7*s,16,7*t,s)
        box(brass,0,0,16,28,0,0)
        pendant(0,16,0,5)

    else:
        # A four-sided staircase rises to a walkable sentry balcony.
        pagoda(7,41,7)
        sign(7,["  *  "," #*# ","# * #"," #*# ","  *  "])
        box(wood,-2,2,1,32,-2,2)
        route=([(i,3) for i in range(3,-4,-1)]+[(-3,i) for i in range(2,-4,-1)]
               +[(i,-3) for i in range(-2,4)]+[(3,i) for i in range(-2,3)])
        for i in range(32):
            a,b=route[i%24]
            box(boards,a,a,i,i+1,b,b)
        box(ash,-7,7,32,32,-7,7)
        for i in range(28,31):
            a,b=route[i%24]
            blocks.pop((a,32,b),None)
        for s in (-1,1):
            box(red,-7,7,33,33,s*7,s*7)
            box(red,s*7,s*7,33,33,-7,7)
            box(bronze,-6,6,31,31,s*6,s*6)
            for t in (-1,1):
                box(wood,s*5,s*5,32,41,t*5,t*5)
                box(bronze,s*5,s*5,34,34,t*5,t*5)
                horn(s*6,44,t*6,s)
                pendant(s*5,40,t*4,2)
        box(bronze,-1,1,33,34,-1,1)
        box(heat,-1,1,35,37,-1,1)
        box(brass,0,0,38,55,0,0)
        for j in (4,12,20,28):
            pin(light,0,j,2)
            pin(light,0,j,-2)

    for (a,h,b),m in blocks.items():
        for _ in range(turn):
            a,b=-b,a
        put(x+a,79+h,z+b,m)


