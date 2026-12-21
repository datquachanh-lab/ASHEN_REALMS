from trail_release import *
from PIL import Image
m=read(out/'manifest.json')
data=[]
for n,prefix,titles in [(6,'draco',['Cổng lò rèn','Mắt canh đèo','Hàm rồng','Lò trong khe núi','Đèo băng']), (7,'sky',['Tinh bàn','Cửa sao','Cánh nhật quang','Tinh bàn phương bắc','Cửa sao phía đông'])]:
    floor=m['floors'][str(n)]
    paths=[Path('.runtime_sandbox')/(prefix+'world'+v)/'trail4' for v in ['04','05']]
    cams=read(paths[0]/'cameras.json')
    assert cams==read(paths[1]/'cameras.json')
    for i,(key,cam) in enumerate(cams.items()):
        base=str(n)+'-'+key
        data.append(dict(n=n,title=titles[i],pos=floor['sites'][i][:3],cam=cam,key=base))
        for v,path in enumerate(paths,4):
            for time in ('','-night'):
                src=path/key/('view'+time+'.png')
                with Image.open(src) as im:assert im.size==(800,450)
                shutil.copyfile(src,out/(base+'-'+str(v)+time+'.png'))
(out/'index.html').write_text("""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Đường lên đỉnh · Ashen Realms</title>
<style>
body{margin:0 auto;padding:4vw 4%;max-width:1150px;background:#101718;color:#f7eddd;font:16px/1.55 system-ui}small,a{color:#efc78c}small{letter-spacing:.15em}h1{font:clamp(34px,6vw,65px) Georgia;margin:8px 0 20px}button{padding:10px 14px;background:#233031;border:1px solid #475455;border-radius:7px;color:inherit;cursor:pointer;font:inherit}button[aria-pressed=true]{background:#f2cb8d;color:#251a12}nav{display:flex;gap:6px;flex-wrap:wrap;margin:12px 0}figure{margin:14px auto;position:relative;overflow:hidden;border-radius:9px}img{display:block;width:100%}#old{position:absolute;inset:0;clip-path:inset(0 0 0 100%)}input{width:100%;accent-color:#f0c48a;margin:12px 0}footer,p{color:#b3c4bf}aside{display:flex;justify-content:space-between;align-items:center}h2{margin:6px 0}a{display:inline-block;margin:6px 16px 8px 0}
</style><small>ASHEN REALMS　/　M5　/　V5</small><h1>Đường lên đỉnh</h1>
<a id="walk" href="walk.html">Tra đường đến bãi săn và boss →</a><nav id="floors"></nav><nav id="stops"></nav><aside><h2 id="name"></h2><button id="night">Xem ban đêm</button></aside>
<figure><img id="fresh" alt="Đường V5"><img id="old" alt="Đường V4"></figure>
<aside><b>← V4 · Trước</b><span id="xyz"></span><b>V5 · Sau →</b></aside>
<input aria-label="Tỷ lệ ảnh mới" type="range" min="0" max="100" value="100" id="mix">
<p>Đẩy thanh sang trái để xem bản cũ. Ba điểm đầu dẫn đến Guardian. Hai điểm sau nằm trên tuyến săn sâu và đường đến mini boss. Tọa độ chỉ tâm cổng.</p>
<footer>Ảnh dựng từ dữ liệu khối ở tầm mắt. Ánh sáng mô phỏng. Paper đã kiểm khối và đường đi sau restart. Chưa kiểm bằng client. ZIP chứa region cho 9 thế giới, dùng trên bản sao trống cùng cấu hình NPC V4. RELEASE HOLD.<br>
<a id="single">Tải riêng tầng đang xem · V5</a><a href="Ashen-9-worlds-Summit.zip">9 thế giới · ZIP</a><a href="README.md">Kiểm tra Paper</a><a href="manifest.json">SHA-256 & vùng sửa</a><a href="../arrival01/Town-V4-layouts.zip">Bố trí NPC</a><a href="../summits.html" id="city">Thành và bãi săn V4</a></footer>
<script>
const all="""+json.dumps(data,ensure_ascii=False)+""";
const el=k=>document.getElementById(k)
let n=location.hash==="#7"?7:6,k=2,night=false
function tabs(target,names,idx,pick){el(target).replaceChildren(...names.map((x,i)=>{let b=document.createElement('button');b.textContent=x;b.setAttribute('aria-pressed',i===idx);b.onclick=()=>{pick(i);draw()};return b}))}
function draw(){let group=all.filter(x=>x.n===n),d=group[k]
tabs('floors',['06　Draconis · Drakari','07　Aetherion · Seraphim'],n-6,i=>n=6+i)
tabs('stops',group.map(x=>x.title),k,i=>k=i)
el('single').href=n===7?'floor_07_aetherion-V5.zip':'floor_06_draconis-V5.zip'
el('name').textContent=d.title;el('xyz').textContent=d.pos.join(' / ')
el('walk').href='walk.html#'+n
el('city').href='../summits.html#'+n
el('night').textContent=night?'Xem ban ngày':'Xem ban đêm'
for(let [id,v] of [['fresh',5],['old',4]])el(id).src=d.key+'-'+v+(night?'-night':'')+'.png'
}
el('night').onclick=()=>{night=!night;draw()}
el('mix').oninput=e=>el('old').style.clipPath='inset(0 0 0 '+e.target.value+'%)'
draw()</script></html>""",encoding='utf8')
print(m['sha256'])
