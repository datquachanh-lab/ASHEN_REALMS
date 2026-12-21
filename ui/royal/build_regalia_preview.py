"""Generate a standalone front/back UV inspection sheet, without launching a client."""
from pathlib import Path
import base64,json,zipfile
here=Path(__file__).resolve().parent
assets=here.parents[1]/'src/main/resources'
def uri(b):return 'data:image/png;base64,'+base64.b64encode(b).decode()
data={}
for p in sorted((assets/'r4').glob('*/*/*.png')):
    data['/'.join(p.relative_to(assets/'r4').with_suffix('').parts)]=uri(p.read_bytes())
assert len(data)==28
for p in sorted((assets/'r4_badges').glob('*.png')):
    data[p.stem]=uri(p.read_bytes())
assert len(data)==56
with zipfile.ZipFile(here/'AshenRoyalRegalia.zip') as z:
    for n in z.namelist():
        if n.startswith('assets/ashen/textures/entity/equipment/') and n.endswith('.png'):
            data[n.split('/')[-3]+'/'+Path(n).stem]=uri(z.read(n))
assert len(data)==448
html="""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Regalia · Xưởng thử giáp</title><style>
*{box-sizing:border-box}body{margin:0;background:#161824;color:#efe8d9;font:16px/1.5 "Segoe UI",sans-serif}main{max-width:1120px;margin:auto;padding:24px}
h1,h2{font-family:Georgia,serif;color:#ffe3ac;margin:0}small{letter-spacing:.18em;color:#e8be72}
header{border-bottom:1px solid #937440;margin-bottom:18px;padding-bottom:16px}
section{display:flex;gap:16px;flex-wrap:wrap}aside{background:#282936;border:1px solid #514738;padding:18px;border-radius:8px;flex:1 1 230px}
select{background:#121520;border:1px solid #705d3e;color:#ffedca;padding:6px;font:inherit;border-radius:4px}
label{display:flex;align-items:center;justify-content:space-between;gap:4px;margin:10px 0}input{accent-color:#edc170}hr{border:0;border-bottom:1px solid #514738}
figure{flex:3 1 520px;text-align:center;margin:0;min-width:0;background:radial-gradient(ellipse,#373c50,#1c1f2b);border-radius:8px;padding:10px}
canvas{width:100%;max-width:660px;image-rendering:pixelated}footer,figcaption{font-size:14px;color:#c1bed1}footer{margin-top:14px}
</style><main><header><small>ASHEN REALMS　/　REGALIA　/　M3.5</small><h1>Xưởng thử giáp</h1>Mô phỏng UV ngoại tuyến · Chưa xác minh góc nhìn F5 trong Minecraft</header>
<section><aside><h2>Nhân vật</h2><div id="choices"></div><hr><h2>Trang bị</h2><div id="gear"></div></aside>
<figure><canvas width="660" height="500"></canvas><figcaption id="caption"></figcaption></figure></section>
<footer>Kiểm tra mặt trước và sau trên dáng đứng thẳng. Hình ghép lớp UV có thể khác trò chơi ở mép giáp, chiều sâu, ánh sáng và chuyển động. Bậc hiển thị áp dụng cho các món được chọn. Không thay đổi nhân vật trong game.</footer></main>
<script>
const data=DATA_HERE;
const c=document.querySelector('canvas').getContext('2d'),$=id=>document.getElementById(id);
const controls={};
function choice(id,title,options){
 const l=document.createElement('label'),el=document.createElement('select');
 controls[id]=el;l.append(title,el);
 for(let opt of options) el.add(new Option(opt[1],opt[0]));
 $('choices').append(l);
}
choice('race','Tộc',['Human','High Elf','Dwarf','Drakari','Beastfolk','Umbrakin','Seraphim'].map(n=>[n.toLowerCase().replace(' ','_'),n]));
choice('gender','Giới tính',[['male','Nam'],['female','Nữ']]);
choice('arms','Dáng tay',[['Classic','Classic'],['Slim','Slim']]);
choice('role','Hệ',['Vanguard','Ranger','Arcanist','Warden'].map(n=>[n.toLowerCase(),n]));
choice('tier','Bậc',[1,2,3,4,5,6,7].map(n=>[n,'T'+n]));
for(let [id,name] of Object.entries({head:'Mũ',chest:'Giáp thân',legs:'Giáp chân',feet:'Giày'})){
 const l=document.createElement('label'),el=document.createElement('input');
 el.type='checkbox';el.checked=true;controls[id]=el;l.append(name,el);$('gear').append(l);
}
let serial=0;
async function draw(){
 const tick=++serial;
 const {race,gender,arms,role,tier}=Object.fromEntries(Object.entries(controls).map(([k,v])=>[k,v.value]));
 const key=race+'_'+role,suffix=key+'_t'+tier;
 const [skin,badge,outer,inner]=await Promise.all([race+'/'+gender+'/'+arms,key,'humanoid/'+suffix,'humanoid_leggings/'+suffix].map(async id=>{
   const img=new Image();await new Promise((ok,fail)=>{img.onload=ok;img.onerror=fail;img.src=data[id]});return img;
 }));
 if(tick!==serial)return;
 c.imageSmoothingEnabled=false;c.clearRect(0,0,660,500);
 const aw=arms==='Slim'?3:4;
 for(let back=0;back<2;back++){
   const mid=back?493:167,dx=back?-1:1;
   c.fillStyle='#10121e';c.beginPath();c.ellipse(mid,442,113,12,0,0,Math.PI*2);c.fill();
   function face(im,u,v,w,h,x,y,pad=0,mirror=false){
     const factor=im.width/64,wide=(w+pad*2)*13;
     c.save();c.translate(mid+x*13*dx,18+(y-pad)*13);if(mirror)c.scale(-1,1);
     c.drawImage(im,(u+back*(w+4))*factor,v*factor,w*factor,h*factor,-wide/2,0,wide,(h+pad*2)*13);c.restore();
   }
   for(let j=0;j<2;j++){
     const pad=j*.25;
     face(skin,20,20+j*16,8,12,0,8,pad);
     if(j&&!back)c.drawImage(badge,mid-52,18+8.25*13,104,65);
     face(skin,44,20+j*16,aw,12,-4-aw/2,8,pad);
     face(skin,36+j*16,52,aw,12,4+aw/2,8,pad);
     face(skin,4,20+j*16,4,12,-2,20,pad);
     face(skin,j?4:20,52,4,12,2,20,pad);
   }
   if(controls.legs.checked)face(inner,20,20,8,12,0,8,.5);
   for(let i of [-1,1]){
     if(controls.legs.checked)face(inner,4,20,4,12,i*2,20,.5,i===1);
     if(controls.feet.checked)face(outer,4,20,4,12,i*2,20,1,i===1);
   }
   if(controls.chest.checked){
     face(outer,20,20,8,12,0,8,1);
     for(let i of [-1,1])face(outer,44,20,4,12,i*6,8,1,i===1);
   }
   for(let j=0;j<2;j++)c.drawImage(skin,(8+back*16+j*32)*8,64,64,64,mid-52-j*6.5,18-j*6.5,104+j*13,104+j*13);
   if(controls.head.checked)c.drawImage(outer,(8+back*16)*4,32,32,32,mid-65,5,130,130);
   c.fillStyle='#ffe3ac';c.textAlign='center';c.font='bold 20px Georgia';c.fillText(back?'Mặt sau':'Mặt trước',mid,482);
 }
 $('caption').textContent=['race','role','tier'].map(k=>controls[k].selectedOptions[0].text).join('   /   ');
 document.body.dataset.ready='yes';
}
document.addEventListener('change',draw);draw();
</script></html>"""
(here/'Regalia.html').write_text(html.replace('DATA_HERE',json.dumps(data,separators=(',',':'))),encoding='utf8')
