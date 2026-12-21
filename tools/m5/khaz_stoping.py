"""Khazrund: a worked seam visible before reaching the headframe."""
import math,random

def carve(v,put,protected,key):
    rng=random.Random(378)
    def rock(x,h,z):
        seam=h-69-3*math.sin(z*.21+x*.23)-math.cos(x*.78+h*.15)
        band=round(h+.25*x+math.cos(z*.32)*2)%15
        base='deepslate' if band<4 else 'andesite' if band<8 else 'tuff' if band<12 else 'stone'
        if abs(seam)<1.8 and rng.random()<.77:
            return rng.choice(('copper_ore','waxed_cut_copper','copper_ore','raw_copper_block') if x<5 else ('iron_ore','raw_iron_block','iron_ore'))
        if abs(seam-6)<1.7 and rng.random()<.7:return 'coal_ore'
        return base
    # Broken stone ribs leave the cross streets and both service entrances open.
    for z in range(-130,-14):
        if min(abs(z-j) for j in [-36,-57,-70])<=3:continue
        for x in range(-9,20):
            r=abs(x-5)
            edge=abs(z+24)
            if z>-24 and edge>r*.62:continue
            top=(91 if z<-72 else 86)+round(1.6*math.sin(z*.4+x*.31))-max(0,edge-3)*int(z>-24)
            for h in range(62,top+1):
                if protected(x,z) and h<76:continue
                if v[h-42,z+1250,x+1250] and h<79:continue
                lip=round(1.25*math.sin(.47*z+h*.3)+.8*math.cos(h*.6+x*.5))
                if r<max(8,11+lip-max(0,65-h)) and h<79+lip-max(0,r-5):continue
                if r<8 and h<75:continue
                if z<-76 and h>82:continue
                put(x,h,z,rock(x,h,z))
    # Timber props and spoil spilling out of cut pockets, kept off the central gangway.
    for z in (-21,-31,-45,-62,-77,-89,-100,-112,-122):
        for side in [-1,1]:
            x=5+8*side
            if protected(x,z):continue
            for h in range(62,76):
                put(x,h,z,'polished_blackstone_bricks' if h in (62,69,74) else 'spruce_log')
            for n in range(4):
                for h in range(73+n,78):
                    put(x-side*n,h,z,'dark_oak_wood')
            for h in range(71,76):put(x-side*3,h,z,'chain')
            put(x-side*3,70,z,'ochre_froglight')
            for n in range(25):
                q=x+side*rng.randint(-1,3);j=z+rng.randint(1,4)
                if protected(q,j):continue
                for h in range(62,63+rng.randrange(3)):
                    put(q,h,j,rng.choice(['tuff','andesite','coal_ore','raw_iron_block' if side>0 else 'raw_copper_block']))
    # Stepped ore bench and a deep V-shaped fresh cut below the roof.
    for x in range(-6,18):
        for h in range(62,80):
            d=abs(x-5)
            depth=round(3*math.sin(x*.42+h*.37)+1.4*math.sin(x*.84-h*.58))+max(0,d-6)+max(0,66-h)
            for z in range(-139,min(-126,-134+depth)):
                if h<68 and -1<=x<=11 and z>=-134:continue
                if h<74 and protected(x,z) or h==62 and x in (1,9) and z>=-134:continue
                seam=abs(h-69+abs(x-4)*.58-1.4*math.sin(x*.8))
                m=rock(x,h,z)
                if seam<=1.8 and rng.random()<.8:m=rng.choice(['gold_ore','raw_gold_block','gold_ore','shroomlight'])
                put(x,h,z,m)
