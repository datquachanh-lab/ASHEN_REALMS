"""Build a private Human V5 wearable trial with the original 2D layout as fallback."""
import prepare as base
from prepare import np,m,palette,out,root,Image,zipfile,hashlib,json,client,here
from io import BytesIO
from pathlib import Path
def bake(names,filter_fn,mid,density):
    groups={g['uuid'] for g in m['groups'] if g['name'] in names}
    ids={key for t in m['outliner'] if t['uuid'] in groups for key in t['children']}
    cells=np.zeros_like(base.volume)
    for part in m['elements']:
        if part['uuid'] not in ids or not filter_fn(part['name']):continue
        assert not any(part['rotation'])
        for f in part['faces'].values():
            v=np.array([part['vertices'][k] for k in f['vertices']])+part['origin']
            uv=np.array([f['uv'][k] for k in f['vertices']])
            v=(v-mid)*[density,density,-density]+[32,64,32]
            assert np.all(v>0) and np.all(v<[64,128,64]),part['name']
            n=max(2,int(np.ceil(np.max(np.linalg.norm(v-np.roll(v,1,axis=0),axis=1))*3)))
            i,j=np.tril_indices(n+1)
            weights=np.stack([n-i,i-j,j],1)/n
            x,y,z=(weights@v).astype(int).T
            u,w=(weights@uv).astype(int).T
            cells[z,y,x]=palette[w,u]
    assert cells.any()
    return cells
boot={'Sole','Sabatons','Greaves','Shin','ankle_trim_R'}
legs=bake(['Leg R'],lambda s:s not in boot and s!='leg_r_mesh',[-1.9,6,0],8)
feet=bake(['Leg R'],lambda s:s in boot,[-1.9,6,0],8)
torso=bake(['Torso','Mantle'],lambda s:s!='torso_chest',[0,18,0],4.5)
crown=bake(['Crown'],lambda s:True,[0,28,0],5)
def png(a):
    buf=BytesIO()
    Image.fromarray(a).save(buf,format='PNG')
    result=buf.getvalue()
    assert np.array_equal(a,np.asarray(Image.open(BytesIO(result))))
    return result
def enc(o):return json.dumps(o,separators=(',',':')).encode()
native=root/'review/scale-04b/regalia/study/native/AshenRoyalRegalia.zip'
assert hashlib.sha1(native.read_bytes()).hexdigest()=='1cf05c6a6451608ff6654910b1de2f90148323a5'
pack={'pack.mcmeta':enc(dict(pack=dict(pack_format=46,description='Human Vanguard V5 | local rig study')))}
key='sentinel/human_vanguard_t1'
with zipfile.ZipFile(native) as z:
    equip='assets/ashen/equipment/'+key+'.json'
    pack[equip]=z.read(equip)
    for family,blocks,code in [('humanoid',[base.volume,torso,crown,feet],221),('humanoid_leggings',[legs],222)]:
        path='assets/ashen/textures/entity/equipment/'+family+'/'+key+'.png'
        original=np.array(Image.open(BytesIO(z.read(path))))
        scale=8 if code==221 else 4
        a=np.repeat(np.repeat(original,scale,0),scale,1)
        h,w=a.shape[:2]
        assert not a[:h//2,w//2:].any()
        a[:h//2,w//2:]=np.stack(blocks).reshape(h//2,w//2,4)
        assert not a[0,w-1].any()
        a[0,w-1]=[147,53,code,255]
        pack[path]=png(a)
with zipfile.ZipFile(out/'Armature-1.21.4-local.zip') as z:
    for k in z.namelist():
        if '/player/slim/' in k or k.endswith('no_cull.json'):pack[k]=z.read(k)
for ext in ('vsh','fsh'):
    pack['assets/ashen/shaders/core/armature.'+ext]=(out/('arm.'+ext)).read_bytes()
with zipfile.ZipFile(out/'V5-wear-local.zip','w') as z:
    for name,data in sorted(pack.items()):z.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)
print('Wear trial',base.sha(out/'V5-wear-local.zip'))
