"""Terrain relief from the last occupied voxel of every column."""
from clearance import load
import numpy as np
from PIL import Image
from pathlib import Path
import sys
folder=Path(sys.argv[1])
(_,y,_),v,palette=load(folder)
h,d,w=v.shape
top=np.zeros((d,w),np.int16)
block=np.zeros((d,w),np.uint8)
for k,plane in enumerate(v):
    hit=plane!=0
    top[hit]=k
    block[hit]=plane[hit]
if (folder/'cutaway.npz').exists():
    with np.load(folder/'cutaway.npz') as cut:
        top=cut['top'].astype(np.int16)
        block=cut['block']
def color(name):
    for key,c in [('granite','a96950'),('amethyst','a26bbb'),('blackstone','44404b'),('andesite','827971'),('tuff','5b6059'),('calcite','dfd9cc'),('basalt','5e5458'),('water','25536a'),('snow','dee7e6'),('ice','7daacc'),('spruce_leaves','285343'),
      ('cherry_leaves','e691b7'),('leaves','40674a'),('dark_oak_wood','644829'),('moss','597b4d'),('grass','779756'),('sand','debc83'),('dirt','bb8257'),
      ('gravel','b19781'),('mud','bd9163'),('gold','fcc363'),('planks','bf855c'),('log','956041'),
      ('copper','51a497'),('deepslate','414959'),('blue_wool','234687'),('bricks','928176'),
      ('stone','807f7a'),('lantern','ffbf61'),('light','ffbf61')]:
        if key in name:return list(bytes.fromhex(c))
    return [159,147,122]
rgb=np.array([color(b) for b in palette],dtype=np.float32)[block]
a,b=np.gradient(top.astype('f'))
shade=np.clip((1+.47*a+.32*b)/np.sqrt(1+(a*a+b*b)*.48),.54,1.32)
shade[block==palette.index('water')]=1
view=Image.fromarray(np.clip(rgb*shade[:,:,None],0,255).astype('u1'))
view.save(folder/'relief.png')
view.crop((600,555,1900,1855)).resize((850,850),Image.Resampling.LANCZOS).save(folder/'districts.png')
