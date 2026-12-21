from pathlib import Path
import subprocess,tempfile,re,json,base64
here=Path(__file__).resolve().parent
out=here.parents[1]/'review/scale-04b/regalia/study'
out.mkdir(exist_ok=True)
html=(here/'Regalia.html').read_text('utf8')
data=json.loads(html.split('const data=')[1].split(';\nconst c=')[0])
data={k:v for k,v in data.items() if k in ['human/male/Classic','human_vanguard','humanoid/human_vanguard_t2','humanoid/human_vanguard_t1','humanoid_leggings/human_vanguard_t1']}
paint=html[html.index('   function face'):html.index('   c.fillStyle=\'#ffe3ac')]
paint=paint.replace('(8+back*16)*4,32,32,32','(8+back*16)*hat.width/64,hat.width/8,hat.width/8,hat.width/8').replace('drawImage(outer,','drawImage(hat,')
page="""<!doctype html><html lang="vi"><meta charset="utf-8"><style>
body{background:#1e2026;color:#f8e5bf;margin:0;text-align:center;font-family:Segoe UI,sans-serif}h1{font:30px Georgia;margin:10px}header{margin-top:22px;letter-spacing:4px;color:#e2b56b;font-size:13px}section{display:flex;justify-content:center;gap:18px}article{background:radial-gradient(ellipse,#414554,#242731);border:1px solid #745738;width:540px}h2{font:21px Georgia;margin:14px 0 0}canvas{display:block;margin:auto;image-rendering:pixelated}footer{margin-top:14px;color:#dbcbb3}</style>
<header>ASHEN REALMS　 /　 HUMAN VANGUARD</header><h1>Giáp Sentinel · Mũ T2 và thân giáp T1</h1><section></section>
<footer>Đối chiếu UV ngoại tuyến　·　Hàng dưới ở chiều cao gần 210 px　·　Chưa chụp trong Minecraft</footer>
<script>""" + (here/'vanguard_study.js').read_text()+'\nconst data='+json.dumps(data)+""";
(async()=>{\nlet [coat,pants]=vanguard(1),[crown]=vanguard(2);if(location.hash===\x27#export\x27){document.body.dataset.ready="yes";document.body.textContent=[coat,pants,crown].map(x=>x.toDataURL()).join(" ");return;}
const [skin,badge,oldhat,old,oldleg]=await Promise.all(['human/male/Classic','human_vanguard','humanoid/human_vanguard_t2','humanoid/human_vanguard_t1','humanoid_leggings/human_vanguard_t1'].map(async key=>{let im=new Image;im.src=data[key];await im.decode();return im}));

let controls={};for(let k of ['head','chest','legs','feet'])controls[k]={checked:true};
for(let [label,hat,outer,inner] of [['01　/　Bản đã thử',oldhat,old,oldleg],['02　/　Bản vẽ lại',crown,coat,pants]]){
 let panel=document.createElement('article');panel.innerHTML='<h2>'+label+'</h2>';document.querySelector('section').appendChild(panel);
 for(let scale of [1,.5]){
 let el=document.createElement('canvas');el.width=540*scale;el.height=468*scale;panel.appendChild(el);
 const c=el.getContext('2d'),aw=4;c.scale(scale,scale);c.imageSmoothingEnabled=false;
 for(let back=0;back<2;back++){
 const mid=back?401:139,dx=back?-1:1;
 """+paint+"""
 }
 }
}
document.body.dataset.ready='yes';

})().catch(e=>document.body.textContent=String(e)+e.stack);</script></html>"""
p=out/'compare.html';p.write_text(page,'utf8')
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
 cmd=[r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless','--disable-background-networking','--disable-component-update','--no-first-run','--disable-sync','--host-resolver-rules=MAP * ~NOTFOUND','--user-data-dir='+tmp+'/chrome','--virtual-time-budget=5000']
 subprocess.run(cmd+['--window-size=1150,900','--screenshot='+str(out/'compare.png'),p.as_uri()],capture_output=True,timeout=20,check=True)
 dom=subprocess.run(cmd+['--dump-dom',p.as_uri()+'#export'],capture_output=True,timeout=20,check=True).stdout
 assert b'data-ready="yes"' in dom,dom[-250:]
 for name,b in zip(['humanoid_t1','leggings_t1','humanoid_t2'],re.findall(rb'data:image/png;base64,([a-zA-Z0-9+/=]+)',dom),strict=True):
  (out/(name+'.png')).write_bytes(base64.b64decode(b))

import io,zipfile,hashlib
from PIL import Image
with zipfile.ZipFile(here/'AshenRoyalRegalia.zip') as base,zipfile.ZipFile(out/'HumanVanguard-UV-study.zip','w',zipfile.ZIP_DEFLATED) as overlay:
 overlay.writestr('pack.mcmeta',json.dumps({'pack':{'pack_format':46,'description':'ASHEN • Human Vanguard T1/T2 UV study'}}))
 for kind,n in [('humanoid',1),('humanoid',2),('humanoid_leggings',1)]:
  name=f'assets/ashen/textures/entity/equipment/{kind}/sentinel/human_vanguard_t{n}.png'
  assert name in base.namelist()
  b=(out/((kind if kind=='humanoid' else 'leggings')+'_t'+str(n)+'.png')).read_bytes()
  im=Image.open(io.BytesIO(b))
  assert im.size==(512,256) and im.mode=='RGBA' and set(im.getchannel('A').getdata())=={0,255}
  if kind=='humanoid':
   assert not im.crop((78,102,114,128)).getbbox()
   assert all(im.crop(rect).getbbox() for rect in [(64,64,128,96),(160,160,224,256),(352,160,384,256),(32,226,64,256)])
  overlay.writestr(name,b)
with zipfile.ZipFile(out/'HumanVanguard-UV-study.zip') as z:assert z.testzip() is None and len(z.namelist())==4
assert hashlib.sha1((here/'AshenRoyalRegalia.zip').read_bytes()).hexdigest()=='b471da89c0ad4f8841c0372cfb0cf191c6b3fdcf'
print('UV study validated')

