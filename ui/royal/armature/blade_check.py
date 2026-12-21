from pathlib import Path
from itertools import product
import json,zipfile,math
import numpy as np
import sys
folder=Path(sys.argv[1])
bounds=[]
with zipfile.ZipFile(folder.parent/'grip04/AshenRoyalRegalia.zip') as previous,zipfile.ZipFile(folder/'AshenRoyalRegalia.zip') as current:
 assert previous.namelist()==current.namelist()
 changed=0
 for key in previous.namelist():
  a,b=previous.read(key),current.read(key)
  if a==b:continue
  assert key.startswith('assets/ashen/models/item/atelier/') and any(k in key for k in ['_greatsword_', '_longsword_', '_runic_blade_'])
  a,b=json.loads(a),json.loads(b)
  for hand in ('left','right'):
   context='firstperson_'+hand+'hand'
   assert a['display'].pop(context)!=b['display'].pop(context)
  assert a==b
  changed+=1
 assert changed==147
with zipfile.ZipFile(folder/'AshenRoyalRegalia.zip') as z:
 for n in z.namelist():
  if '/models/item/atelier/' not in n or not any(k in n for k in ['_greatsword_', '_longsword_', '_runic_blade_']):continue
  d=json.loads(z.read(n))
  points=np.array([p for e in d['elements'] for p in product(*zip(e['from'],e['to']))])-8
  for view in ('firstperson','thirdperson'):
   poses=[]
   for side in (1,-1):
    p=d['display'][view+('_righthand' if side==1 else '_lefthand')]
    x,y,w=np.radians(p['rotation'])*[1,side,side]
    c,s=np.cos,np.sin
    mat=np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])@np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@np.array([[c(w),-s(w),0],[s(w),c(w),0],[0,0,1]])
    cloud=(points*[side,1,1]*p['scale'])@mat.T+np.array(p['translation'])*[side,1,1]
    if view=='thirdperson':
     assert mat[2,1]>.8 and abs(mat[1,2])>.72
    else:
     assert np.allclose(mat[:,1],[0,np.cos(np.radians(20)),np.sin(np.radians(20))]) and abs(mat[0,2])>.99999
     cloud+=np.array([side*.56,-.52,-.72])*16
     assert cloud[:,2].max()<0
     uv=cloud[:,:2]/(-cloud[:,2,None]*math.tan(math.radians(35)))*[side*680/1080,1]
     assert uv[:,0].min()>.28 and uv[:,0].max()<.95001 and uv[:,1].max()<.9
     if side==1:bounds.append([*uv.min(0),*uv.max(0)])
    poses.append(cloud*[side,1,1])
   assert np.allclose(*poses)
print(len(bounds),np.min(bounds,axis=0),np.max(bounds,axis=0))
assert len(bounds)==147
