"""Lossless 4x4x4 sparse pages for the approved local V5 trial."""
import hashlib,io,zipfile,sys,shutil,json,re
from pathlib import Path
from PIL import Image
import numpy as np
here=Path(__file__).resolve().parent
lab=here.parents[2]/'.runtime_sandbox/m35_armature'
split='--split' in sys.argv
cloth=split or '--cloth' in sys.argv
out=lab/('split' if split else 'cloth' if cloth else 'compact')
out.mkdir(exist_ok=True)
client=Path(sys.argv[1])
source=lab/'V5-wear-local.zip'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source)=='4f36ccff771dd1504cd74838e8521c7016230ec7da26f7827214b11bc2ffd0c7'
assert sha(client)=='c17c450c6e72cc51297daa57ce38f800aa01cf022b743daa21a0512d326d894e'
for f in lab.glob('*.tsv'):shutil.copyfile(f,out/f.name)
with zipfile.ZipFile(source) as z:files={k:z.read(k) for k in z.namelist()}
stats={}
if cloth:
    from cloth import tailor
    shutil.copyfile(lab/'integration/poses.tsv',out/'poses.tsv')
    layers={}
    for k in files:
        if '/textures/entity/equipment/' in k:
            layers[k]=np.array(Image.open(io.BytesIO(files[k])))
    body,legs=(layers[k] for k in sorted(layers))
    volumes=body[:1024,2048:].copy().reshape(4,64,128,64,4)
    trouser=legs[:512,1024:].copy().reshape(64,128,64,4)
    tailor(volumes[1],trouser,split)
    body[:1024,2048:]=volumes.reshape(1024,2048,4)
    legs[:512,1024:]=trouser.reshape(512,1024,4)
for key in files:
    if '/textures/entity/equipment/' not in key:continue
    old=layers[key] if cloth else np.array(Image.open(io.BytesIO(files[key])))
    height,width,_=old.shape
    outer=width==4096
    assert old[0,-1].tolist()==[147,53,221 if outer else 222,255]
    tex=old[:height//2,width//2:].copy()
    tex[0,-1]=0
    tiles=tex.reshape(-1,16,4,32,4,16,4,4).transpose(0,1,3,5,2,4,6,7).reshape(-1,64,4)
    used=tiles.any(axis=(1,2))
    indices=np.cumsum(used)*used
    count=len(tiles)
    w=832 if outer else (448 if split else 384)
    packed=np.zeros((w*w//2,4),np.uint8)
    # Row zero is reserved for an unambiguous texture signature.
    packed[w-1]=[147,53,225 if outer else 226,255]
    packed[w:w+count,0]=indices%256
    packed[w:w+count,1]=indices//256
    packed[w:w+count,3]=255
    payload=tiles[used].reshape(-1,4)
    start=w+count
    assert start+len(payload)<=len(packed)
    packed[start:start+len(payload)]=payload
    baseline=old[::width//512,::width//512].copy()
    baseline[:128,256:]=0
    row=(np.arange(w)*2+1)*128//w
    a=baseline[row[:,None],(np.arange(w*2)*2+1)*128//w]
    a[:w//2,w:]=packed.reshape(w//2,w,4)
    buf=io.BytesIO()
    Image.fromarray(a).save(buf,format='PNG')
    files[key]=buf.getvalue()
    check=np.array(Image.open(io.BytesIO(files[key])))
    assert np.array_equal(check,a)
    center=((np.arange(512)+.5)*w/256).astype(int)
    fallback=check[center[:256,None],center]
    fallback[:128,256:]=0
    assert np.array_equal(fallback,baseline)
    stored=check[:w//2,w:].reshape(-1,4)
    entries=stored[w:w+count].astype(int)
    ids=entries[:,0]+entries[:,1]*256
    restored=np.zeros_like(tiles)
    mask=ids!=0
    restored[mask]=stored[start+(ids[mask,None]-1)*64+np.arange(64)]
    assert np.array_equal(restored,tiles)
    stats[key]=dict(before=old.nbytes,after=a.nbytes,pages=count,occupied=int(used.sum()))
for ext in ['vsh','fsh']:
    key='assets/ashen/shaders/core/armature.'+ext
    code=files[key].decode()
    code=code[:code.index(('uniform sampler2D Sampler0;' if ext=='vsh' else 'uniform mat4 ProjMat;'))]+(here/('compact.'+ext)).read_text('utf8')+'\n'+code[code.index('void main() {'):]
    if cloth and ext=='fsh':
        code=code.replace('48,120,60','48,120,64').replace('int shift=int(max(0.,(43.-float(cell.y))*.89));','int shift=0;')
        if split:code=code.replace("10,54,10","0,46,0").replace("48,120,64","48,128,64").replace("2,4,-31","2,4,0")
    if split:
        code=code.replace('768,384','896,448').replace('832:384','832:448')
    files[key]=code.encode()
    with zipfile.ZipFile(client) as jar:
        expanded=re.sub(r'#moj_import <minecraft:(\w+\.glsl)>',lambda m:jar.read('assets/minecraft/shaders/include/'+m[1]).decode().replace('#version 150',''),code)
    (out/('test.'+ext)).write_text(expanded.replace('#version 150','#version 150\n#define NO_OVERLAY\n#define ALPHA_CUTOUT 0.1'),'utf8')
dest=out/source.name
with zipfile.ZipFile(dest,'w') as z:
    for key,data in sorted(files.items()):z.writestr(zipfile.ZipInfo(key),data,compress_type=zipfile.ZIP_DEFLATED)
print(stats)
(out/'pages.json').write_text(json.dumps(dict(original=sha(source),compact=sha(dest),layers=stats),indent=2))
