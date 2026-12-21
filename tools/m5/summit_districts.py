"""Spires of Ignar and gardens of Solis. Populate negative space between mandatory paths."""
import math,random
import numpy as np
from sylvan_world import Y,O,N

def decorate(d,v,put,key,g,keep,route,sites,mass):
    import summit_relics
    sky=d['floor']==7
    if sky:import sky_quarter as kit
    else:import draco_quarter as kit
    b=d['city'][1]-1
    rng=random.Random(711 if sky else 611)
    ash,trim,gem,accent,flag=(('quartz_block','gold_block','sea_lantern','lapis_block','light_blue_concrete') if sky else ('polished_blackstone_bricks','waxed_cut_copper','shroomlight','red_nether_bricks','red_wool'))
    z,x=np.ogrid[-O:O,-O:O]
    reserved=(keep!=0)|(route<5)
    for a in d['grades']:
        reserved|=(x-a['x'])**2+(z-a['z'])**2<105**2
    for a,c in sites.values():reserved|=(x-a)**2+(z-c)**2<29**2
    for q in d['zones']:
        a,c=q['center'];reserved|=(x-a)**2+(z-c)**2<46**2
    reserved|=(abs(x)<80)&(z>930)
    reserved|=(abs(x)<13)&(z>-125)&(z<100)
    if sky:reserved|=(x<-126)&(x>-235)&(z>-85)&(z<-19)
    else:reserved|=(x>108)&(x<227)&(z>-90)&(z<-37)
    reserved|=(abs(x+24)<5)&(abs(z-12)<6)
    def rect(a,c,r):return (slice(c+O-r,c+O+r+1),slice(a+O-r,a+O+r+1))
    def available(a,c,r):
        s=rect(a,c,r)
        return not reserved[s].any() and np.all(g[s]==b) and not v[b+1-Y:,s[0],s[1]].any()
    # 2 to 5 distinct groupings beyond each spawning annulus; keep the line of sight to the monument.
    groups=[]
    for q in d['zones']:
        a,c=q['center'];n=q['zone'];i,j=sites[n]
        start=math.atan2(j-c,i-a)
        count=0
        for dist,t in [(r,t) for r in (62,74,56) for t in (2,-3,5,-6,8,1,-1,3,-2,4,-4,-5,6,7,-7)]:
            theta=start+math.pi*t/8
            u,w=a+round(dist*math.cos(theta)),c+round(dist*math.sin(theta))
            if not available(u,w,7):continue
            summit_relics.build(put,u,w,round(math.atan2(u-a,c-w)*2/math.pi)%4,d['floor'],n)
            groups.append((u,w,n));reserved[rect(u,w,9)]=True
            count+=1
            if count==5:break
    # Court quarters. Every street entrance faces a clear approach.
    lots=[]
    choices=[(i,j) for i in range(-150,151,2) for j in range(-132,127,2) if i*i+j*j>39**2]
    rng.shuffle(choices)
    choices.sort(key=lambda p:abs(math.hypot(*p)-59))
    for a,c in choices:
        if not available(a,c,11):continue
        options=[]
        for turn,(dx,dz) in enumerate(((0,1),(-1,0),(0,-1),(1,0))):
            for t in range(10,31):
                j,i=c+O+t*dz,a+O+t*dx
                if g[j,i]!=b or v[b+1-Y:b+5-Y,j,i].any():break
                if route[j,i]<4 or (i-O)**2+(j-O)**2<28**2:
                    options.append((t,turn,dx,dz));break
        if not options:continue
        t,turn,dx,dz=min(options)
        variant=len(lots)%4
        kit.build(put,a,c,turn,variant)
        for k in range(11,t+1):
            for w in range(-1,2):
                u=a+k*dx+w*dz;h=c+k*dz-w*dx
                if g[h+O,u+O]==b:
                    put(u,b,h,'polished_andesite' if sky else 'cracked_deepslate_tiles')
                    reserved[h+O,u+O]=True
        lots.append((a,c,turn,variant));reserved[rect(a,c,12)]=True
    # Pairs of pennants, raised plinths and open arcades. Openings are never filled below their spring line.
    pillars=[]
    for i in range(-110,111,7):
        for j in range(-114,121,7):
            if not 26<math.hypot(i,j)<122 or not available(i,j,2):continue
            if route[j+O,i+O]>13 or any((i-a)**2+(j-c)**2<14**2 for a,c in pillars):continue
            pillars.append((i,j));reserved[rect(i,j,2)]=True
            ht=rng.choice([10,14,18])
            for h in range(1,ht+1):
                r=int(h<4 or h>=ht-2)
                for u in range(-r,r+1):
                    for w in range(-r,r+1):
                        if abs(u)+abs(w)<2:put(i+u,b+h,j+w,trim if h in (2,ht-2,ht) else ash)
            for k in range(1,5):put(i,b+ht+k,j,gem if k==4 else trim)
            for u in range(-2,3):
                put(i+u,b+ht-1,j+1,trim)
                for k in range(2,8-abs(u)):
                    put(i+u,b+ht-k,j+1,trim if abs(u)==2 or k==5-abs(u) else flag if u else accent)
    # Distinct ground patterns: frosted cracks, clinker and ash on the ridge. Petal beds and pools on islands.
    for q in d['zones']:
        a,c=q['center'];n=q['zone']
        mats=(('quartz_block','polished_andesite'),('moss_block','grass_block'),('calcite','stone_bricks'),('polished_andesite','quartz_block'),('chiseled_stone_bricks','smooth_stone'),('obsidian','polished_blackstone_bricks')) if sky else (('blackstone','cracked_deepslate_tiles'),('coarse_dirt','gravel'),('polished_andesite','calcite'),('chiseled_deepslate','blackstone'),('netherrack','deepslate_tiles'),('stone_bricks','andesite'))
        for i in range(-57,58):
            for j in range(-57,58):
                r=math.hypot(i,j);u,w=a+i,c+j
                if r>57 or route[w+O,u+O]<4 or v[b+1-Y,w+O,u+O]:continue
                k=math.sin(i/5+j/9)+math.cos(j/4-i/13)+math.sin((i-j)*.73)*.38
                if k>.45:put(u,b,w,mats[n-1][int(k>1.4)])
                if abs(r-39-5*math.cos((n+3)*math.atan2(j,i)))<.7:
                    put(u,b,w,'gold_block' if sky else 'gilded_blackstone')
    # Richly branched flowering trees and dark red stone ribs.
    nature=[]
    for _ in range(52000):
        a,c=rng.randint(-820,820),rng.randint(-843,970)
        if reserved[c+O,a+O] or route[c+O,a+O]>44:continue
        r=6 if sky else 3
        s=rect(a,c,r)
        if reserved[s].any():continue
        h=int(g[c+O,a+O])
        if h<74 or h>140 or (sky and not mass[s].all()):continue
        if v[h+1-Y:,c+O,a+O].any():continue
        nature.append((a,c));reserved[rect(a,c,r+2)]=True
        if sky:
            tall=rng.randrange(6,12)
            for k in range(1,tall):put(a,b+k,c,'cherry_log')
            for side in range(5):
                theta=side*math.tau/5
                for k in range(4):
                    u,w=a+round(k*math.cos(theta)),c+round(k*math.sin(theta))
                    put(u,b+tall-3+k,w,'cherry_log')
                for di in range(-3,4):
                    for dj in range(-3,4):
                        if di*di+dj*dj>8:continue
                        for k in range(-1,3):
                            if di*di+dj*dj+2*k*k<=rng.randrange(7,13) and not v[b+tall+k-Y,w+dj+O,u+di+O]:
                                put(u+di,b+tall+k,w+dj,'pink_wool' if k<1 else 'white_wool')
                put(u,b+tall-2,w,gem)
        else:
            frozen=a<-120 and c<10
            height=rng.randint(5,16)
            for k in range(4):
                u,w=a+rng.randint(-2,2),c+rng.randint(-2,2)
                top=h+height//(1+k)
                for l in range(int(g[w+O,u+O])+1,top+1):
                    put(u,l,w,('blue_ice' if frozen else 'polished_basalt') if l<top-1 else ('snow_block' if frozen else accent))
                if k==0:put(u,top,w,'sea_lantern' if frozen else 'shroomlight')
    # Satellite islets between the paths. The void remains open under the bridges.
    islands=[]
    if sky:
        for _ in range(5200):
            a,c=rng.randint(-990,990),rng.randint(-1010,1040)
            r=rng.randint(5,14)
            s=rect(a,c,r+6)
            if route[c+O,a+O]>47 or mass[s].any() or reserved[s].any():continue
            h=rng.randint(86,124)
            islands.append((a,c,h));reserved[rect(a,c,r+11)]=True
            for i in range(-r,r+1):
                for j in range(-r,r+1):
                    q=math.hypot(i,j)+math.sin(i*.72+j*.64)
                    if q>r:continue
                    top=h+int((r-q)*.23)
                    bot=h-2-int((r-q)*1.6)
                    for k in range(bot,top+1):
                        put(a+i,k,c+j,'moss_block' if k==top else 'calcite' if k>bot+2 else 'waxed_oxidized_cut_copper')
            for k in range(5):
                put(a,h-2-int(r*1.6)-k,c,'sea_lantern' if k==4 else 'gold_block')
            for k in range(1,r+4):
                for i in range(-2,3):
                    for j in range(-2,3):
                        if abs(i)+abs(j)<=min(2,(r+3-k)//3):
                            put(a+i,h+int(r*.23)+k,c+j,'sea_lantern' if k==r+3 else 'amethyst_block' if k>r-1 else 'quartz_pillar')
    return dict(islands=islands,lots=lots,groups=groups,pillars=pillars,nature=len(nature))
