"""Separate the V5 surcoat at the belt and rebake the mantle above the stride."""
import numpy as np

def tailor(torso,legs,split=False):
    # Units relative to center of torso: 4.5 voxels per model pixel.
    # Right leg center is at -1.9. The client mirrors its UV for the other leg.
    half=torso[43:50,:40,23:32].copy()
    assert half[...,3].any()
    torso[43:50,:40,23:41]=0
    # The tabard occupies the inner front of each cuisse. Retain the center seam.
    for y in range(72,116):
        sy=int(64+((y+.5-64)/8-12)*4.5)
        for x in range(31,47):
            sx=int(32+((x+.5-32)/8-1.9)*4.5)
            for z in range(56,64):
                sz=int(32+(z+.5-32)*4.5/8)
                rgba=half[sz-43,sy,sx-23]
                if rgba[3] and not legs[z,y,x,3]:
                    legs[z,y,x]=rgba
    # Keep the back crest as one piece. Sample full source hem and preserve neckline.
    back=torso[:19,:76].copy()
    torso[:19,:76]=0
    if split:
        riding(back,torso,legs)
        return
    for y in range(30,76):
        src=int(round(np.interp(y,[30,34,36,75],[5,11,26,75])))
        torso[:19,y]=back[:,src]

def riding(back,torso,legs):
    # One crest above two mirrored riding panels. Keep the V5 gold hem.
    for y in range(47,76):
        src=int(round(np.interp(y,[47,49,51,75],[6,11,26,75])))
        for x in range(64):
            u=round(32+(x-32)*np.interp(y,[44,48,75],[1.45,1.3,1]))
            if not 0<=u<64:continue
            col=back[:,src,u]
            hit=np.flatnonzero(col[:,3])
            if hit.size:
                near=round(np.interp(y,[47,58,75],[13,15,16]))
                torso[near:near+3,y,x]=col[hit[np.minimum(np.arange(3),hit.size-1)]]
    for y in range(49,120):
        t=(y-49)/72
        sy=int(round(np.interp(y,[49,55,121],[5,12,26])))
        for x in range(int(3+6*t),45):
            sx=int(np.interp(x,[int(3+6*t),44],[3,31]))
            if x>=43 and sy>=12:
                # Carry the outside binding around the inner edge of each half.
                row=back[:,sy,:18]
                gold=np.flatnonzero(((row[:,:,0]>150)&(row[:,:,3]>0)).any(axis=0))
                if gold.size:sx=int(gold[0])
            column=back[:,sy,sx]
            occupied=np.flatnonzero(column[:,3])
            if len(occupied)==0:continue
            z=int(1+7*t+max(0,(y-112)*.9))
            for k in range(3):
                if not legs[z+k,y,x,3]:
                    legs[z+k,y,x]=column[occupied[min(len(occupied)-1,k)]]

def vented(legs,base):
    """Short split rear hem. Resample the original binding. Keep hip anchors."""
    old=legs.copy()
    legs[:32,:104]=base[:32,:104]
    for x in range(3,45):
        stop=int(np.interp(x,[3,10,24,33,44],[77,70,65,70,82]))
        for y in range(stop,104):
            sy=round(np.interp(y,[stop,stop+6,103],[49,55,103]))
            occupied=np.flatnonzero((old[:32,sy,x,3]>0)&(base[:32,sy,x,3]==0))
            if not occupied.size:continue
            z=round(np.interp(y,[stop,103],[3,6]))
            for k in range(3):
                if not legs[z+k,y,x,3]:
                    legs[z+k,y,x]=old[occupied[min(k,len(occupied)-1)],sy,x]
