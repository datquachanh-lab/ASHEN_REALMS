"""Publish a local map index with paired day and night views for an audited floor."""
from pathlib import Path
from hashlib import sha256
from html import escape
import json,sys,zipfile

def publish(root,out,number):
    d=json.loads(Path('review/m4/grade-book.json').read_bytes())['floors'][number-1]
    title=d['name']
    assert number in (2,3,4,5,6,7)
    city,detail,origin=('Aethelgard','Tán rừng',[-95,85]) if number==2 else ('Ironhearth Hold','Mỏ chữ Y',[-115,51])
    proof=json.loads((root/'paper.json').read_bytes())
    qa=json.loads((root/(title.lower()+'-qa.json')).read_bytes())
    assert all(proof['post'][k]==qa[k] for k in proof['post'])
    assert len(proof['zones'])==6
    rows=[('court','C',city,d['city'][::2],'Thành'),('gate','G','Cổng về',d['back'][::2],'Cổng')]
    for i,area in enumerate(d['zones'],1):
        rows.append(('zone'+str(i),str(i),area['name'],area['center'],f"Cấp {area['low']}–{area['high']} · Tinh anh {area['elite_pct']}%"))
    for i,a in enumerate(d['minis'],1):
        rows.append(('B'+str(i),'B'+str(i),a['name'],a['boss'][::2],'Mini boss'))
    rows.extend([('warden','W',d['guardian']['name'],d['guardian']['center'][::2],'Guardian'),('canopy','T',detail,origin,'Toàn cảnh')])
    if number==4:
        rows[0]=('court','C','Trại Huyết Giác',[0,0],'Thành')
        rows[13]=('canopy','T','Hẻm núi hai bờ',[-100,-136],'Toàn cảnh')
        rows.extend([('water','S','Bậc xuống sông',[14,59],'Lối lên cầu'),('span','D','Trống chiến',[2,74],'Đầu cầu'),('zul','Z','Xưởng xương của Zul',[32,-18],'Thợ rèn')])
    if number==5:
        rows[0]=('court','C','Quảng trường chuông đêm',[0,0],'Thành')
        rows[13]=('canopy','T','Phố vòng và ngõ tắt',[114,123],'Toàn cảnh')
        rows.extend([('clock','H','Tháp chuông',[0,-86],'Cổng bắc'),('abbey','A','Nhà nguyện Seraphina',[-32,-18],'Tu viện'),('corvus','R','Lò rèn thánh tích',[32,-18],'Corvus')])
        if (root/'shadow.json').exists():
            rows[0]=('court','C','Lãnh địa Umbrakin',[0,0],'Thành')
            rows[14]=('clock','H','Ấn Bóng Đêm',[0,-86],'Cổng bắc')
    if number>=6:
        sky=number==7
        rows[0]=('court','C','Điện hoàng đạo' if sky else 'Song thành hỏa long',[0,0],'Thành')
        rows[13]=('canopy','T','Đảo và cầu' if sky else 'Sống núi',[-113,116],'Toàn cảnh')
        rows.extend([('entry','E','Trục chính',[0,0],'Quảng trường'),('left','L','Solis' if sky else 'Vaelor',[-32,-18],'Nhiệm vụ'),('right','R','Aurel' if sky else 'Ignis',[32,-18],'Thợ rèn')])
        if 'quarter0' in json.loads((root/'views/cameras.json').read_bytes()):
            names=('Thư viện thiên giới','Nhà sân trong','Vườn nước','Đài thiên văn') if sky else ('Lò rèn','Nhà trọ','Kho trứng rồng','Tháp canh')
            for k,label in enumerate(names):
                key='quarter'+str(k)
                cam=json.loads((root/'views/cameras.json').read_bytes())[key]
                rows.append((key,str(k+1),label,[int(cam[3]-.5),int(cam[5]-.5)],'Phố Seraphim' if sky else 'Phố Drakari'))
    underground=number==3 and (root/'cutaway.npz').exists()
    if underground:
        rows[13]=('canopy','T','Cầu ray phía tây',[-130,78],'Vận tải')
        rows.extend([('entry','E','Sân giao quặng',[0,0],'Thành'),('tracks','R','Ga xe quặng',[-3,-22],'Đường đôi'),('mine','M','Gương khai thác',[4,-91],'Lò ngang')])
    revised=number==2 and (root/'before/view.png').exists()
    if revised:
        rows[0]=('court','C','Cây Thế Giới · Aethelgard',[5,-52],'Thành')
        rows.extend([('plaza','P','Dưới vòm rễ',[0,0],'Quảng trường'),('moon','M','Đài trăng',[6,-66],'Phía bắc'),('lantern','L','Phố đèn trên rễ',[66,-9],'Xóm nhà cây')])
    files=['anvil/'+title+'-Regions.zip',title+'-Frame.zip','tiles/tiles.json','anvil/verified.json',(title.lower()+'-qa.json'),'paper.json','spawns.tsv','views/cameras.json','features.json','relief.png','districts.png']
    if (root/'shadow.json').exists():files.append('shadow.json')
    if (root/'quest-walk.json').exists():files.append('quest-walk.json')
    pics={name+'/'+s:root/'views'/name/('view'+s+'.png') for name,*_ in rows for s in ('','-night')}
    assert all(f.is_file() for f in pics.values())
    out.mkdir(parents=True,exist_ok=False)
    if revised:
        for s in ('','-night'):
            (out/('before'+s+'.png')).write_bytes((root/'before'/('view'+s+'.png')).read_bytes())
        files.append('polish.json')
    for f in files:
        src=root/f
        (out/src.name).write_bytes(src.read_bytes())
    for token,p in pics.items():(out/(token.replace('/','')+'.png')).write_bytes(p.read_bytes())
    assert sha256((out/(title+'-Regions.zip')).read_bytes()).hexdigest()==qa['regions_zip']
    buttons=[]
    for i,(key,code,label,(x,z),desc) in enumerate(rows):
        if (revised or underground or number>=4) and i>=14:continue
        buttons.append(f'<button data-id="{i}" style="left:{(1250+x)/25}%;top:{(1250+z)/25}%" title="{escape(label)}" aria-label="{escape(label)}">{code}</button>')
    html="""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sylvaris · Ashen Realms</title><style>
*{box-sizing:border-box}body{margin:0;background:#101f21;color:#ece6cf;font:16px/1.5 system-ui}main{max-width:1460px;margin:auto;padding:3vw}
h1,h2{font:500 clamp(28px,3vw,50px) Georgia,serif;margin:0 0 15px}h2{font-size:30px}header{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap}
section{display:grid;grid-template-columns:4fr 6fr;gap:3vw;align-items:center}aside{position:relative}img{display:block;width:100%;border:1px solid #887443}
small,a{color:#e2bf79}button,select{background:#193334;color:#e6e6cb;border:1px solid #987e48;border-radius:6px;padding:8px;font:inherit;cursor:pointer}
aside button{position:absolute;transform:translate(-50%,-50%);padding:0;border-radius:50%;width:26px;height:26px;font:bold 12px system-ui}
aside button:hover,button[aria-pressed=true]{background:#ffce71;color:#12252c}nav{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin:15px 0}
select{max-width:100%;flex:1}footer{color:#b3c9bf;border-top:1px solid #46625c;padding:12px 0;margin-top:20px}a{padding-right:16px}
@media(max-width:800px){section{display:flex;flex-direction:column-reverse}aside,article{width:100%}aside button{width:22px;height:22px}}
</style><main><header><div><small>ASHEN REALMS　/　TẦNG 02</small><h1>Sylvaris · Tán rừng và đường rễ</h1></div><span>2.500 × 2.500 khối · Bắc ↑</span></header>
<section><aside><img src="relief.png" alt="Địa hình Sylvaris nhìn từ trên xuống">BUTTONS</aside><article>
<small id="desc"></small><h2 id="place"></h2><a id="zoom"><img id="vista" alt=""></a>
<nav><button id="prev" aria-label="Trước">←</button><select aria-label="Chọn địa điểm" id="list"></select><button id="next" aria-label="Sau">→</button><button id="mode">Ban đêm</button></nav>
</article></section><footer>Chọn điểm trên bản đồ hoặc dùng phím ← →. Nhấn ảnh để xem bản lớn. Ảnh Vista dựng từ khối, ánh sáng và vật liệu xấp xỉ.<p>
<a href="relief.png">Địa hình</a><a href="Sylvaris-Regions.zip">Region</a><a href="Sylvaris-Frame.zip">Schematic</a><a href="paper.json">Đối soát Paper</a></p></footer></main>
<script>
const rows=ROWS,el=id=>document.getElementById(id),pins=[...document.querySelectorAll('aside button')];
let index=12,night=false;
function render(n){
index=(n+rows.length)%rows.length;
const [key,code,name,[x,z],tag]=rows[index];
el('place').textContent=name;el('desc').textContent=tag+' · X '+x+' / Z '+z;
el('vista').alt=name;el('zoom').href=el('vista').src=key+(night?'-night':'')+'.png';
el('list').value=index;el('mode').textContent=night?'Xem ban ngày':'Xem ban đêm';
pins.forEach((b,i)=>b.setAttribute('aria-pressed',String(index===i)))}
rows.forEach((r,i)=>{el('list').add(new Option(r[2],i));if(pins[i])pins[i].onclick=()=>render(i)});
el('list').onchange=e=>render(+e.target.value);el('mode').onclick=()=>{night=!night;render(index)};
el('prev').onclick=()=>render(index-1);el('next').onclick=()=>render(index+1);
document.onkeydown=e=>{if(e.target.tagName==='SELECT')return;if(e.key==='ArrowLeft')render(index-1);if(e.key==='ArrowRight')render(index+1)};
render(index)
</script></html>"""
    html=html.replace('Sylvaris',title).replace('TẦNG 02',f'TẦNG {number:02d}').replace('Tán rừng và đường rễ',d['theme'])
    if revised:
        html=html.replace('let index=12,night=false;',"""let index=0,night=false,old=false;
const compare=el('compare');
compare.onclick=()=>{old=!old;render(0)};""").replace('</nav>','<button id="compare">Xem bản 04</button></nav>').replace("el('vista').alt=name;", """if(index!==0)old=false;
compare.hidden=index!==0;compare.textContent=old?'Xem Cây Thế Giới':'Xem bản 04';
if(old)el('place').textContent='Aethelgard · Bản 04';
el('vista').alt=el('place').textContent;""").replace("src=key+","src=(old?'before':key)+").replace('Chọn điểm trên bản đồ','Chọn góc trong danh sách, chọn điểm trên bản đồ')
    if underground:
        html=html.replace('let index=12','let index=15').replace('Chọn điểm trên bản đồ','Bản đồ đã bóc mái đá. Chọn điểm hoặc chọn góc từ danh sách').replace('<nav><button id="prev"',"""<nav><button onclick="render(0)">Toàn thành</button><button onclick="render(14)">Sân giao quặng</button><button onclick="render(15)">Ga xe</button><button onclick="render(16)">Trong hầm</button></nav><nav><button id="prev" """)
        if len(rows)==21:
            nav=''.join(f'<button onclick="render({k})">{rows[k][2]}</button>' for k in range(17,21))
            html=html.replace('<nav><button id="prev"',f'<nav>{nav}</nav><nav><button id="prev"')
    if number==4:
        html=html.replace('let index=12','let index=0').replace('#101f21','#271613').replace('#193334','#4b2820').replace('#b3c9bf','#edd0ac')
        html=html.replace('<nav><button id="prev"',"""<nav><button onclick="render(0)">Thành</button><button onclick="render(1)">Cổng thú</button><button onclick="render(14)">Bờ sông</button><button onclick="render(15)">Trống chiến</button><button onclick="render(16)">Thợ rèn</button></nav><nav><button id="prev" """)
        if len(rows)==21:
            nav=''.join(f'<button onclick="render({k})">{rows[k][2]}</button>' for k in range(17,21))
            html=html.replace('<nav><button id="prev"',f'<nav>{nav}</nav><nav><button id="prev"')
    if number==5:
        html=html.replace('let index=12','let index=0').replace('#101f21','#191626').replace('#193334','#332d45').replace('#b3c9bf','#d7cdeb')
        html=html.replace('<nav><button id="prev"',"""<nav><button onclick="render(0)">Thành</button><button onclick="render(1)">Nhật thực</button><button onclick="render(14)">Tháp chuông</button><button onclick="render(15)">Nhà nguyện</button><button onclick="render(16)">Corvus</button></nav><nav><button id="prev" """)
        if len(rows)==21:
            nav=''.join(f'<button onclick="render({k})">{rows[k][2]}</button>' for k in range(17,21))
            html=html.replace('<nav><button id="prev"',f'<nav>{nav}</nav><nav><button id="prev"')
        if (root/'shadow.json').exists():
            rows[0]=('court','C','Lãnh địa Umbrakin',[0,0],'Thành')
            rows[14]=('clock','H','Ấn Bóng Đêm',[0,-86],'Cổng bắc')
    if number>=6:
        html=html.replace('let index=12','let index=0').replace('#101f21','#121d34' if sky else '#291511').replace('#193334','#273b53' if sky else '#492824')
        html=html.replace('<nav><button id="prev"',"""<nav><button onclick="render(0)">Thành</button><button onclick="render(1)">Cổng</button><button onclick="render(14)">Sân</button><button onclick="render(15)">Nhiệm vụ</button><button onclick="render(16)">Thợ rèn</button></nav><nav><button id="prev" """)
        if len(rows)==21:
            nav=''.join(f'<button onclick="render({k})">{rows[k][2]}</button>' for k in range(17,21))
            html=html.replace('<nav><button id="prev"',f'<nav>{nav}</nav><nav><button id="prev"')
    if (root/'shadow.json').exists():
        html=html.replace('index=0,night=false','index=0,night=true').replace('Tháp chuông','Ấn Bóng Đêm').replace('Phố vòng và ngõ tắt','Lãnh địa Umbrakin')
    if number==3:html=html.replace('#101f21','#211b1a').replace('#193334','#463028').replace('#b3c9bf','#d3c1ad')
    (out/'index.html').write_text(html.replace('BUTTONS',''.join(buttons)).replace('ROWS',json.dumps(rows,ensure_ascii=False)),encoding='utf8')
    with zipfile.ZipFile(out/(title+'-Atlas.zip'),'x',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(out.iterdir()):
            if p.suffix in ('.html','.png','.json','.tsv'):z.write(p,p.name)
        for suffix in ('Regions','Frame'):
            f=title+'-'+suffix+'.zip'
            z.write(out/f,f)
    with zipfile.ZipFile(out/(title+'-Atlas.zip')) as z:assert z.testzip() is None
    print('atlas',len(rows),len(pics))
if __name__=='__main__':publish(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 2)
