"""Check paired arm visibility exports and preserve the provenance of both R4 body types."""
from pathlib import Path
import shutil,hashlib,zipfile,json
import numpy as np
root=Path(__file__).resolve().parents[3]
lab=root/'.runtime_sandbox/m35_armature'
out=root/'review/scale-04b/regalia/armature/dual'
out.mkdir(exist_ok=True)
def digest(b):return hashlib.sha256(b).hexdigest()
summary={}
with zipfile.ZipFile(lab/'shapes.zip') as skins:
    for k in ['wide/steve','slim/kai']:
        summary[k]=digest(skins.read('assets/minecraft/textures/entity/player/'+k+'.png'))
pack=lab/'dual/AshenRoyalRegalia.zip'
summary['pack']=digest(pack.read_bytes())
assert summary['pack']=='11b031466aa0abe7c7fe1e55c2eef5c6fd9784e0858466cc74dcd3ca5a1b785c'
with zipfile.ZipFile(lab/'sleeve/AshenRoyalRegalia.zip') as a,zipfile.ZipFile(pack) as b:
    assert a.namelist()==b.namelist()
    changed=[k for k in a.namelist() if a.read(k)!=b.read(k)]
    assert changed==['assets/ashen/textures/entity/equipment/humanoid/sentinel/human_vanguard_t1.png']
    summary['delta']=changed
for version in ['wideBefore','dual','sleeve']:
    for file in ['reel.tsv','test.vsh','test.fsh']:
        assert (lab/version/file).read_bytes()==(lab/'dual'/file).read_bytes()
summary['poses']=digest((lab/'dual/reel.tsv').read_bytes())
for key,path in [('classic-before','wideBefore/sleeve'),('classic','dual/classic'),('classic-bare','dual/bare'),('slim','dual/slim'),('slim-bare','sleeve/bare'),('slim-before','sleeve/sleeve')]:
    src=lab/(path+'.csv')
    values=np.loadtxt(src,delimiter=',',skiprows=1,dtype=int)
    assert values.shape==(720,5) and np.array_equal(values[:,0],np.arange(720)//2) and np.array_equal(values[:,1],np.arange(720)%2)
    count=values[:,2:]
    if key.endswith('bare'):assert (count>0).all()
    if '-' not in key:assert not count.any()
    summary[key]=dict(visible_pixels=count.sum(0).tolist(),views=int(count.any(1).sum()))
    shutil.copyfile(src,out/(key+'.csv'))
print(summary)
(out/'coverage.json').write_text(json.dumps(summary,indent=2))

