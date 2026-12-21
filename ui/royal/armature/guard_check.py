"""Check shader controls using raw paired RGBA8 and float depth values, per camera."""
import hashlib,json
from pathlib import Path
import numpy as np
lab=Path(__file__).resolve().parents[3]/'.runtime_sandbox/m35_armature'
out={}
def read(kind,name):
    return np.fromfile(lab/kind/(name+'.data'),dtype='>u4').reshape(6,320,320,2)
def diff(a,b):
    return (a!=b).sum(axis=(1,2)).tolist()
for item in ('iron','diamond','netherite','gold','t2','original','t1'):
    for view in ('world','gui1','gui2','gui3','gui4'):
        if item=='original' and view=='world':continue
        name=item+'-'+view
        stock,first,current=[read(kind,name) for kind in ('control','split','inventory')]
        changed=diff(stock,current)
        previous=diff(first,current)
        for color,depth in changed:
            if item=='t1':
                assert min(color,depth)>0,name
            else:
                assert color==depth==0,name
        if item!='t1' or view=='world':
            assert np.array_equal(first,current),name
        else:
            assert np.array_equal(stock,first),name
        out[name]=dict(diff_stock_rgba_depth=changed,diff_previous_rgba_depth=previous,
                       sha256=hashlib.sha256(current.tobytes()).hexdigest())
print(json.dumps(out,indent=1))
