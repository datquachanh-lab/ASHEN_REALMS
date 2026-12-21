"""Decode the local atlas to explicit axis-aligned voxel cubes for the GPU reference."""
from pathlib import Path
from PIL import Image
from zipfile import ZipFile
from io import BytesIO
import numpy as np

lab=Path('.runtime_sandbox/m35_armature')
import sys
dest=lab/('dual' if '--dual' in sys.argv else 'sleeve' if '--sleeve' in sys.argv else 'vented' if '--vented' in sys.argv else 'inventory')
with ZipFile(dest/'AshenRoyalRegalia.zip') as z:
    result=[]
    for family,layout in [('humanoid',[(6,2,8),(0,2,4.5),(0,12,5),(1.9,-10,8)]),
                          ('humanoid_leggings',[(1.9,-10,8)])]:
        a=np.asarray(Image.open(BytesIO(z.read('assets/ashen/textures/entity/equipment/'+family+'/sentinel/human_vanguard_t1.png'))))
        w=len(a)
        buf=a[:w//2,w:].reshape(-1,4)
        base=w+8192*len(layout)
        ids=buf[w:base,0].astype(int)+256*buf[w:base,1].astype(int)
        for i,(x,y,density) in enumerate(layout):
            pages=ids[i*8192:(i+1)*8192]
            keys=np.where(pages>0)[0]
            block,voxel=np.where(buf[base+(pages[keys,None]-1)*64+np.arange(64),3]>127)
            index=keys[block]
            coords=np.stack([index%16*4+voxel%4,index//16%32*4+voxel//4%4,index//512*4+voxel//16],1)
            print(family,i,len(coords),coords.min(0),coords.max(0))
            centers=(coords+.5-[32,64,32])/density+[-x,y,0]
            cubes=np.column_stack([centers/16,np.full(len(centers),.5/(density*16))])
            result.append(cubes)
            if x:result.append(cubes*[-1,1,1,1])
    np.concatenate(result).astype('<f4').tofile(dest/'cubes.bin')
