"""Stair landings from the river. Stronghold backdrop and ribbed warning rails."""
from math import hypot
import numpy as np

def crossing(v,ids,deck,keep,put,offset):
    # Feet level 66. Each stair falls one block and spans three.
    core=v[:,offset-1050:offset+923,offset-192:offset+193]
    ok=(core[6]==ids['water'])&~np.any(core[7:27],axis=0)
    above=(core[23]!=0)&~np.any(core[24:28],axis=0)
    landings=[]
    for dx,dz in [(1,0),(-1,0),(0,1),(0,-1)]:
        possible=above.copy()
        for t in (-1,0,1):
            possible &= np.roll(above,(-t*dx,t*dz),(0,1))
            for k in range(1,18):
                possible &= np.roll(ok,(-dz*k-t*dx,-dx*k+t*dz),(0,1))
        for j,i in sorted(np.argwhere(possible),key=lambda p:abs(p[0]-1109)+abs(p[1]-206)):
            x=int(i)-192;z=int(j)-1050
            if abs(z)>970 or abs(x)>152:continue
            if any(hypot(x-a,z-b)<47 for a,b,_,_ in landings):continue
            if not any(deck[offset+z+u,offset+x+w] for u in range(-3,4) for w in range(-3,4)):continue
            if any(v[7:27,offset+z+dz*k+t*dx,offset+x+dx*k-t*dz].any() for k in range(1,18) for t in range(-1,2)):continue
            for k in range(1,18):
                for t in (-1,0,1):
                    a=x+dx*k-t*dz;b=z+dz*k+t*dx;h=65-k
                    put(a,h,b,'spruce_planks' if t==0 else 'ochre_froglight' if k%5==1 else 'dark_oak_planks')
                    for lower in range(44 if t and k%6==1 else h-1,h):put(a,lower,b,'dark_oak_wood')
            landings.append((x,z,dx,dz))
    print('exits',landings,flush=True)
    return landings

def shrine(put):
    # Tribal war drum hung between a pair of enormous ivory hooks.
    for s in (-1,1):
        for h in range(66,113):
            x=round(9+min(7,(h-66)*.4)-max(0,h-96)*.64)
            r=3 if h<88 else 2 if h<107 else 1
            for i in range(-r,r+1):
                for j in range(-r,r+1):
                    if i*i+j*j<=r*r+1:put((x+i)*s,h,-59+j,'bone_block' if h>82 else 'red_wool' if h%7==1 else 'dark_oak_wood')
        for i in range(17):
            for h in range(95,98):put(i*s,h,-59,'dark_oak_wood')
            put(i*s,97,-58,'waxed_exposed_cut_copper')
        for x in (5,12):
            for h in range(72,96):put(s*x,h,-56,'red_wool' if (h+x)%11 else 'yellow_terracotta')
    for x in range(-12,13):
        for j in range(-12,13):
            r=hypot(x,j)
            if r>12.3:continue
            for z in range(-61,-55):
                m='red_terracotta' if z<-56 else 'yellow_terracotta'
                if r>=10:m='dark_oak_wood' if r>11 else 'waxed_exposed_cut_copper'
                elif abs(abs(x)+abs(j)-8)<1:m='red_wool'
                elif abs(x)+abs(j)<5:m='shroomlight' if abs(x)+abs(j)>2 else 'ochre_froglight'
                put(x,86+j,z,m)
