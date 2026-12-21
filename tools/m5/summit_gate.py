"""A stone jaw above the wyrm road, and a split halo at the celestial landing."""
import math

def build(put,sky):
    base=107 if sky else 79
    gold='gold_block' if sky else 'waxed_cut_copper'
    dark='lapis_block' if sky else 'polished_blackstone_bricks'
    body='quartz_block' if sky else 'deepslate_bricks'
    gem='sea_lantern' if sky else 'shroomlight'
    trim='light_blue_stained_glass' if sky else 'red_concrete'
    def block(i,h,j,m):
        assert h<=51 or not sky
        if sky and i<0 and h<=11:return
        put(i,h+base,84+j,m)
    for s in (-1,1):
        for h in range(1,48):
            w=5 if h<5 else 4 if h<=32 else max(0,4-(h-32)//3)
            for x in range(-w,w+1):
                for z in range(-w,w+1):
                    if abs(x)+abs(z)>w*1.55:continue
                    m=body if abs(x)!=2 else dark
                    if h in (1,5,6,24,31,35,43):m=gold
                    elif x==0 and 9<h<22:m=gem if h%4 else trim
                    elif h>=44:m=gem
                    block(s*(19+x),h,z,m)
        for t in range(16):
            h=19+round(10*(t/15)**1.7)
            for k in range(-3,4):
                for j in range(5):block(s*(15-t),h+j,k,gold if j in (0,4) else dark)
        if sky:
            for w in range(4):
                for t in range(10):
                    for dx in range(3):
                        for z in range(-1,2):block(s*(21+t+dx+w*2),19+w*3+t,z,gold if dx==2 else body)
        else:
            for t in range(21):
                for x in range(-2,3):
                    for z in range(-2,3):
                        if (x*x+z*z)<max(1,(21-t)*.42):block(s*(11+t//3),38+t,z,'bone_block' if t>8 else dark)
            for t in range(5):
                for h in range(3+t%2*2):block(s*(3+t*3),23+(4-t)**2//2-h,-3,'bone_block')
    for i in range(-15,16):
        for h in range(25,51):
            r=math.hypot(i,h-37)
            if sky:
                if abs(r-11)<1.3:
                    for k in range(-1,2):block(i,h,k,gold if k==-1 else body)
                if abs(i)+abs(h-37)<6 or (i==0 or h==37) and r<11:
                    block(i,h,0,gem if r<4 else gold)
            elif abs(i)<14-abs(h-38)*.85:
                for k in range(-3,4):
                    m=dark if h%6<2 else body
                    if abs(h-37-abs(i)*.6)<2 and 4<=abs(i)<10:m=gem
                    if abs(i)+abs(h-41)<4:m=trim
                    block(i,h,k,m)
    if not sky:
        for j in range(4,14):
            for i in range(-6,7):
                for h in range(29,37):
                    if abs(i)+abs(h-33)*.7>7:continue
                    block(i,h,-j,dark if h<=31 or j>11 and abs(i)==3 else body)
        for s in (-1,1):
            for t in range(5):block(4*s,29-t,-12,'bone_block')
    if sky:
        # Straddle the diagonal west road on a split arch.
        for h in range(1,13):
            for x in range(-37,-10):
                for j in range(-2,3):
                    if abs(x+13)<=2 or abs(x+34)<=2 or h>=12-abs(x+23)//2:
                        put(x,h+base,j+84,gold if h in (1,7,11) else body)
    for x in (-19,19):block(x,47,0,gem)
