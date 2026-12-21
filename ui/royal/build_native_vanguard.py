"""Build a separate sandbox pack using the exact same wearable asset IDs."""
from pathlib import Path
import base64,hashlib,io,json,re,subprocess,tempfile,zipfile
from PIL import Image
here=Path(__file__).resolve().parent
root=here.parents[1]
out=root/'review/scale-04b/regalia/study/native'
out.mkdir(exist_ok=True)
base=here/'AshenRoyalRegalia.zip'
assert hashlib.sha1(base.read_bytes()).hexdigest()=='b471da89c0ad4f8841c0372cfb0cf191c6b3fdcf'
dest=out/base.name
src=(here/'vanguard_study.js').read_text('utf8')
assert src.count('return [shell.canvas,inner.canvas]')==1
src=src.replace('return [shell.canvas,inner.canvas]',(here/'vanguard_native.js').read_text('utf8')+'\nreturn [shell.canvas,inner.canvas]')
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    doc=Path(tmp)/'atlas.html'
    doc.write_text('<body><script>'+src+'\ndocument.body.textContent=[1,2].flatMap(vanguard).map(c=>c.toDataURL()).join(" ")</script>','utf8')
    chrome=[r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless','--disable-background-networking','--disable-component-update','--no-first-run','--disable-sync','--host-resolver-rules=MAP * ~NOTFOUND','--user-data-dir='+tmp+'/chrome','--virtual-time-budget=2000']
    raw=subprocess.run(chrome+['--dump-dom',doc.as_uri()],capture_output=True,timeout=25,check=True).stdout
    blobs=re.findall(rb'data:image/png;base64,([a-zA-Z0-9+/=]+)',raw)
    assert len(blobs)==4
    patch={}
    hashes={}
    for tier in [1,2]:
        for j,kind in enumerate(['humanoid','humanoid_leggings']):
            data=base64.b64decode(blobs[2*tier-2+j],validate=True)
            path=f'assets/ashen/textures/entity/equipment/{kind}/sentinel/human_vanguard_t{tier}.png'
            patch[path]=data
            im=Image.open(io.BytesIO(data))
            assert im.size==(512,256) and im.mode=='RGBA' and set(im.getchannel('A').tobytes())=={0,255}
            parts={'legs':(0,128,128,256)} if j else {'boots':(0,128,128,256),'head':(0,0,256,128),'arms':(320,128,448,256)}
            for part,rect in parts.items():
                cell=im.crop(rect)
                assert cell.getbbox()
                hashes.setdefault(part,set()).add(hashlib.sha256(cell.tobytes()).hexdigest())
    assert all(len(values)==2 for values in hashes.values())
    with zipfile.ZipFile(base) as old,zipfile.ZipFile(dest,'w') as z:
        assert patch.keys() <= set(old.namelist())
        for name in sorted(old.namelist()):
            z.writestr(zipfile.ZipInfo(name),patch.get(name,old.read(name)),compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(base) as old,zipfile.ZipFile(dest) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==len(old.namelist())
        assert {n for n in z.namelist() if z.read(n)!=old.read(n)}==patch.keys()
        assert not any(('/shaders/' in n and n!='assets/minecraft/shaders/core/rendertype_text.vsh') or 'sunward/' in n for n in z.namelist())
        for tier in [1,2]:
            key=f'sentinel/human_vanguard_t{tier}'
            layers=json.loads(z.read('assets/ashen/equipment/'+key+'.json'))['layers']
            assert layers=={k:[{'texture':'ashen:'+key}] for k in ('humanoid','humanoid_leggings')}

    def uri(b):return 'data:image/png;base64,'+base64.b64encode(b).decode()
    data={'skin':uri((root/'src/main/resources/r4/human/male/Classic.png').read_bytes())}
    for name,path in [('old',base),('study',dest)]:
        with zipfile.ZipFile(path) as z:
            for key,kind,t in [('Body','humanoid',1),('Hat','humanoid',2),('Leg','humanoid_leggings',1)]:
                data[name+key]=uri(z.read(f'assets/ashen/textures/entity/equipment/{kind}/sentinel/human_vanguard_t{t}.png'))
    page=(here/'vanguard_3d.html.in').read_text('utf8').replace('ASSET_DATA',json.dumps(data))
    page=page.replace('<option value="art">Sunward · Giáp 3D</option>','').replace('Sentinel · Bản vẽ lại','Sentinel · Giáp mặc').replace('swatches(); if(location',"""$('look').value='study'; if(location""").replace("if(location.hash==='#side')","if(location.hash==='#side')")
    page=re.sub(' Sunward là mẫu.*?</footer>', ' Mũ T2 và thân T1.</footer>',page)
    preview=out/'Motion.html'
    preview.write_text(page,'utf8')
    subprocess.run(chrome+['--window-size=1150,805','--screenshot='+str(out/'motion.png'),preview.as_uri()+'#side'],capture_output=True,timeout=25,check=True)
summary=dict(sha1=hashlib.sha1(dest.read_bytes()).hexdigest(),changed=sorted(patch),client='NOT_RUN')
(out/'native.json').write_text(json.dumps(summary,indent=2),'utf8')
print(summary['sha1'])

