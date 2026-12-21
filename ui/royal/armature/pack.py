"""Serialize the auxiliary equipment layer for a private, local 1.21.4 trial."""
from pathlib import Path
from io import BytesIO
import hashlib,json,sys,zipfile
import numpy as np
from PIL import Image
here=Path(__file__).resolve().parent
root=here.parents[2]
lab=root/'.runtime_sandbox/m35_armature'
native=root/'review/scale-04b/regalia/study/native/AshenRoyalRegalia.zip'
assert hashlib.sha1(native.read_bytes()).hexdigest()=='1cf05c6a6451608ff6654910b1de2f90148323a5'
client=Path(sys.argv[1])
assert hashlib.sha256(client.read_bytes()).hexdigest()=='c17c450c6e72cc51297daa57ce38f800aa01cf022b743daa21a0512d326d894e'
def encode(o):return json.dumps(o,separators=(',',':')).encode()
def binary(a):
    buf=BytesIO()
    Image.fromarray(a).save(buf,format='PNG')
    return buf.getvalue()
key='sentinel/human_vanguard_t1'
equipment='assets/ashen/equipment/'+key+'.json'
texture='assets/ashen/textures/entity/equipment/humanoid/'
aux='armature/right_and_left_v5'
shader='assets/minecraft/shaders/core/'
program=shader+'rendertype_armor_cutout_no_cull.json'
with zipfile.ZipFile(native) as z:
    spec=json.loads(z.read(equipment))
    assert spec['layers']['humanoid']==[{'texture':'ashen:'+key}]
    spec['layers']['humanoid'].append({'texture':'ashen:'+aux})
    original=np.array(Image.open(BytesIO(z.read(texture+key+'.png'))))
assert original.shape==(256,512,4)
# Split the procedural UV into body and arms. No resampling of original material data.
main=original.copy()
main[128:,320:448]=0
arm=np.fromfile(lab/'volume.rgba',dtype=np.uint8).reshape(1152,2304,4)
assert not arm[576:].any()
for i in range(128):
    a,b=(i*9+1)//2,((i+1)*9+1)//2
    arm[576+a:576+b,1440:2016]=original[128+i,320+np.arange(576)*2//9]
with zipfile.ZipFile(client) as z:
    prog=json.loads(z.read(program))
prog['vertex']=prog['fragment']='ashen:core/armature'
archive={'pack.mcmeta':encode(dict(pack=dict(pack_format=46,description='Ashen Realms | Human T1 arm study, local only'))),
         equipment:encode(spec),texture+key+'.png':binary(main),texture+aux+'.png':binary(arm),program:encode(prog)}
for ext in ('vsh','fsh'):
    archive['assets/ashen/shaders/core/armature.'+ext]=(lab/('arm.'+ext)).read_bytes()
# Make the isolated studio self-contained. The actor maps to Kai on this fixture.
with zipfile.ZipFile(native) as z:
    for suffix in ['humanoid_leggings/'+key+'.png','humanoid/sentinel/human_vanguard_t2.png','humanoid_leggings/sentinel/human_vanguard_t2.png']:
        asset='assets/ashen/textures/entity/equipment/'+suffix
        archive[asset]=z.read(asset)
    second='assets/ashen/equipment/sentinel/human_vanguard_t2.json'
    archive[second]=z.read(second)
skin='assets/minecraft/textures/entity/player/slim/kai.png'
studio=root/'.runtime_sandbox/m35_sunward_stage/sunward.zip'
assert hashlib.sha1(studio.read_bytes()).hexdigest()=='ef36193fd5914ef3b717a6b73f7aeb3e14476bd5'
with zipfile.ZipFile(studio) as z:
    archive[skin]=z.read(skin)
for k in (second,equipment):
    for family,layers in json.loads(archive[k])['layers'].items():
        for layer in layers:
            ns,path=layer['texture'].split(':')
            assert f'assets/{ns}/textures/entity/equipment/{family}/{path}.png' in archive
dest=lab/'Armature-1.21.4-local.zip'
with zipfile.ZipFile(dest,'w') as z:
    for name,b in sorted(archive.items()):
        z.writestr(zipfile.ZipInfo(name),b,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(dest) as z:
    assert z.testzip() is None and len(z.namelist())==len(archive)
    reconstructed=np.array(Image.open(BytesIO(z.read(texture+key+'.png'))))
    loaded=np.array(Image.open(BytesIO(z.read(texture+aux+'.png'))))
    assert np.array_equal(arm,loaded)
    # Sample at each source texel center to prove original UV coverage in fallback.
    idx=((np.arange(128)+.5)*4.5).astype(int)
    reconstructed[128:,320:448]=loaded[576+idx[:,None],1440+idx]
    assert np.array_equal(reconstructed,original)
    assert not loaded[:576,:1152].any()
    assert not loaded[576:,:1440].any() and not loaded[576:,2016:].any()
    (lab/'packed.rgba').write_bytes(loaded.tobytes())
print(dest.name,hashlib.sha256(dest.read_bytes()).hexdigest())
