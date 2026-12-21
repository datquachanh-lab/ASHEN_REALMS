"""Overlay the approved offline geometry with level routes and the packaged XP curve."""
from pathlib import Path
import hashlib, json, math, subprocess, re, sys, zipfile, yaml
root=Path(__file__).resolve().parents[2]
src=Path(sys.argv[1])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='44b2b383bdfdef4a590a298a49e3354d6c438a9afbd6d7e5621953759d4490dc'
text=src.read_text(encoding='utf8')
base=root/'.runtime_sandbox/m4_strength'
jar=base/'target/AshenRPG.jar'
assert hashlib.sha256(jar.read_bytes()).hexdigest()=='fdc4a2797c63015f5cb8ba70a6c82ecef86e22e2495395d98039d5350899f75c'
with zipfile.ZipFile(jar) as z:
    atlas=yaml.safe_load(z.read('config/hunting_atlas.yml'))
    items=yaml.safe_load(z.read('config/items.yml'))
    labels={v['id']:v['display-name'] for v in items['materials']+items['stones']}
    rows=json.loads(z.read('config/terrain_v4.json'))
    for name in ('hunting_atlas.yml','valthera.yml','valthera_balance.yml','tower_mobs.json'):
        with zipfile.ZipFile(root/'.runtime_sandbox/m4_boss_hud/target/AshenRPG.jar') as prev:
            assert z.read('config/'+name)==prev.read('config/'+name)
book=json.loads((root/'.runtime_sandbox/m4_fieldguide/rolls.json').read_text(encoding='utf8'))
xp=[0]+[int(x) for x in subprocess.check_output(['java','-cp',jar,root/'tools/m4/FarmCurve.java'],text=True).splitlines()]+[0]
assert len(xp)==51
def band(a,b):return str(a) if a==b else f'{a}–{b}'
rates=[]
for i,r in enumerate(rows):
    f=r['floor']
    zone=atlas[f'world_{f:02d}']['zones'][i%6]
    assert r['elite']==zone['elite']
    def average(key):return sum(book[n]['mob'][key] for n in zone['normal'])/4
    gain,forecast={},{}
    keys=[f'mat_floor_{2*f-1:02d}',f'mat_floor_{2*f:02d}',f'stone_t{min(f,6)}']
    for lv in range(r['low'],r['high']+1):
        total=weight=0
        expected=dict.fromkeys(keys,0.0)
        for key in [*zone['normal'],zone['elite']]:
            info=book[key]
            patch=next(p for p in info['patches'] if p['index']==i%6+1)
            assert info['floor']==f and patch['name']==zone['name']
            assert [patch['gate'][k] for k in ['x','z']]==r['gate']
            assert (patch['low'],patch['high'])==(r['low'],r['high'])
            assert patch['weight']==(zone['elite_pct']*400 if key==zone['elite'] else 10000-zone['elite_pct']*100)
            if key==zone['elite']:elite=patch
            levels=range(patch['min'],patch['max']+1)
            weight+=patch['weight']
            for l in levels:
                award=info['rewards'][str(info['factors'][str(l)][lv-1])]
                total+=patch['weight']*award['xp']/len(levels)
                assert set(award['items'])==set(keys)
                for item,(pct,lo,hi) in award['items'].items():
                    expected[item]+=patch['weight']*pct*(lo+hi)/(2*len(levels))
        assert weight==40000
        forecast[lv]=[[labels[k],round(expected[k]/weight,3)] for k in keys]
        gain[lv]=total/weight if lv<50 else 0
    rates.append(dict(name=zone['name'],floor=f,zone=i%6+1,low=r['low'],high=r['high'],xp=gain,loot=forecast,
          gate=r['gate'],center=r['center'],elite=book[r['elite']]['mob']['name'],normal=average('xp'),
          minElite=elite['min'],maxElite=elite['max'],pct=zone['elite_pct']))
assert len(rates)==42
columns=root/'.runtime_sandbox/m4_columns'
binary=columns/'target/AshenRPG.jar'
assert hashlib.sha256(binary.read_bytes()).hexdigest()=='3d3cc6680bf337191b0759c1cb78b60580764b081d6c7fc20511d7f271774c49'
with zipfile.ZipFile(binary) as new, zipfile.ZipFile(jar) as old:
    for name in old.namelist():
        if name.startswith('config/'):assert new.read(name)==old.read(name), name
libs=columns/'play/server/libraries'
cp=';'.join(map(str,[binary,libs/'com/google/code/gson/gson/2.11.0/gson-2.11.0.jar',libs/'org/yaml/snakeyaml/2.2/snakeyaml-2.2.jar']))
cells=json.loads(subprocess.check_output(['java','-cp',cp,root/'tools/m4/HuntCells.java',root/'review/m4/terrain-v4'],text=True))
assert len(cells)==42
for r,spans in zip(rows,cells):
    assert all(abs(x-r['center'][0])<160 and abs(z-r['center'][1])<160 for x,z in r['polygon'])
    assert any(z==r['center'][1] and x<=r['center'][0]<=end for z,x,end in spans)
