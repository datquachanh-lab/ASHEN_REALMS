"""Fit the inside of the Human Vanguard T1 armor to the sleeve corners."""
from pathlib import Path
import hashlib,io,zipfile,sys
import numpy as np
from PIL import Image
lab=Path(__file__).resolve().parents[3]/'.runtime_sandbox/m35_armature'
dual='--dual' in sys.argv
out=lab/('dual' if dual else 'sleeve')
out.mkdir(exist_ok=True)
src=lab/'vented'
name='AshenRoyalRegalia.zip'
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha((src/name).read_bytes())=='9b2717a605c7be6e24aa74b17f7a02b4fd77339344bdb0ae5e26d340c8e21320'
def fit(data):
    atlas=np.array(Image.open(io.BytesIO(data)))
    # Reverse 4^3 page packing. Keep all material RGB and normal codes on existing cells.
    flat=atlas[:416,832:].copy().reshape(-1,4)
    pages=flat[832:33600,0].astype(int)+256*flat[832:33600,1].astype(int)
    used=pages>0
    tiles=np.zeros((len(pages),64,4),np.uint8)
    tiles[used]=flat[33600+64*(pages[used,None]-1)+np.arange(64)]
    arm=tiles[:8192].reshape(16,32,16,4,4,4,4).transpose(0,3,1,4,2,5,6).reshape(64,128,64,4).copy()
    ref=arm.copy()
    if dual:
        # Reform only the outer crown of the pauldron, keeping the seam and gold rim
        # below y=97 fixed. A fitted slope hides the squared top of the wider sleeve.
        for xx in range(8,34):
            high=int(np.interp(xx,[8,11,13,18,24,30,33],[97,109,114,116,117,118,117]))
            for zz in range(8,57):
                top=np.flatnonzero(ref[zz,:,xx,3]>0)
                if not len(top) or top[-1]<99:continue
                dest=high-max(0,13-zz,zz-50)
                if dest<=top[-1]:continue
                src=np.rint(np.linspace(97,top[-1],dest-96)).astype(int)
                arm[zz,97:dest+1,xx]=ref[zz,src,xx]
        ref=arm.copy()
    # Slim right arm occupies -2.25..1.25 from pivot, depth +/-2.25.
    # Pivot is x40,y96,z32. A single extra voxel covers grazing angles.
    # Classic adds one model pixel on the outside only. Both shapes share the armor UV.
    left=13 if dual else 21
    z,y,x=np.indices((38,85,51-left)).reshape(3,-1)+np.array([[13],[30],[left]])
    box=(x==left)|(x==50)|(z==13)|(z==50)|(y==114)|(y==30)
    select=box&(arm[z,y,x,3]==0)
    z,y,x=z[select],y[select],x[select]
    # Reuse the closest V5 thread or plate at each seam. Never borrow from the hand.
    from itertools import product
    count=0
    for dz,dy,dx in sorted(product(range(-13,14),repeat=3),key=lambda d:d[0]**2+2*d[1]**2+d[2]**2):
        if len(z)==0:break
        rgba=ref[z+dz,y+dy,x+dx]
        ok=rgba[:,3]>127
        arm[z[ok],y[ok],x[ok]]=rgba[ok]
        count+=int(ok.sum())
        z,y,x=z[~ok],y[~ok],x[~ok]
    assert not len(z)
    assert np.array_equal(arm[ref[...,3]>0],ref[ref[...,3]>0])
    print('seam samples',count)
    tiles[:8192]=arm.reshape(16,4,32,4,16,4,4).transpose(0,2,4,1,3,5,6).reshape(8192,64,4)
    used=tiles.any(axis=(1,2))
    ids=np.cumsum(used)*used
    flat[832:33600,0]=ids%256
    flat[832:33600,1]=ids//256
    payload=tiles[used].reshape(-1,4)
    print('storage',len(payload),len(flat)-33600)
    flat[33600:33600+len(payload)]=payload
    atlas[:416,832:]=flat.reshape(416,832,4)
    buf=io.BytesIO()
    Image.fromarray(atlas).save(buf,format='PNG')
    return buf.getvalue()
for file in ['reel.tsv','test.vsh','test.fsh']:(out/file).write_bytes((src/file).read_bytes())
path='assets/ashen/textures/entity/equipment/humanoid/sentinel/human_vanguard_t1.png'
with zipfile.ZipFile(src/name) as pack:
    result=fit(pack.read(path))
    full='--pack' in sys.argv
    with zipfile.ZipFile(out/(name if full else 'study.zip'),'x' if full else 'w') as dest:
        for k in pack.namelist():
            if full or k==path or k.endswith('/human_vanguard_t1.png'):
                dest.writestr(zipfile.ZipInfo(k),result if k==path else pack.read(k),zipfile.ZIP_DEFLATED,9)
if full:
    data=(out/name).read_bytes()
    print(sha(data),hashlib.sha1(data).hexdigest())

