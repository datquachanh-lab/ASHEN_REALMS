"""Local Sunward camera experiment. Never alter the original pack or game JAR."""
from pathlib import Path
import hashlib, json, re, sys, zipfile

root = Path(__file__).resolve().parents[2]
lab = root / '.runtime_sandbox/m35_sunward_stage'
base = lab / 'sunward.zip'
assert hashlib.sha256(base.read_bytes()).hexdigest() == '8ca405737c8fee1b8d91499ea6f69d956ad8aa56049eff4416249e55a675724b'
out = lab / 'camera'
out.mkdir(exist_ok=True)
client = Path(sys.argv[1])
def encode(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':')).encode()
with zipfile.ZipFile(base) as archive:
    files = {p:archive.read(p) for p in archive.namelist()}

# Only the eight independently attached parts. Leave the standalone model intact.
parts = 'body head rightarm leftarm rightleg leftleg cape tabard'.split()
marker = [241,253,247]
faces = 0
for part in parts:
    item = 'assets/ashen_study/items/sunward/'+part+'.json'
    spec = json.loads(files[item])
    model = spec['model']
    assert model['type']=='minecraft:model' and 'tints' not in model
    model['tints'] = [dict(type='minecraft:constant',value=int.from_bytes(bytes(marker),'big')-16777216)]
    files[item] = encode(spec)
    path = 'assets/ashen_study/models/item/sunward/'+part+'.json'
    mesh = json.loads(files[path])
    if part.endswith('arm'):
        # Studio Slim sleeve envelope, coordinates in item pixels, pivot (8,8,8).
        cubes=mesh['elements']
        assert len(cubes)==14 and cubes[13]['from']==[5.85,-2.255,5.85]
        for idx,width,depth in [(0,2.34,2.61),(9,2.47,2.72),(10,2.4,2.77),
                                (11,2.55,2.84),(12,2.56,2.94),(13,2.43,2.86)]:
            c=cubes[idx]
            for a,bound in [(0,width),(2,depth)]:
                c['from'][a],c['to'][a]=round(8-bound,3),round(8+bound,3)
        cubes[13]['from'][1]=-2.81
        cubes[13]['to'][1]=-.67
        # No open horizontal seam between glove, gold band and vambrace.
        for lo,hi in [(13,12),(12,10),(10,11),(11,9),(9,0)]:
            assert cubes[lo]['to'][1] > cubes[hi]['from'][1]
    for element in mesh['elements']:
        for f in element['faces'].values():
            assert 'tintindex' not in f
            f['tintindex']=0
            faces += 1
    files[path] = encode(mesh)
assert faces == 828

# Perspective only. Test the actual fragment distance, avoiding interpolation
# of a boolean per vertex and avoiding triangles stretched across the camera.
vertex = """
out vec3 sunwardEye;
flat out int sunwardMarked;
void main() {
    sunwardEye = (ModelViewMat * vec4(Position, 1.0)).xyz;
    sunwardMarked = (ProjMat[3][3] == 0.0 &&
        all(lessThan(abs(Color * 255.0 - vec4(241,253,247,255)), vec4(0.25)))) ? 1 : 0;
    vec4 sunwardBase = sunwardMarked == 1 ? vec4(1.0) : Color;
"""
fragment = """
in vec3 sunwardEye;
flat in int sunwardMarked;
void main() {
    if (sunwardMarked == 1 && dot(sunwardEye,sunwardEye) < 0.85*0.85) discard;
"""
prefix='assets/minecraft/shaders/'
with zipfile.ZipFile(client) as z:
    assert json.loads(z.read('version.json'))['id']=='1.21.4'
    for name in ['entity','rendertype_item_entity_translucent_cull']:
        for ext,code in [('vsh',vertex),('fsh',fragment)]:
            key=prefix+'core/'+name+'.'+ext
            assert key not in files
            before,body=z.read(key).decode().split('void main() {')
            if ext=='vsh':
                body=re.sub(r'\bColor\b','sunwardBase',body)
            text=before+code+body
            files[key]=text.encode()
            expanded=re.sub(r'#moj_import <minecraft:(\w+\.glsl)>',lambda m:z.read(prefix+'include/'+m[1]).decode().replace('#version 150',''),text)
            (out/(name+'.'+ext)).write_text(expanded,encoding='utf8')
    variants={}
    for key in z.namelist():
        if key.startswith(prefix+'core/') and key.endswith('.json'):
            spec=json.loads(z.read(key))
            prog=spec.get('vertex','').split('/')[-1]
            if prog in ['entity','rendertype_item_entity_translucent_cull']:
                assert spec['fragment']==spec['vertex']
                defs=spec.get('defines',{})
                flags=['#define '+f for f in defs.get('flags',[])]
                flags+=['#define '+k+' '+str(v) for k,v in defs.get('values',{}).items()]
                variants[Path(key).stem]=prog+'|'+';'.join(flags)
    assert variants
    (out/'variants.txt').write_text('\n'.join(sorted(set(variants.values()))),'utf8')
dest=out/'sunward-camera.zip'
with zipfile.ZipFile(dest,'w') as z:
    for key,data in sorted(files.items()):
        z.writestr(zipfile.ZipInfo(key),data,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(dest) as z:
    assert z.testzip() is None
info=dict(client_sha256=hashlib.sha256(client.read_bytes()).hexdigest(),
          camera_pack_sha1=hashlib.sha1(dest.read_bytes()).hexdigest(),
          faces=faces,programs=variants,minecraft='NOT_RUN')
(out/'manifest.json').write_bytes(encode(info))
print(info['camera_pack_sha1'],len(variants),faces)