import csv
pace=[{k:float(v) for k,v in r.items()} for r in csv.DictReader(
    (root/'review/m4/hunt-pace.tsv').read_text(encoding='utf8').splitlines(),delimiter='\t')]
assert len(pace)==48 and len({(x['strategy'],x['seconds'],x['floor']) for x in pace})==48
text=text.replace('PHƯƠNG ÁN BỐ CỤC V4','V4 · LỘ TRÌNH FARM').replace('Lv. đề xuất','Cấp bãi V4')
text=re.sub('<p class="sub">.*?</p>','<p class="sub">Bản quy hoạch V4 và cấu hình sandbox tùy chọn. Chưa xây địa hình. Mỗi tầng là một thế giới riêng, chuyển tầng qua cổng. Dùng /ashen hunt để tra cặp bãi phù hợp khi bật V4.</p>',text,count=1)
text=text.replace('chưa phải luật spawn','chỉ áp dụng với cấu hình V4').replace('Nếu được duyệt áp dụng sau này, kiểm','Khi dựng map, kiểm')
text=text.replace('</style>','''#route{margin:22px 0;padding:22px;border:1px solid #a79161;background:#202e30}
h1,h2{font-family:Cambria,'Times New Roman',serif;letter-spacing:normal}
#route select,#route a{font:inherit;color:#ffda95;background:#172022;padding:8px;border:1px solid #8d754b}
#route article a{display:inline-block;max-width:100%}#route dl{display:grid;grid-template-columns:1fr auto;margin:6px 0 16px;gap:5px}#route dt,#route dd{margin:0;padding:3px 0;border-bottom:1px solid #355052}#route dd{color:#ffda95;font-variant-numeric:tabular-nums}
#route h2{margin:14px 0}#route .choices{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:14px}
#route article{padding:16px;border-left:3px solid #92d7b6;background:#142122}
#route article h3{margin:0;color:#ffda95}#route p{line-height:1.6}#route small{color:#d0c9b8}
#route .links{display:flex;align-items:center;gap:12px;flex-wrap:wrap}#route .links a{text-decoration:none}
.floor tr.on{background:#31554c} .floor tr.on td:first-child{border-left:3px solid #f6d290}
#pace{margin-top:18px;border-top:1px solid #806c47;padding-top:14px}
#pace summary{cursor:pointer;color:#ffda95;font-weight:bold}
#pace .links{margin:16px 0}#pace select{max-width:100%}
#paceRows{display:grid;gap:10px;margin:16px 0}
#paceRows>div{display:grid;grid-template-columns:8em 1fr;gap:4px 12px;align-items:center}
#paceRows strong{grid-row:span 2;font-size:14px}
#paceRows .active strong{color:#ffda95;text-decoration:underline;text-underline-offset:4px}
#paceRows span{display:grid;grid-template-columns:1fr 5em;align-items:center;text-align:right;font-variant-numeric:tabular-nums}
#paceRows i{height:9px;width:var(--w);background:#edbd79}
#paceRows span+span i{background:#80d8c3}
#paceRows span+span,.later{color:#80d8c3}
#paceRows span:first-of-type,.now{color:#edbd79}
@media(max-width:560px){#route{padding:12px}#paceRows>div{grid-template-columns:1fr;gap:3px}#paceRows strong{grid-row:auto}}
</style>''')
route="""<section id="route"><div class="links"><label>Cấp nhân vật <select id="lv"></select></label>
<a id="go">Đến sơ đồ tầng</a><a href="FIELD_GUIDE.html">Tra model và vật liệu</a></div>
<h2 id="title"></h2><div id="choices" class="choices"></div><p id="next"></p>
<small>Ước lượng từ 0 XP, đã tính hệ số chênh cấp từng loài, đánh một mình, hạ mọi quái gặp theo tỷ lệ tinh anh của bãi. Chưa tính nhiệm vụ, tổ đội, sự kiện, thời gian hồi và thời gian di chuyển. Vật liệu là kỳ vọng thống kê khi giữ nguyên cấp và phân bố quái, không bảo đảm số lượng mỗi lượt. Chọn một trong hai bãi cùng cấp, không cần dọn cả hai. Tinh anh có thể mạnh hơn người vừa vào bãi.</small></section>"""
panel="""<details id="pace"><summary>So sánh thời gian farm cả bộ kiếm và giáp · 7 tầng</summary>
<div class="links"><label>Hạ một quái thường trung bình <select id="speed"><option value="3">3 giây</option><option value="6" selected>6 giây</option><option value="10">10 giây</option></select></label>
<label>Mốc so sánh <select id="quantile"><option value="50">Trung vị</option><option value="90">P90 · mẫu 90/100</option></select></label></div>
<div class="links"><b class="now">A · Đủ giáp T7 ở tầng 6</b><b class="later">B · Hoàn thiện ở tầng 7 nếu thiếu đá</b></div>
<div id="paceRows"></div><p id="totals" aria-live="polite"></p>
<small>Mô phỏng solo từ đầu hành trình, cùng nâng kiếm trước. Thanh biểu diễn số phút farm quái thường và tinh anh trên cả tầng, gồm chờ sinh quái trong một khu đang hoạt động. Không tính thời gian đánh boss, di chuyển, tranh bãi hay rèn đồ. Tốc độ hạ quái là giả định. Mỗi mốc lấy riêng từ 100 hành trình, không cộng các trung vị từng tầng.</small></details>"""
text=text.replace('</nav>','</nav>'+route.replace('</section>',panel+'</section>'),1)
script="""<script>
const rates=@@R@@,xp=@@X@@,get=id=>document.getElementById(id);
for(let i=1;i<=50;i++)get('lv').add(new Option(i,i));
const paceData=@@PACE@@;
function drawPace(floor){
 const sec=+get('speed').value,metric='minutes'+get('quantile').value;
 const minutes=(s,f)=>paceData.find(r=>r.seconds===sec&&r.strategy===s&&r.floor===f)[metric];
 const max=Math.max(...paceData.filter(r=>r.seconds===sec&&r.floor<=7).map(r=>r[metric]));
 const time=v=>Math.round(v).toLocaleString('vi-VN')+' phút';
 get('paceRows').innerHTML=['Valthera','Sylvaris','Khazrund','Drak’Gor','Noctharis','Draconis','Aetherion'].map((name,i)=>
 '<div class="'+(floor===i+1?'active':'')+'"><strong>'+(i+1)+' · '+name+'</strong>'+[0,1].map(s=>{
 const v=minutes(s,i+1);return '<span aria-label="Phương án '+(s?'B':'A')+' '+time(v)+'"><i style="--w:'+100*v/max+'%"></i>'+time(v)+'</span>'
 }).join('')+'</div>').join('');
 get('totals').textContent='Cả hành trình · A '+time(minutes(0,8))+' · B '+time(minutes(1,8));
}
get('speed').onchange=get('quantile').onchange=()=>drawPace(rates.find(x=>x.low<=+get('lv').value&&+get('lv').value<=x.high).floor);
function refresh(){
 const lv=+get('lv').value, pair=rates.filter(x=>x.low<=lv&&lv<=x.high),a=pair[0];
 const range=(x,y)=>x===y?x:x+'–'+y;
 get('title').textContent='Tầng '+a.floor+' · Bãi '+a.zone+' và '+(a.zone+1)+' · Cấp '+range(a.low,a.high);
 get('go').href='#t'+a.floor;
 drawPace(a.floor);
 get('choices').innerHTML=pair.map(z=>'<article><h3>'+z.zone+'. '+z.name+'</h3><p>Lối vào X/Z '+z.gate.join(', ')+' · Tâm '+z.center.join(', ')+'<br>'+z.elite+' · Cấp '+range(z.minElite,z.maxElite)+' · '+z.pct+'%</p><b>'+(lv===50?'Đã đạt trần cấp':('Khoảng '+Math.ceil(xp[lv]/z.xp[lv])+' lượt hạ quái lên cấp '+(lv+1)))+'</b><p>Trung bình mỗi 100 lượt hạ ở cấp này</p><dl>'+z.loot[lv].map(([name,n])=>'<dt>'+name+'</dt><dd>'+n.toLocaleString("vi-VN",{maximumFractionDigits:2})+'</dd>').join("")+'</dl><p><a href="FIELD_GUIDE.html#f'+z.floor+'-z'+z.zone+'-l'+lv+'">Xem 5 loài và vật liệu của bãi '+z.zone+' →</a></p></article>').join('');
 const next=rates.filter(x=>x.low===a.high+1);
 get('next').textContent=(lv<50?'Cần '+xp[lv].toLocaleString('vi-VN')+' XP cho cấp kế tiếp. ':'')+(a.zone===5?(lv===50?'Ưu tiên nguyên liệu và Guardian cuối tháp.':'Hoàn tất nhiệm vụ, kiểm tra điều kiện Guardian và mở cổng trước khi chuyển tầng.'):'Từ cấp '+(a.high+1)+' chuyển sang '+next.map(x=>x.name).join(' hoặc ')+'.');
 document.querySelectorAll('.floor').forEach((section,i)=>section.querySelectorAll('table:first-of-type tbody tr').forEach((row,j)=>row.classList.toggle('on',i+1===a.floor&&j+1>=a.zone&&j<=a.zone)));
}
get('lv').onchange=refresh;refresh();
</script>""".replace('@@R@@',json.dumps(rates,ensure_ascii=False)).replace('@@X@@',json.dumps(xp))
overlay=(root/'tools/m4/spawn_overlay.html').read_text(encoding='utf8').replace('@@CELLS@@',json.dumps(cells,separators=(',',':')))
text=text.replace('</body>',script.replace('@@PACE@@',json.dumps(pace))+overlay+'</body>')
assert text.count('id="route"')==1
(root/'review/m4/FARM_ROUTE_V4.html').write_text(text,encoding='utf8')
print([(lv,[math.ceil(xp[lv]/r['xp'][lv]) for r in rates if r['low']<=lv<=r['high']]) for lv in [1,3,8,9,23,30,38,43,49]])
