"""Bake V5 triangle orientations into already-occupied local voxels. No RGB edits."""
import numpy as np
from pathlib import Path
import hashlib,io,json,zipfile,sys
from PIL import Image

root=Path(__file__).resolve().parents[3]
lab=root/'.runtime_sandbox/m35_armature'
src=lab/'projection'
out=lab/('vented' if '--vented' in sys.argv else 'facets')
out.mkdir(exist_ok=True)
def digest(b): return hashlib.sha256(b).hexdigest()
assets=root/'asset_workspace/characters_14_v5'
entry=next(x for x in json.loads((assets/'Manifest.json').read_bytes()) if x['model']=='Human_Male')
bb=(assets/'Models/Human/Human_Male.bbmodel').read_bytes()
assert digest(bb)==entry['model_sha256']
model=json.loads(bb)
def orientation(v):
    n=np.cross(v[1]-v[0],v[2]-v[0])
    size=np.abs(n).sum()
    if size<1e-8:return 255
    if n[2]<0:n=-n
    # Diamond coordinates transformed to a square. 11x11 directions, two-sided.
    a,b=np.rint(5*np.array([n[0]+n[1],n[0]-n[1]])/size).astype(int)+5
    return 128+a+11*b
def bake(names,accept,mid,density,arm=False):
    groups={g['uuid'] for g in model['groups'] if g['name'] in names}
    ids={key for t in model['outliner'] if t['uuid'] in groups for key in t['children']}
    field=np.zeros((64,128,64),np.uint8)
    for part in model['elements']:
        if part['uuid'] not in ids or not accept(part['name']):continue
        assert not any(part['rotation'])
        for face in part['faces'].values():
            v=np.array([part['vertices'][k] for k in face['vertices']])
            if arm:v=(v*[1,1,-1]+[4.64,12,4])*8
            else:v=(v+part['origin']-mid)*[density,density,-density]+[32,64,32]
            n=max(2,int(np.ceil(np.max(np.linalg.norm(v-np.roll(v,1,axis=0),axis=1))*3)))
            i,j=np.tril_indices(n+1)
            weights=np.stack([n-i,i-j,j],1)/n
            x,y,z=(weights@v).astype(int).T
            field[z,y,x]=orientation(v)
    return field
boot={'Sole','Sabatons','Greaves','Shin','ankle_trim_R'}
normals=[bake(['Arm R'],lambda s:s not in ('Fist','Palm_wrap','Arms_underlayer'),None,8,True),
         bake(['Torso','Mantle'],lambda s:s!='torso_chest',[0,18,0],4.5),
         bake(['Crown'],lambda s:True,[0,28,0],5),
         bake(['Leg R'],lambda s:s in boot,[-1.9,6,0],8),
         bake(['Leg R'],lambda s:s not in boot and s!='leg_r_mesh',[-1.9,6,0],8)]
def paint(k,data):
    old=np.asarray(Image.open(io.BytesIO(data)))
    if '--vented' in sys.argv and len(old)==448:
        from cloth import tailor,vented
        with zipfile.ZipFile(lab/'V5-wear-local.zip') as modelpack:
            chest,pants=[np.array(Image.open(io.BytesIO(modelpack.read(path)))) for path in sorted(modelpack.namelist()) if '/textures/entity/equipment/' in path]
        assert pants[0,-1].tolist()==[147,53,222,255]
        pants[0,-1]=0 # atlas tag, not geometry
        base=pants[:512,1024:].reshape(64,128,64,4)
        legs=base.copy()
        tailor(chest[:1024,2048:].reshape(4,64,128,64,4)[1],legs,True)
        vented(legs,base)
        tiles=legs.reshape(16,4,32,4,16,4,4).transpose(0,2,4,1,3,5,6).reshape(-1,64,4)
        used=tiles.any(axis=(1,2))
        page=np.cumsum(used)*used
        data=np.zeros((448*224,4),np.uint8)
        data[447]=old[0,-1]
        data[448:8640,0]=page%256
        data[448:8640,1]=page//256
        data[448:8640,3]=255
        data[8640:8640+64*used.sum()]=tiles[used].reshape(-1,4)
        old=old.copy()
        old[:224,448:]=data.reshape(224,448,4)
    a=old.copy()
    w=len(a)
    buf=a[:w//2,w:].copy().reshape(-1,4)
    fields=normals[:4] if w==832 else normals[4:]
    base=w+8192*len(fields)
    ids=buf[w:base,0].astype(int)+256*buf[w:base,1].astype(int)
    for i,field in enumerate(fields):
        pages=ids[i*8192:(i+1)*8192]
        keys=np.where(pages>0)[0]
        block,voxel=np.where(buf[base+(pages[keys,None]-1)*64+np.arange(64),3]>127)
        index=keys[block]
        x=index%16*4+voxel%4
        y=index//16%32*4+voxel//4%4
        z=index//512*4+voxel//16
        code=field[z,y,x].copy()
        # Tailored cloth has moved relative to the original. Use the local cloth plane.
        if field is normals[1]: code[(z<19)&(y<76)]=188
        code[code==0]=188
        buf[base+(pages[index]-1)*64+voxel,3]=code
        print(i,len(code),len(np.unique(code)))
    a[:w//2,w:]=buf.reshape(w//2,w,4)
    assert np.array_equal(old[:,:,:3],a[:,:,:3])
    assert np.array_equal(old[:,:,3]>127,a[:,:,3]>127)
    png=io.BytesIO()
    Image.fromarray(a).save(png,format='PNG')
    return png.getvalue()
def light(s):
    assert s.count('fragColor=linear_fog(sampleColor')==1
    s=s.replace('uniform mat4 ProjMat;', 'uniform mat4 ProjMat;\nuniform vec3 Light0_Direction;\nuniform vec3 Light1_Direction;')
    s=s.replace('            fragColor=linear_fog(sampleColor', (Path(__file__).with_name('facets.glsl')).read_text()+'            fragColor=linear_fog(sampleColor')
    return s
name='AshenRoyalRegalia.zip'
assert digest((src/name).read_bytes())=='16435741f585249b24603f937971f54054174761eee78da121d948c0154353cc'
with zipfile.ZipFile(src/name) as pack, zipfile.ZipFile(out/'study.zip','w') as study:
    for k in pack.namelist():
        if '/textures/entity/equipment/' in k and k.endswith('/human_vanguard_t1.png'):
            study.writestr(k,paint(k,pack.read(k)),compress_type=zipfile.ZIP_DEFLATED)
(out/'test.vsh').write_bytes((src/'test.vsh').read_bytes())
(out/'test.fsh').write_text(light((src/'test.fsh').read_text()))
if '--pack' in sys.argv:
    with zipfile.ZipFile(src/name) as pack, zipfile.ZipFile(out/'study.zip') as patch, zipfile.ZipFile(out/name,'x') as dest:
        assert len(patch.namelist())==2
        for k in pack.namelist():
            b=patch.read(k) if k in patch.namelist() else pack.read(k)
            if k=='assets/ashen/shaders/core/armature.fsh':b=light(b.decode()).encode()
            dest.writestr(zipfile.ZipInfo(k),b,zipfile.ZIP_DEFLATED,9)
    data=(out/name).read_bytes()
    print(hashlib.sha1(data).hexdigest(),digest(data))
