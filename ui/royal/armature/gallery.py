"""Local catalog viewer. Crops only generated GPU boards, no external assets or scripts."""
from houses import *
from html import escape
import shutil
dest=root/'review/scale-04b/regalia/armature/houses'
if '--inlay' in sys.argv:
    from filigree import dest as out
    dest=dest.parent/out.name
    dest.mkdir(exist_ok=True)
    (dest/'mixed').mkdir(exist_ok=True)
    for f in (out/'mixed').iterdir():shutil.copyfile(f,dest/'mixed'/f.name)
result=out/'results'
for file in [*(f'{r}_{g}.png' for r in races for g in ('MALE','FEMALE')),'views.csv']:
    shutil.copyfile(result/file,dest/file)
def buttons(k,items):
    return '<div id="'+k+'">'+''.join(f'<button type="button" data-i="{i}" aria-pressed="{str(i==0).lower()}">{escape(item)}</button>' for i,item in enumerate(items))+'</div>'
page="""<!doctype html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Ashen Realms · Giáp Sentinel</title>
<style>
*{box-sizing:border-box}body{background:#090e19;color:#ffedd0;margin:auto;padding:24px 3vw;max-width:1520px;font:16px/1.55 system-ui}h1,h2{font:normal clamp(25px,4vw,46px) Georgia,serif;margin:6px 0 12px}h2{font-size:24px}header,footer{padding:14px 0;border-block:1px solid #876b44}header,small{color:#efbf70;letter-spacing:3px}button{background:#161f30;border:1px solid #4c5363;color:#dedfea;border-radius:4px;cursor:pointer;padding:9px 15px;margin:3px;font:inherit}button[aria-pressed=true]{background:#f7cf87;color:#321c10;border-color:#fff1c3}button:hover{border-color:#f8ce8a}nav{margin:18px 0}nav>div{margin:6px 0}#strip{display:grid;grid-template-columns:repeat(7,minmax(140px,1fr));overflow-x:auto;border:1px solid #967342;background:#0f1929}canvas{display:block;width:100%;height:auto;image-rendering:pixelated}p,footer{color:#bec7d7}a{color:#f5d69c}#art{display:block;width:100%;max-width:1260px;margin:15px auto}summary{cursor:pointer;color:#f7cf87}#strip canvas:hover{outline:1px solid #c6a062;outline-offset:-1px}#focus{max-width:360px}section{display:flex;flex-wrap:wrap;gap:28px;padding:15px 0;align-items:center}article{flex:1;min-width:210px}button:focus-visible{outline:3px solid #8fbcff}
</style>
<header>ASHEN REALMS &nbsp; / &nbsp; M3</header>
<h1>Giáp Sentinel</h1>
<p>7 tộc × 4 lớp nhân vật × 7 bậc. Chọn tộc và lớp để so sánh. Chọn một bậc để xem gần.</p>
<nav>"""+buttons("race",[x.replace('_',' ').title() for x in races])+buttons("gender",["Nam · Classic","Nữ · Slim"])+buttons("role",s.roles)+"""</nav>
<h2 id="title" aria-live="polite"></h2><div id="strip"></div>
<section><canvas id="focus" width=180 height=330></canvas><article>"""+buttons("tier",['T'+str(i) for i in range(1,8)])+"""
<h2 id="piece"></h2><p id="desc"></p>
<p>Nam và nữ dùng chung bộ giáp. Ảnh cho thấy hai dáng tay Classic và Slim trên hai nhân vật.</p>
<a id="direct">Mở bảng đủ 28 bộ của tộc này</a></article></section>
<details><summary>Xem cả bốn lớp nhân vật</summary><img id=art alt="Bảng giáp"></details>
<footer>Dựng GPU ngoại tuyến · Java 1.21.4 · Chưa xác minh trực tiếp bằng F5 · RELEASE HOLD</footer>
<script>
const races=RACES,roles=ROLES;
const descriptions=['Thép phân lớp, ngôi sao trên ngực và vai bọc kim loại.','Mũ trùm có viền, dây đeo chéo và họa tiết mũi tên.','Miện nhọn, tinh thể hình thoi và lớp vải mang màu chủ đạo của tộc.','Giáp mặt có khe thoáng, khiên ngực và vai nhiều tầng.'];
const state={race:0,gender:0,role:0,tier:0},id=x=>document.getElementById(x);
let sequence=0;
function select(k,i){state[k]=i;for(const b of id(k).children)b.setAttribute('aria-pressed',+b.dataset.i===i);show()}
for(const k in state)for(const b of id(k).children)b.onclick=()=>select(k,+b.dataset.i);
function show(){
const current=++sequence,{race,gender,role,tier}=state,src=races[race]+'_'+(gender?'FEMALE':'MALE')+'.png';
const label=id('race').children[race].textContent+' · '+roles[role];
id('title').textContent=label+' · '+id('gender').children[gender].textContent;
id('piece').textContent=label+' · T'+(tier+1);
id('desc').textContent=descriptions[role]; id('direct').href=src;
const image=new Image();image.onload=()=>{if(sequence!==current)return;
id('art').src=src;id('strip').replaceChildren();
for(let i=0;i<7;i++){
const c=document.createElement('canvas');c.width=180;c.height=330;c.onclick=()=>select('tier',i);
c.setAttribute('aria-label',label+' T'+(i+1));c.style.cursor='zoom-in';
c.getContext('2d').drawImage(image,180*i,330*role,180,330,0,0,180,330);id('strip').append(c);
if(i===tier)id('focus').getContext('2d').drawImage(c,0,0);
}};image.src=src}
show()
</script></html>""".replace('RACES',json.dumps(races)).replace('ROLES',json.dumps(s.roles))
if '--inlay' in sys.argv:
    page=page.replace('<details>',"""<h2>T6 → T7 · Nâng từng món</h2>
<p>Từ trái sang phải, xuất phát với bộ T6 rồi lần lượt nâng mũ, áo, quần và giày. Hàng trên nhìn từ trước, hàng dưới nhìn từ sau. Đây là chuỗi dựng thử độc lập với giao dịch Lò Rèn.</p>
<div style="overflow:auto"><div style="max-width:900px;min-width:720px;margin:auto"><img id=front style="width:100%" alt="Mặt trước"><img id=rear style="width:100%" alt="Mặt sau"></div></div>
<details>""").replace("const label=id", """const mix='mixed/'+races[race]+'_'+roles[role].toLowerCase()+'_'+(gender?'FEMALE':'MALE')+'_';
id('front').src=mix+'0.png';id('rear').src=mix+'1.png';
const label=id""")
(dest/'index.html').write_text(page,encoding='utf-8')