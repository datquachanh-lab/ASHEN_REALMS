from pathlib import Path
import json, yaml, subprocess, re
root=Path(__file__).resolve().parents[2]
def read(k):
    return yaml.safe_load(subprocess.check_output(['git','show','8e9c0727119b4cce42716903985d58aa2031283b:design_workspace/M4_WORLDS_MAP_QUEST_LORE/config/m4_'+k+'.yml']).decode('utf8'))
worlds=read('worlds_regions')['worlds']
npcs=read('npcs_cities')['city_npcs']
cfg=yaml.safe_load((root/'src/main/resources/config/hunting_atlas.yml').read_text(encoding='utf8'))
themes=[
('valthera','Đá xám, gỗ thông, cờ xanh và vàng','Từ thành nhìn xuống vịnh. Dẫn đường qua rừng thông và bến cảng, rồi lên đèo tuyết. Dùng tháp canh làm mốc.','#467852'),
('sylvaris','Gỗ sẫm, lá rêu, đèn xanh ngọc','Thành trên tán cây. Dùng cầu treo nối các thân cây lớn, đường dưới rễ xuyên đầm bào tử. Để khoảng trống trên mặt đất cho đàn quái.','#20715b'),
('khaz_drumm','Đá sâu, đồng oxy hóa, lò nung màu hổ phách','Thành trong lòng núi. Một giếng lò trung tâm nối mỏ nhiệt với xưởng bánh răng, tường cổ ngữ dẫn xuống hầm.','#945126'),
('drakgor','Sa thạch đỏ, xương trắng, lều da','Từ trại bộ lạc băng qua cồn cát tới khe xương khổng lồ. Đặt cột cờ và giàn giáo báo trước sân săn.','#a26540'),
('noctharis','Gạch đá đen, mái tím, kính màu rượu vang','Tháp chuông nổi trên sương. Tách hai tuyến qua nghĩa địa và phố cổ, cùng dẫn tới giáo đường bị nguyền.','#634475'),
('draconis','Đá bazan, băng xanh, tro đỏ và trụ sét','Pháo đài rồng giữa sườn núi lửa và vách băng. Dùng cầu đá rộng nối các vùng nguyên tố, để trời mở trên đỉnh bão.','#8d423b'),
('aetherion','Thạch anh, lam ngọc, vàng sáng','Đảo sao nổi quanh đài quan sát vỡ. Dùng cầu ánh sáng và vành hoàng đạo dẫn tới nhật thực. Chừa sàn an toàn ở các điểm đáp.','#536da7')]
manifest=(root/'src/main/resources/config/mob_models.sha256').read_text().splitlines()
specs=json.loads((root/'src/main/resources/config/tower_mobs.json').read_text(encoding='utf8'))
heritage=(root/'src/main/java/com/ashenrealms/rpg/world/valthera/Heritage.java').read_text(encoding='utf8')
chapters=heritage.split('Race.')[1:]
quests=read('quests_progression')['racial_quests']
assert len(chapters)==len(quests)==7
for id,f in cfg.items():
    index=int(id[-1])
    q=quests[index-1]
    chapter=chapters[index-1]
    assert chapter.startswith(f"{q['race'].upper()},{index},{q['min_level']},{q['reward_gold']},")
    sites=re.findall(r'site\((-?\d+),(\d+),(-?\d+),"([A-Z_]+)","([^"]+)"\)',chapter)
    assert len(sites)==(1 if index==4 else 3)
    f['heritage']=dict(q,sites=[[int(x),int(y),int(z),m,title] for x,y,z,m,title in sites],
                       name=chapter.split('"')[1],honor=chapter.split('"')[3])
    slug,palette,route,color=themes[index-1]
    models=[line.split()[1] for line in manifest if int(line.split()[0])==index]
    assert len(models)==23
    f['sizes']={m:[max(7,specs[m]['width']),max(4,specs[m]['height'])] for m in models}
    f['species']={m:specs[m] for m in models}
    f.update(folder='floor_0'+str(index)+'_'+slug,palette=palette,route=route,color=color,models=models)
    w=worlds[id]
    f.update(title=w['display_name'],city=w['safe_city']['name'],npc=npcs[id])
    assert len(f['npc'])==6 and w['world_border_size']==2000
    assert all((p['pos'][0]-f['center'][0])**2+(p['pos'][2]-f['center'][2])**2<=120**2 for p in f['npc'])
