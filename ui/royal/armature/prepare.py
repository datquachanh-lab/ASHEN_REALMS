"""Offline armor shader laboratory. Inputs are read only. Outputs stay local."""
from pathlib import Path
import sys, json, hashlib, re, zipfile, struct
import numpy as np
from PIL import Image
here=Path(__file__).resolve().parent
root=here.parents[2]
assets=root/'asset_workspace/characters_14_v5'
out=root/'.runtime_sandbox/m35_armature'
out.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
name='Human_Male'
entry=next(x for x in json.loads((assets/'Manifest.json').read_bytes()) if x['model']==name)
src=assets/'Models/Human'/name
assert sha(src.with_suffix('.bbmodel'))==entry['model_sha256']
assert sha(src.with_suffix('.png'))==entry['atlas_sha256']
m=json.loads(src.with_suffix('.bbmodel').read_bytes())
palette=np.asarray(Image.open(src.with_suffix('.png')).convert('RGBA'))
assert palette.shape==(512,1024,4)
group=next(g for g in m['groups'] if g['name']=='Arm R')
ids=next(t['children'] for t in m['outliner'] if t['uuid']==group['uuid'])
volume=np.zeros((64,128,64,4),np.uint8)
triangles=0
for e in m['elements']:
    if e['uuid'] not in ids or e['name'] in ('Fist','Palm_wrap','Arms_underlayer'):continue
    assert e['origin']==group['origin'] and not any(e['rotation'])
    for f in e['faces'].values():
        triangles+=1
        v=np.array([e['vertices'][k] for k in f['vertices']])
        uv=np.array([f['uv'][k] for k in f['vertices']])
        # Center V5 around the native upper arm. Leave hand and avatar to the client.
        v=(v*[1,1,-1]+[4.64,12,4])*8
        assert np.all(v>0) and np.all(v<[64,128,64])
        n=max(2,int(np.ceil(np.max(np.linalg.norm(v-np.roll(v,1,axis=0),axis=1))*3)))
        i,j=np.tril_indices(n+1)
        weights=np.stack([n-i,i-j,j],1)/n
        x,y,z=(weights@v).astype(int).T
        u,w=(weights@uv).astype(int).T
        volume[z,y,x]=palette[w,u]
assert np.count_nonzero(volume[:,:20,:,3])==0
# Keep all material data outside 64 x 32 biped UVs in a transparent auxiliary layer.
# 1024x512 data canvas placed in an unused 1024x512 region of 2304x1152.
data=np.zeros((1152,2304,4),np.uint8)
data[32:544,1216:2240]=volume.reshape(512,1024,4)
data[0,2303]=[147,53,219,255]
(out/'volume.rgba').write_bytes(data.tobytes())
client=Path(sys.argv[1])
assert sha(client)=='c17c450c6e72cc51297daa57ce38f800aa01cf022b743daa21a0512d326d894e'
with zipfile.ZipFile(client) as jar:
    path='assets/minecraft/shaders/'
    program=json.loads(jar.read(path+'core/rendertype_armor_cutout_no_cull.json'))
    assert program['vertex']==program['fragment']=='minecraft:core/entity'
    assert program['defines']=={'values':{'ALPHA_CUTOUT':'0.1'},'flags':['NO_OVERLAY']}
    for stage in ['vsh','fsh']:
        text=jar.read(path+'core/entity.'+stage).decode()
        before,body=text.split('void main() {')
        extension=(here/('arm.'+stage)).read_text('utf8')
        if stage=='vsh':
            text=before+extension+'\nvoid main() {'+body.rstrip()[:-1]+'\n    ashenArm();\n}'
        else:
            text=before+extension+'\nvoid main() {\n    gl_FragDepth=gl_FragCoord.z;\n    if (ashenMarked!=0) {ashenArm();return;}\n'+body
        (out/('arm.'+stage)).write_text(text,'utf8')
        expanded=re.sub(r'#moj_import <minecraft:(\w+\.glsl)>',lambda m:jar.read(path+'include/'+m[1]).decode().replace('#version 150',''),text)
        (out/('test.'+stage)).write_text(expanded.replace('#version 150','#version 150\n#define NO_OVERLAY\n#define ALPHA_CUTOUT 0.1'),'utf8')
print('Human V5',triangles,'triangles',np.count_nonzero(volume[:,:,:,3]),'samples')

