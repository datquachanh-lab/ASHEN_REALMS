"""Compare horizontal hem displacement relative to the hip at rest and in motion."""
from pathlib import Path
import numpy as np,io,zipfile,json
from PIL import Image
from cloth import tailor,vented
lab=Path(__file__).resolve().parents[3]/'.runtime_sandbox/m35_armature'
with zipfile.ZipFile(lab/'V5-wear-local.zip') as z:
    a,b=[np.array(Image.open(io.BytesIO(z.read(k)))) for k in sorted(z.namelist()) if '/textures/entity/equipment/' in k]
torso=a[:1024,2048:].reshape(4,64,128,64,4)[1].copy()
base=b[:512,1024:].reshape(64,128,64,4)
old=base.copy()
tailor(torso,old,True)
new=old.copy()
vented(new,base)
assert np.array_equal(old[32:],new[32:])
assert np.array_equal(old[base[...,3]>0],new[base[...,3]>0])
def rotation(x,y,z):
    a,b,c=np.cos([x,y,z])
    d,e,f=np.sin([x,y,z])
    return np.array([[c*b,c*e*d-f*a,c*e*a+f*d],[f*b,f*e*d+c*a,f*e*a-c*d],[-e,b*d,b*a]])
def sweep(legs,source):
    z,y,x=np.where((legs[:32,:104,:,3]>0)&(base[:32,:104,:,3]==0))
    pts=np.stack([x+.5-32,112-y-.5,32-z-.5],1)/8
    peak=[]
    for line in source.read_text().splitlines():
        frame,layer,bone,*v=line.split()
        if layer!='outer' or bone not in ['left_leg','right_leg']:continue
        m=rotation(*map(float,v[3:]))
        disp=(pts*[(-1 if bone=='left_leg' else 1),1,1])@(m[2]-[0,0,1])
        peak.append(float(abs(disp).max()))
    return dict(samples=len(peak),peak=max(peak),p95=float(np.percentile(peak,95)))
results={}
for file in ('split/sweep.tsv','vented/reel.tsv'):
    results[file]={name:sweep(legs,lab/file) for name,legs in [('facets',old),('vented',new)]}
print(results)
(lab/'vented/hem.json').write_text(json.dumps(results,indent=2))