html="""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ashen Realms · Bản đồ thi công M4</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:2vw;max-width:1480px;background:#101a20;color:#f4e4ca;font:15px/1.5 system-ui}
h1,h2{font-family:Georgia,serif;line-height:1.15;margin:.45em 0;color:#ffdb95}small{color:#efb769;letter-spacing:.14em}
main{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(360px,1fr);gap:2em}
select,button{background:#253741;padding:.6em;border:1px solid #897047;color:inherit;border-radius:5px;font:inherit}
button{cursor:pointer}button:hover{background:#415560}svg{display:block;background:#16252d;border:1px solid #8e754e;cursor:crosshair;width:100%;margin:12px 0}
text{fill:#fff2cc;paint-order:stroke;stroke:#14232b;stroke-width:5px;text-anchor:middle;font:bold 27px system-ui}
table{width:100%;border-collapse:collapse}td{padding:.42em .3em;vertical-align:top;border-bottom:1px solid #34424b}td:last-child{font-variant-numeric:tabular-nums}b,output{color:#ffd58b}em{font-style:normal;color:#91d7bb}p{margin:.5em 0}aside{position:sticky;top:12px;align-self:start}
#fields input{min-width:0;width:100%;padding:.38em .15em;color:#ffe7c9;background:#132029;border:1px solid #776446;border-radius:4px;font:14px system-ui}
#fields table{table-layout:fixed;text-align:center}#fields button{padding:.35em}#fields tr.active{background:#574125}
#edit summary{cursor:pointer;color:#ffd58b;padding:.4em 0}#fields th{font-size:13px}
@media(max-width:900px){main{display:block}aside{position:static}}
</style>
<small>ASHEN REALMS　/　M4　·　ĐỀ XUẤT THI CÔNG</small>
<h1>Bản đồ phân khu</h1>
<details><summary style="cursor:pointer;color:#ffd58b">Nexus · Quảng trường 7 cổng</summary>
<p>Mỗi tầng dùng một thư mục world riêng. Tọa độ trên các tầng có thể trùng nhau. Đừng ghép các tầng cạnh nhau hoặc chồng theo Y.</p>
<p><strong>NPC Nexus</strong> · Chừa nền đặc Y 99 và hai khối không khí phía trên. Hướng dẫn (0, −10), thợ rèn (22, −8), chợ (−22, −8), kho bang (−18, 18), sứ giả (0, 24), lưu trữ (0, −30), dẫn cổng (0, 38) theo X, Z. Để trống bục trung tâm ở Z −32. <a href="NEXUS.md">Chức năng từng vị trí</a>.</p>
<p><strong>Thợ rèn từng tầng</strong> · Nhấp phải để kiểm tra nhiệm vụ. Giữ Shift và nhấp phải để mở Lò Rèn.</p>
<p>Tại world_nexus, người dẫn cổng đứng ở (0, 100, 38). Điểm đáp từ Valthera ở (0, 100, 44). Xây hàng cổng phía nam ở Z 50, chân Y 100. Nền mỗi cổng 3 × 3 khối vàng tại Y 99. Chừa lòng cổng rộng 3, cao ít nhất 4 khối. Đặt khung bên ngoài phần nền này. Không tạo cổng Nether.</p>
<p><strong>Eternal Nexus · Cổng kết truyện</strong> nằm riêng phía bắc tại (0, 100, −50). Trong world_eternal_nexus, đặt điểm đáp tại (0, 100, 0) trên một khối vàng và cổng về tại (0, 100, 24) trên nền vàng 3 × 3. Đây là tọa độ chân. Không đặt quái từ bảy tầng tại đây.</p>
<p><strong>Hội đồng</strong> · Đặt sáu bục đọc sách ở world_nexus, Y 100, Z −24, X lần lượt −15, −9, −3, 3, 9, 15. Đặt bốn bục kết truyện ở world_eternal_nexus, Y 100, Z −12, X lần lượt −9, −3, 3, 9. <a href="COUNCIL.md">Tên và thứ tự từng bục</a>.</p>
<p><strong>Danh vọng</strong> · Tại world_nexus đặt bảy bục đọc sách ở Y 100, Z −32. Từ tây sang đông đặt biển theo thứ tự tầng 1–7 tại X −18, −12, −6, 0, 6, 12, 18. Chừa hai lối đi hai bên bục giữa tới cổng kết truyện. <a href="REPUTATION.md">Nguyên liệu và biển hướng dẫn</a>.</p>
<div id="plaza" style="display:flex;gap:6px;overflow:auto;padding:.6em 0"></div>
<p>Bảy cổng tại Nexus dẫn tới bảy world độc lập. Mỗi cổng cần nền vàng 3 × 3, tâm ở Y 99 và Z 50. Điểm đáp khi trở về là khối vàng đơn (0, 99, 44). Chừa hai khối trống phía trên. Cổng cần được bật riêng trong sandbox. Màu vật liệu và đường đi dưới đây là đề xuất xây dựng.</p></details>
<section id="theme"></section>
<main><aside>
<select id="floor"></select> <button id="all">Toàn tầng</button> <button id="town">Thành & NPC</button>
<svg id="map" viewBox="-1000 -1000 2000 2000"></svg>
<output id="pos"></output>
<p>Bắc ↑ −Z　·　Đông → +X　·　Mỗi ô lưới <b id="step"></b> khối.</p>
<p>Số 1–6 chỉ các mốc /ashen hunt. Vòng xanh là thành. B1–B4 là lãnh địa mini boss. G là Guardian. Vùng nền tối để làm đường, cảnh quan và điểm nghỉ. Khu săn không lấn vào các vòng riêng.</p>
<p>Đây là sơ đồ tọa độ, chưa khảo sát cao độ trên bản đồ Đạt xây. Khung 2.000 × 2.000 tạm lấy gốc 0,0. Tọa độ Y là vị trí chân, mặt sàn ở Y−1.</p>
</aside><section><p id="landing" style="color:#ffd58b"></p>
<details open><summary id="ancestry" style="cursor:pointer;color:#98e9f6"></summary><div id="ancestrySites"></div></details>
<div id="edit">
<details id="sites"><summary style="cursor:pointer;color:#ffd58b">Valthera · Chỉnh vị trí NPC và đấu trường</summary>
<p>Chọn mốc, bấm trên bản đồ để lấy X/Z, nhập Y tại chân. Những thay đổi chỉ ở trong trang này.</p>
<select id="site"></select>
<p>X <input type="number" id="ex" style="width:65px"> Y <input type="number" id="ey" style="width:60px"> Z <input type="number" id="ez" style="width:65px"></p>
<button id="apply">Đặt mốc</button>
</details>
<details id="fields"><summary id="fieldTitle">Vẽ sáu bãi săn</summary>
<p>Chọn Vẽ ở một hàng, bấm hai góc đối diện trên bản đồ hoặc nhập tọa độ. Tính cả khối ở hai đầu. Mỗi cạnh dài ít nhất 96 khối.</p>
<p>Áp dụng sẽ thay toàn bộ sáu bãi mặc định của tầng đang chọn. Tên loài và tỉ lệ giữ nguyên. Bản nháp từng tầng chỉ giữ đến khi đóng trang. Để trở về mặc định trên server, cất riêng tệp tương ứng khi sandbox đã dừng.</p>
<div id="ranges"></div>
<p><button id="useFields">Áp dụng sáu bãi</button> <button id="resetFields">Dùng lại bãi mặc định</button></p>
<output id="fieldStatus" role="status">Đang dùng bãi mặc định. Bảng dưới dạng bản nháp.</output>
</details>
<p><button id="save">Xuất valthera-layout.yml</button></p>
<p><output id="status"></output></p>
<p>Gửi tệp tọa độ cùng bản đồ. Chưa cần cài plugin khi xây. Kiểm tra lại cao độ tại chỗ trước khi đưa vào sandbox.</p>
</div><div id="info"></div><div id="roster"></div></section></main>
<script>
const data=Object.values(__DATA__),el=id=>document.getElementById(id),map=el('map'),floor=el('floor');
function chooseWorld(i){floor.selectedIndex=i;switchFields();draw()}
el('plaza').innerHTML=data.map((f,i)=>'<button style="flex:1;border-top:5px solid '+f.color+'" onclick="chooseWorld('+i+')">T'+(i+1)+' · X '+((i-3)*12)+'<br>'+f.title.split(' ')[0]+'</button>').join('');
floor.innerHTML=data.map((f,i)=>'<option>Tầng '+(i+1)+' · '+f.title+'</option>').join('');
__HUNTS__
let survey;
const colors=['#366654','#457468','#644e59','#796053','#314d68','#42496f'];
let zoom=false;
function draw(town=false){
zoom=town;el('sites').hidden=!!floor.selectedIndex;
const f=data[floor.selectedIndex], [x,y,z]=f.center, [gx,gy,gz]=f.arena,s=town?0.15:1;
el('theme').innerHTML='<article style="border-left:6px solid '+f.color+';padding-left:16px;margin:1em 0"><h2>'+f.title+' · Cấp '+f.levels.join('–')+'</h2><code>'+f.folder+'</code> · '+f.palette+'<p>'+f.route+'</p><details><summary style="cursor:pointer;color:#ffd58b">23 model độc quyền của tầng này</summary>'+f.models.map(m=>'<code>'+m+'.bbmodel</code>').join('<br>')+'</details></article>';
map.setAttribute('viewBox',town?[x-150,z-150,300,300].join(' '):'-1000 -1000 2000 2000');
let a='',rows=[],zones=[];
survey=huntSurvey(f);
function label(x,z,t){a+='<text x="'+x+'" y="'+z+'" style="font-size:'+s*27+'px;stroke-width:'+s*5+'px">'+t+'</text>'}
function disk(x,z,r,fill,c){a+='<circle cx="'+x+'" cy="'+z+'" r="'+r+'" fill="'+fill+'" stroke="'+c+'" stroke-width="'+2*s+'"/>'}
function sector(i,start,end,inner,outer){
const pt=(r,t)=>[x+r*Math.cos(t),z+r*Math.sin(t)].join(',');
a+='<path fill="'+colors[i]+'" d="M'+pt(inner,start)+' L'+pt(outer,start)+' A'+outer+','+outer+' 0 0 1 '+pt(outer,end)+' L'+pt(inner,end)+' A'+inner+','+inner+' 0 0 0 '+pt(inner,start)+' Z"/>';
}
if(f.hunt_boxes){
f.hunt_boxes.forEach(([l,t,r,b],i)=>{
a+='<rect x="'+l+'" y="'+t+'" width="'+(r-l+1)+'" height="'+(b-t+1)+'" fill="'+colors[i]+'"/>';
zones.push('X '+l+'…'+r+' · Z '+t+'…'+b);
});
}else{
if(!floor.selectedIndex){
for(let [i,left,top,right,bottom] of [[0,-100,-180,40,60],[1,-240,-180,-100,60],[2,-100,60,60,260],[3,-260,60,-100,260]]){
a+='<rect x="'+left+'" y="'+top+'" width="'+(right-left)+'" height="'+(bottom-top)+'" fill="'+colors[i]+'"/>';
zones.push('X '+left+'…'+(right-1)+' · Z '+top+'…'+(bottom-1));
}
}else{
for(let i=0;i<4;i++){let q=[-1,0,2,1][i];sector(i,q*Math.PI/2,(q+1)*Math.PI/2,...f.rings[i>>1]);zones.push(['Đông Bắc','Đông Nam','Tây Bắc','Tây Nam'][i]+' · '+f.rings[i>>1].join('–'))}
}
sector(4,Math.PI,1.5*Math.PI,...f.rings[2]);sector(5,1.5*Math.PI,2*Math.PI,...f.rings[2]);
zones.push('Bắc · phía tây tâm · 520–860','Bắc · phía đông tâm · 520–860');
}
disk(x,z,125,'#21303c','#80ad99');disk(x,z,120,'#22514d','#83d9ad');disk(gx,gz,f.radius,'#802b41','#ffab98');
const step=town?20:100;el('step').textContent=step;
for(let k=-1000;k<=1000;k+=step)a+='<path stroke="#fcf3cf" opacity=".14" stroke-width="'+s+'" d="M-1000 '+k+'h2000 M'+k+' -1000v2000"/>';
if(!town){
label(x,z,'Thành');label(gx,gz+8,'G');
survey.points.forEach((p,i)=>{if(p){disk(p[0]+.5,p[1]+.5,21,'#122b34','#ffda87');label(p[0]+.5,p[1]+9,i+1)}});
}else f.npc.forEach((n,i)=>{let [a,b,c]=n.pos;disk(a,c,1.4,'#ffd58b','#fff');label(a,c-2.5,'N'+(i+1))});
function clearance(id){
const [side,h]=f.sizes[id];
const rally=floor.selectedIndex>=3 && id===f.guardian?'<br><strong>Đăng ký · '+gx+', '+f.arena[1]+', '+(gz-Math.floor(f.species[id].width/2)-7)+'</strong><br>Chừa sân chờ 9 × 9 phía bắc, nối với tâm bằng đường bằng phẳng.':'';
const stoneZ=gz-(floor.selectedIndex>=3?Math.floor(f.species[id].width/2)+7:8);
const entry=id===f.guardian?'<br><strong>Tháp Vô Tận · khối sàn</strong><br>'+gx+', '+(gy-1)+', '+stoneZ+'<br>Hắc diện thạch khóc, ngang mặt sàn. Chừa khối thường bên cạnh cho trận tiêu chuẩn.':'';
return '<br><em>Sàn '+side+' × '+side+' · cao '+h+'</em>'+rally+entry
}
const plan={lane:'Đường lao thẳng, lối né hai bên',hook:'Lối lùi và vòng tránh kéo',ring:'Vòng đồng tâm tránh chấn động',sky:'Khoảng trời mở, tránh đạn',pounce:'Đường né chéo, chừa tầm nhảy',orbit:'Vành ngoài chạy vòng'};
Object.entries(f.lairs).forEach(([name,pt],i)=>{
const [a,b,c]=pt,t=f.territories[name];
disk(a,c,t.radius,'#915131','#ffca7e');label(a,c+8,'B'+(i+1));
rows.push(['B'+(i+1)+' · '+name.split('_').slice(1).join(' '),pt.join(', ')+'<br><b>R '+t.radius+'</b> · '+plan[t.shape]+clearance(name)])
});
if(!floor.selectedIndex && town){disk(95,212,1.5,'#f5e4c8','#ff9800');label(95,209,'Về Nexus')}
if(floor.selectedIndex>0 && town){disk(0,84,1.5,'#f5e4c8','#ff9800');label(0,80,'Về Nexus')}
const heritage=f.heritage;
el('ancestry').textContent=heritage.name+' · '+heritage.race.replace('_',' ')+' · Cấp '+heritage.min_level;
const marks=new Map();
const trail=heritage.sites.map(([u,v,w,m,t],i)=>{
 const key=u+','+w;
 if(!marks.has(key))marks.set(key,{u,w,n:[]});
 marks.get(key).n.push(i+1);
 return '<tr><td>H'+(i+1)+' · '+t+'</td><td>'+[u,v,w].join(', ')+'<br><code>'+m+'</code></td></tr>'
});
for(const {u,w,n} of marks.values()){
 disk(u,w,town?1.7:7,'#85efff','#082c4d');
 if(town || n[0]!==1)label(u,w-(town?3:14),'H'+n.join('/'));
}
const alpha=heritage.race==='beastfolk'?'Săn Mammoth Brute một mình, không hồi HP. ':'';
el('ancestrySites').innerHTML='<table>'+trail.join('')+'</table><p>'+alpha+'Quay về H1 nhận '+heritage.reward_gold+' vàng · '+heritage.honor+'. Tọa độ tính tại khối tương tác, không tính tại chân.</p>';
map.innerHTML=a;
if(!floor.selectedIndex){
const [wx,wy,wz]=f.npc.find(n=>n.id==='npc_world_01_waystone').pos;
el('landing').textContent='Dawnwatch · Đặt 1 khối vàng tại X '+wx+', Y '+(wy-1)+', Z '+wz+'. Để trống ô Y '+wy+' và '+(wy+1)+' ngay trên khối. Chừa lối đi tới người giao nhiệm vụ.';
el('landing').textContent+=' Cổng về Nexus có tâm (95, 66, 212), nền vàng 3 × 3 ở Y 65.';
}else if(floor.selectedIndex===1){
el('landing').textContent='Aethelgard · Cổng số 2 ở Nexus (−24, 100, 50). Tại Sylvaris đặt điểm đáp trên khối vàng (0, 69, 0), để trống Y 70 và 71. Cổng về Nexus có nền vàng 3 × 3 tâm (0, 69, 84). Để lối đi vòng qua cổng tới Faelar ở Z 92.';
}else if(floor.selectedIndex===2){
el('landing').textContent='Ironhearth Hold · Cổng số 3 ở Nexus (−12, 100, 50). Đặt khối vàng (0, 61, 0), để trống Y 62 và 63. Cổng về Nexus có nền vàng 3 × 3 tâm (0, 61, 84). Chừa lối đi vòng qua cổng tới Torin ở Z 92.';
}else if(floor.selectedIndex===3){
el('landing').textContent='Sunfang · Cổng số 4 ở Nexus (0, 100, 50). Đặt khối vàng (0, 65, 0), để trống Y 66 và 67. Cổng về Nexus có nền vàng 3 × 3 tâm (0, 65, 84). Chừa lối đi vòng qua cổng tới Bloodhorn Sentinel ở Z 92.';
}else {
const n=floor.selectedIndex+1,y=f.center[1],guard=f.npc.find(n=>n.id.endsWith('_gatekeeper'));
el('landing').textContent=f.city+' · Cổng số '+n+' ở Nexus ('+((n-4)*12)+', 100, 50). Đặt khối vàng ở (0, '+(y-1)+', 0), để trống Y '+y+' và '+(y+1)+'. Cổng về Nexus có nền vàng 3 × 3 tâm (0, '+(y-1)+', 84). Chừa lối đi vòng qua cổng tới '+guard.name+' ở Z 92.';
}
function table(rows){return '<table>'+rows.map(r=>'<tr><td>'+r.join('</td><td>')+'</td></tr>').join('')+'</table>'}
el('info').innerHTML='<h2>'+f.city+'</h2><p>Tâm '+f.center.join(', ')+' · bảo vệ 120 · ngắt truy đuổi 125 khối</p><h2>Khu săn · /ashen hunt</h2>'+table(f.zones.map((r,i)=>[(i+1)+' · '+r.name+'<br><b>'+(survey.points[i]?'X '+survey.points[i][0]+' · Z '+survey.points[i][1]:'Chưa có mốc')+'</b>',zones[i]+'<br><em>'+f.species[r.elite].name+' · '+r.elite_pct+'%</em>']))+'<p>Khoảng cách tính từ tâm thành. Phần giao nhau ưu tiên khu Bắc. Chừa hành lang 18–44 khối để quái có chỗ xuất hiện.</p><h2>Bãi trùm · X, Y, Z</h2>'+table([...rows,['G · '+f.guardian.split('_').slice(1).join(' '),f.arena.join(', ')+' · R '+f.radius+clearance(f.guardian)]])+'<p>Sàn và chiều cao là khoảng trống dự kiến tại tâm theo kích thước model đứng xoay, tối thiểu 7 × 7 × 4. Chừa thêm đường chạy, khoảng vung chiêu và lối né. Không đặt lửa, nước, cột hay đe ngay điểm sinh. R là bán kính quỹ đất, không yêu cầu san phẳng cả vòng.</p><h2>Vị trí NPC dự kiến</h2>'+table(f.npc.map((n,i)=>['N'+(i+1)+' · '+n.name,n.pos.join(', ')]));
function card(id){
 const m=f.species[id];
 const label={NORMAL:'Thường',ELITE:'Tinh anh',MINI_BOSS:'Mini boss',WORLD_GUARDIAN:'Guardian'}[m.tier];
 return '<details style="border-top:1px solid #65533f;padding:.45em 0"><summary style="cursor:pointer">'+m.name+' · '+label+'</summary><small style="overflow-wrap:anywhere">'+id+'</small>'+table([['Cấp',m.minLevel===m.maxLevel?m.minLevel:m.minLevel+'–'+m.maxLevel],['HP · Poise',m.hp+' · '+m.poise],['Công · Giáp · Kháng',m.damage+' · '+m.defense+' · '+m.resistance],['XP · Vàng',m.xp+' · '+m.goldMin+'–'+m.goldMax],['Sàn × cao',m.width+' × '+m.width+' × '+m.height]])+'</details>';
}
el('roster').innerHTML='<h2>23 model riêng của tầng</h2><p>Chọn khu rồi mở từng loài để xem chỉ số gốc và khoảng trống tối thiểu. Loài thường có thể sống ở nhiều khu trong cùng tầng.</p>'+f.zones.map(z=>'<details><summary style="cursor:pointer;color:#ffd58b">'+z.name+'</summary>'+[...z.normal,z.elite].map(card).join('')+'</details>').join('')+Object.keys(f.lairs).map(card).join('')+card(f.guardian);
el('pos').textContent='Rê chuột trên bản đồ để đọc tọa độ.';
}
map.onpointermove=e=>{let p=new DOMPoint(e.clientX,e.clientY).matrixTransform(map.getScreenCTM().inverse());el('pos').textContent='X '+Math.floor(p.x)+'　 Z '+Math.floor(p.y)+'　·　'+survey.describe(Math.floor(p.x),Math.floor(p.y))};
floor.onchange=()=>chooseWorld(floor.selectedIndex);el('all').onclick=()=>draw();el('town').onclick=()=>draw(true);draw();
__EDITOR__
</script>"""
html=html.replace('__HUNTS__',(root/'tools/m4/map_hunts.js').read_text(encoding='utf8'))
editor=(root/'tools/m4/map_editor.js').read_text(encoding='utf8')
(root/'review/m4/MAP_BUILDER.html').write_text(html.replace('__EDITOR__',editor).replace('__DATA__',json.dumps(cfg,ensure_ascii=False).replace('</','<\\/')),encoding='utf8')
