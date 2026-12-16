"""Minecraft Java 1.21.4 only. Build an opt-in overlay from the frozen Journal."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,zipfile,shutil
d=Path(__file__).resolve().parent
src=d/'AshenRoyalJournal.zip'
assert hashlib.sha1(src.read_bytes()).hexdigest()=='af41e5277075ecf6c105fdcd4125456d880c9d30'
with zipfile.ZipFile(src) as z: data={n:z.read(n) for n in z.namelist()}
font=json.loads(data['assets/ashen/font/royal.json'])
with tempfile.TemporaryDirectory() as tmp:
 w=Path(tmp)
 for name in ('ForgeArt.java','panel.png','atlas.png','PanelArt.java'):shutil.copyfile(d/name,w/name)
 for i in range(4):
    name=f'bg4_{i}.png'
    (w/name).write_bytes(data['assets/ashen/textures/font/'+name])
 for i in range(12):
    name=f'bg5_{i}.png'
    (w/name).write_bytes(data['assets/ashen/textures/font/'+name])
 subprocess.run(['javac','-encoding','UTF-8','PanelArt.java','ForgeArt.java'],cwd=w,check=True)
 subprocess.run(['java','-Djava.awt.headless=true','PanelArt'],cwd=w,check=True)
 for i in range(4):
    name=f'bg4_{i}.png'
    data['assets/ashen/textures/font/'+name]=(w/'draw'/name).read_bytes()
 for i in range(12):
    name=f'bg5_{i}.png'
    data['assets/ashen/textures/font/'+name]=(w/'draw'/name).read_bytes()
 for i in range(12):
    name='desk'+str(i)+'.png'
    data['assets/ashen/textures/font/'+name]=(w/'draw'/name).read_bytes()
    font['providers'].append(dict(type='bitmap',file='ashen:font/'+name,height=42,ascent=45-138-i//4*42,chars=[chr(0xeb00+i)]))
data['assets/ashen/font/royal.json']=json.dumps(font,separators=(',',':')).encode()
data['assets/minecraft/shaders/core/rendertype_text.vsh']=(d/'panel.vsh').read_bytes().replace(b'\r\n',b'\n')
out=d/'AshenRoyalGuide.zip'
with zipfile.ZipFile(out,'w') as z:
 for k,v in sorted(data.items()):z.writestr(zipfile.ZipInfo(k),v,compress_type=zipfile.ZIP_DEFLATED)
print(hashlib.sha1(out.read_bytes()).hexdigest())
