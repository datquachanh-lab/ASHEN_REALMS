"""Opt-in GUI projection for the local articulated Vanguard. No global item overrides."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from hashlib import sha256,sha1
root=Path('.runtime_sandbox/m35_armature')
out=root/'inventory'
out.mkdir(exist_ok=True)
name='AshenRoyalRegalia.zip'
src=root/'split'/name
assert sha256(src.read_bytes()).hexdigest()=='b62d19f4f1c43fe830c646042be1d0698b0f3e3dfaf679768347d8b27c1cd512'
def edit(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
def patch(k,data):
    if k=='assets/ashen/shaders/core/armature.vsh':
        s=edit(data.decode(),'ProjMat[3][3]!=0.0 || ','')
        s=edit(s,'rayEye.xy+=corner*(ashenMarked==3?1.48:1.05);','''// InventoryScreen uses a 30-unit player, with Y pointing down.
    float expansion=ashenMarked==3?1.48:1.05;
    if(ProjMat[3][3]!=0.)expansion*=abs(ProjMat[1][1])<.1?30.:1.;
    rayEye.xy+=corner*expansion*vec2(1.,sign(ProjMat[1][1]));''')
        return s.encode()
    if k=='assets/ashen/shaders/core/armature.fsh':
        s=edit(data.decode(),'    vec3 origin=vec3(4,8,4.+front*density/8.)-transpose(basis)*c/scale;','''    bool gui=ProjMat[3][3]!=0.;
    vec3 rayStart=gui?vec3(rayEye.xy,c.z+scale*24.):vec3(0);
    vec3 rayDirection=gui?vec3(0.,0.,-1.):normalize(rayEye);
    vec3 origin=vec3(4,8,4.+front*density/8.)-transpose(basis)*(c-rayStart)/scale;''')
        s=edit(s,'transpose(basis)*normalize(rayEye)','transpose(basis)*rayDirection')
        s=edit(s,'vec4(normalize(rayEye)*(scale*time),1.)','vec4(rayStart+rayDirection*(scale*time),1.)')
        return s.encode()
    return data
with ZipFile(src) as old, ZipFile(out/name,'w') as new:
    for k in old.namelist():
        new.writestr(ZipInfo(k),patch(k,old.read(k)),ZIP_DEFLATED,9)
with ZipFile(src) as old, ZipFile(out/name) as new:
    assert old.namelist()==new.namelist()
    assert sorted(k for k in old.namelist() if old.read(k)!=new.read(k))==['assets/ashen/shaders/core/armature.'+ext for ext in ('fsh','vsh')]
print(sha1((out/name).read_bytes()).hexdigest(),sha256((out/name).read_bytes()).hexdigest())
