"""Compare rear cloth voxel centers with each moving leg, in model pixels."""
import sys
import numpy as np, zipfile, io
from PIL import Image
from pathlib import Path
from cloth import tailor
lab=Path(__file__).resolve().parents[3]/'.runtime_sandbox/m35_armature'
with zipfile.ZipFile(lab/'V5-wear-local.zip') as z:
    a,b=[np.array(Image.open(io.BytesIO(z.read(k)))) for k in sorted(z.namelist()) if '/textures/entity/equipment/' in k]
body=a[:1024,2048:].reshape(4,64,128,64,4).copy()
legs=b[:512,1024:].reshape(64,128,64,4).copy()
poses={}
sweep='--sweep' in sys.argv
for line in (lab/('split/sweep.tsv' if sweep else 'integration/poses.tsv')).read_text().splitlines():
    i,layer,bone,*v=line.split()
    if layer=='outer':poses[int(i),bone]=np.array(v,float)
def matrix(p):
    x,y,z=p[3:]
    a,b,c=np.cos([x,y,z])
    d,e,f=np.sin([x,y,z])
    return np.array([[c*b,c*e*d-f*a,c*e*a+f*d],[f*b,f*e*d+c*a,f*e*a-c*d],[-e,b*d,b*a]])
split='--split' in sys.argv
base=legs.copy()
def measure(old,front):
    z,y,x=np.where(body[1,:19,:76 if split else 45,:,3]>0)
    if old:z=z-np.maximum(0,(43-y)*.89).astype(int)
    if front:
        z,y,x=np.where(body[1,43:50,:40,23:41,3]>0)
        x+=23
        z+=43+np.maximum(0,(43-y)*.89).astype(int)
    pts=np.stack([x+.5-32,64-y-.5,32-z-.5],1)/4.5+[0,6,0]
    if front and not old:
        z,y,x=np.where(np.any(legs[32:]!=base[32:],axis=-1))
        z+=32
        pts=np.stack([x+.5-32,112-y-.5,32-z-.5],1)/8
    if split and not front and not old:
        z,y,x=np.where(np.any(legs[:32]!=base[:32],axis=-1))
        tails=np.stack([x+.5-32,112-y-.5,32-z-.5],1)/8
    collisions=[]
    for i in range(144 if sweep else 24):
        torso=poses[i,'body']
        world=pts@matrix(torso).T+torso[:3]
        if front and not old:
            world=np.vstack([pts*[sign,1,1]@matrix(poses[i,name]).T+poses[i,name][:3] for sign,name in [(1,"right_leg"),(-1,"left_leg")]])
        if split and not front and not old:
            world=np.vstack([world]+[tails*[sign,1,1]@matrix(poses[i,name]).T+poses[i,name][:3] for sign,name in [(1,"right_leg"),(-1,"left_leg")]])
        hits=0
        for bone in ['right_leg','left_leg']:
            pivot=poses[i,bone]
            local=(world-pivot[:3])@matrix(pivot)
            if bone=='left_leg':local[:,0]*=-1
            # Occupied native cuboid and actual boot/legging surface, not their empty bounds.
            active=(abs(local[:,0])<2)&(local[:,1]>=0)&(local[:,1]<12)&(abs(local[:,2])<2)
            ix,iy,iz=np.floor(local*[8,-8,-8]+[32,112,32]).astype(int).T
            ok=(ix>=0)&(ix<64)&(iy>=0)&(iy<128)&(iz>=0)&(iz<64)
            for volume in (base,body[3]):
                active[ok]|=volume[iz[ok],iy[ok],ix[ok],3]>0
            hits+=int(active.sum())
        collisions.append(hits)
    print('original' if old else 'tailored','front' if front else 'cape',len(world),sum(collisions),sum(v>0 for v in collisions),collisions if not sweep else max(collisions))
measure(True,False)
measure(True,True)
tailor(body[1],legs,split)
if '--vented' in sys.argv:
    from cloth import vented
    vented(legs,base)
measure(False,False)
measure(False,True)
if split:
    # Shared local transform. Each new flap must touch a V5 armor voxel.
    import itertools
    def contact(label,mask,armor):
        offsets=[d for d in itertools.product((-1,0,1),repeat=3) if sum(map(abs,d))==1]
        cells=set(map(tuple,np.argwhere(mask).tolist()))
        occupied=set(map(tuple,np.argwhere(armor).tolist()))
        results=[]
        while cells:
            queue=[cells.pop()]
            touches=set()
            for x,y,z in queue:
                for a,b,c in offsets:
                    q=(x+a,y+b,z+c)
                    if q in cells:
                        cells.remove(q)
                        queue.append(q)
                    if q in occupied:touches.add(q)
            results.append((len(queue),len(touches)))
        print(label, len(results),sorted(results,reverse=True)[:5])
    added=(legs[...,3]>0)&(base[...,3]==0)
    grid=np.arange(64)[:,None,None]
    contact('tails',added&(grid<32),base[...,3]>0)
    contact('front',added&(grid>=32),base[...,3]>0)
    upper=(grid<19)&(np.arange(128)[None,:,None]<76)
    contact('mantle',upper&(body[1,...,3]>0),~upper&(body[1,...,3]>0))
