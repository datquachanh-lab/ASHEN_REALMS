"""Build a self-contained Valthera encounter calculator from the three Core configs."""
import json
from pathlib import Path
import yaml

root = Path(__file__).resolve().parents[2]
def load(name):
    return yaml.safe_load((root / 'src/main/resources/config' / (name+'.yml')).read_text(encoding='utf8'))

world, balance, ai = map(load, ['valthera', 'valthera_balance', 'valthera_behaviour'])
boss_doc=json.loads((root/'review/m4/boss-spec.json').read_text(encoding='utf8'))
assert boss_doc['revision']==ai['revision']
design=boss_doc['design']
bosses={m['mob_id']:m for m in design['minibosses']+[design['world_guardian']]}
spawn = world['spawn']['dynamic_spawn']
regions = [r['normal_pool'] for r in world['world']['wild_regions'] if 'normal_pool' in r]
assert len(regions) == 2 and set(regions[0]+regions[1]) == set(spawn['pools']['NORMAL'])
rows = []
for key, stats in balance['species'].items():
    mob = world['mobs'][key]
    profile = ai['profiles'].get(key)
    kind = mob['tier']
    assert bool(profile) == (kind in ('NORMAL','ELITE'))
    move = profile['movement'] if profile else bosses[key]
    loot = {r['item']:r for r in world['loot'][mob['loot_table_id']]['rolls']}
    rolls = [[stats[k],loot[k]['min_qty'],loot[k]['max_qty']] for k in ('mat_floor_01','mat_floor_02','stone_t1')]
    rows.append(dict(id=key,name=mob['display_name'],kind=kind,hp=stats['hp'],atk=stats['damage'],bear=key=='valthera_armored_warbear',
                     low=mob['level_min'],high=mob['level_max'],xp=mob['stats']['xp_reward'],
                     gold=[mob['stats']['gold_min'],mob['stats']['gold_max']],
                     defense=stats['def'],res=stats['res'],poise=move['poise'],
                     walk=move.get('walk_speed',stats['speed']),run=move.get('run_speed'),
                     zone=next((n for n,pool in enumerate(regions) if key in pool),-1),
                     colossus=key=='valthera_wardstone_colossus',
                     liveMini=key in ('valthera_armored_warbear','valthera_crimson_executioner','valthera_wardstone_colossus','valthera_gilded_warhound'),
                     rolls=rolls,skills=[s['name'] for s in profile['skills']] if profile else []))
assert len(rows)==23 and sum(len(r['skills']) for r in rows)==24
data = dict(zones=load("hunting_atlas")["world_01"]["zones"],rows=rows,party=design['dynamic_boss_scaling_blueprint'],weights=spawn['tier_weights_pct'],density=balance['density_pct'],
            rules=world['rules']['anti_farm_level_diff_multipliers'],sizes=[len(r) for r in regions])
page = """<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Valthera · Sổ tay săn quái</title>
<style>
*{box-sizing:border-box}body{background:#201818;color:#f8eacb;margin:4vw auto;width:94%;max-width:1380px;font:15px/1.55 system-ui}
h1{font: bold clamp(32px,5vw,58px) Georgia;margin:10px 0}small{letter-spacing:3px;color:#ebbf76}
section{display:flex;gap:14px;flex-wrap:wrap;margin:22px 0}label{flex:1;min-width:154px;color:#efd7a9}
select{display:block;width:100%;margin-top:6px;background:#372728;color:white;padding:10px;border:1px solid #90673d;border-radius:5px;font:inherit}
article{overflow:auto;max-height:68vh;border:2px solid #b48a56;border-radius:6px;background:#faeacd}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;color:#49352d;font-size:14px}
th,td{text-align:right;padding:10px 8px;white-space:nowrap;border-bottom:1px solid #d8bc8f}
th{position:sticky;top:0;background:#53352b;color:#ffebbd;z-index:2}
:first-child:is(td,th){text-align:left;position:sticky;left:0}
th:first-child{z-index:3}td:first-child{background:inherit}tr{background:#faeacd}tr:nth-child(even){background:#f4ddba}tr:hover{background:#ffcf78}
i{display:block;font:12px/1.5 system-ui;color:#774c30}strong{color:#ffc86f}p{max-width:100ch}
</style>
<small>ASHEN REALMS　 /　 M4　 ·　 WORLD 01</small>
<h1>Valthera · Sổ tay săn quái</h1>
<p>12 loài thường, 6 tinh anh và 5 trùm. Khi bật giao tranh trong sandbox, cả bốn mini boss có thể xuất hiện. Fallen Guardian không thuộc nhóm sinh ngẫu nhiên.</p>
<section>
<label>Khu vực<select id="zone"></select></label>
<label>Quái ở gần<select id="count"></select></label>
<label>Cấp người chơi so với quái<select id="delta"><option value="0">Ngang cấp</option><option value="-1">Thấp hơn 1–4</option><option value="-5">Thấp hơn 5–7</option><option value="1">Cao hơn 1–5</option><option value="6">Cao hơn 6–10</option><option value="11">Cao hơn 10</option></select></label>
<label>Sát thương gốc<select id="power"><option>30</option><option>15</option><option>45</option><option>60</option><option>100</option></select></label>
<label>Tổ đội Guardian<select id="party"><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option></select></label>
<label>Hồi mini boss<select id="ready"><option>Đủ 600 giây</option><option>Đang chờ</option></select></label>
</section>
<p id="note"></p>
<details><summary>Từ Dawnwatch tới bãi săn đầu tiên</summary>
<p>Nhấp phải Commander Aldric tại X 78, Z 172 để nhận nhiệm vụ. Từ quảng trường đi về tây bắc đến X −10, Z 10. Rừng thông có Ash Boar và Ashen Wolf. Đi tiếp về tây tới X −160, Z 10 để săn Ash Cultist và Fallen Militia.</p>
<p>Hạ tổng cộng 8 con thuộc bốn loài trên. Giữ đủ 4 mảnh sắt và 2 lõi đá khi về gặp Aldric. Sau đó mở /ashen blacksmith để nâng lên T2 và gặp Gareth gần đe ở X 115, Z 172.</p></details>
<article><table><thead><tr><th>Loài · cấp</th><th>Sinh / lượt</th><th>HP</th><th>ATK</th><th>DEF</th><th>RES</th><th>Poise</th><th>Đi / chạy</th><th>Đòn VL / phép</th><th>Mảnh sắt</th><th>Lõi đá</th><th>Đá T1</th><th>Không rơi cả 3</th><th>XP dự kiến</th><th>Vàng dự kiến</th></tr></thead><tbody id="list"></tbody></table></article>
<p>Dòng phụ dưới mỗi nguyên liệu là số lượng trung bình khi hạ 100 con cùng loài đủ điều kiện. Cột không rơi tính xác suất không nhận được loại nào trong ba loại. XP và vàng nhân hệ số chênh lệch cấp rồi làm tròn. XP dừng ở cấp 50. Vàng được quay số nguyên trong khoảng gốc trước khi nhân hệ số.</p>
<p>Mỗi 100 tick, một người đủ điều kiện trong mỗi ô 96 × 96 khối của khu săn được chọn ngẫu nhiên. Hai tâm cách nhau dưới 36 khối dùng chung lượt. Điểm sinh cách người chơi 18–44 khối, trong cùng khu. Tối đa 6 con gần người chơi, 120 toàn tầng. Bảng chưa tính địa hình và giới hạn toàn tầng. Ngoài sáu khu không sinh quái ngẫu nhiên. Hang và đấu trường có cơ chế riêng.</p>
<p>Mỗi cột rơi đồ ghi xác suất × số lượng khi trúng. Ba lượt quay độc lập. Chênh lệch cấp là giả định cho từng loài. Số đòn để hạ quái chỉ tính DEF hoặc RES với sát thương gốc đã chọn, bỏ qua chí mạng và hiệu ứng. Quy mô tổ đội chỉ đổi HP và ATK của Fallen Guardian. Từ ba người, thiết kế thêm đòn diện rộng và gọi lính.</p>
<p id="trial"></p>
<p><strong>Săn mini boss</strong> · Cột tỷ lệ chỉ tính quái xuất hiện ngẫu nhiên. Mini boss chỉ xuất hiện tại hang riêng theo tọa độ X/Z. Gấu giáp −280/−320 · Đao phủ 340/−280 · Chiến khuyển −340/260 · Khổng lồ 260/320. Đứng cách điểm sinh 18–44 khối, chênh cao tối đa 12 khối. Mỗi hang có thời gian chờ riêng 12.000 tick từ lúc xuất hiện, khoảng 10 phút ở 20 TPS. Đồng đội đứng quá gần có thể ngăn quái xuất hiện.</p>
<p>Dawnwatch · Trong bản đồ thử, Gareth đứng cạnh đe tại 114, 66, 171. Từ quảng trường đi qua cổng nam tới Z370, rẽ đông tới X480 rồi đi về nam lên dốc vào đấu trường. <a href="DAWNWATCH.png">Xem sơ đồ và tọa độ</a>.</p>
<p>Scavenger Crow · Đánh ngắt khi quạ đang lấy đà trên cao hoặc né ngang khỏi đường bổ rộng 1,4 khối. Đòn có thể gây chảy máu trong 2,5 giây.</p>
<p>Sau khi thắng Guardian, gặp Vance tại 95, 66, 220 để nhận 750 vàng, Ấn Valthera và Solar Heart. Nếu chưa đạt cấp 8, quay lại khi đủ cấp để mở khóa Sylvaris. Nhân vật vẫn ở Valthera sau khi mở khóa.</p>
<p>Ấn mặt trời · Né ra ngoài bán kính 2,5 khối hoặc giữ Shift trong lõi xanh ngọc 10 tick liên tiếp trước khi ấn nổ. Mỗi người phá một ấn tại một thời điểm. Khi Guardian nhảy, tránh vùng đáp 2,25 khối.</p>
<script>
const data=__DATA__;
const get=id=>document.getElementById(id);
const pct=x=>Number(x.toFixed(3)).toLocaleString('vi-VN')+'%';
get('zone').innerHTML=data.zones.map(z=>'<option>'+z.name+'</option>').join('')+'<option>Ngoài khu săn</option>';
get('count').innerHTML=data.density.map((v,i)=>'<option value="'+i+'">'+i+' con</option>').join('');
function draw(){
 const zone=get('zone').selectedIndex,density=zone===6?0:data.density[get('count').value]/100,d=+get('delta').value;
 const rule=data.rules.find(r=>{const p='player_above_mob_min' in r?'player_above_mob_':'mob_above_player_',n=p.startsWith('player')?d:-d;
 return n>=r[p+'min']&&n<=(r[p+'max']??Infinity)});
 const factor=rule?.loot_multiplier??1;
 const area=data.zones[zone], W={NORMAL:area?100-area.elite_pct:0,ELITE:area?.elite_pct??0};
 const opened=0;
 const party=+get('party').value;
 const seals=party===5?3:party>=3?2:1;
 get('trial').innerHTML='<strong>Fallen Guardian · '+party+' người</strong> · '+seals+' ấn mặt trời mỗi chiêu lớn từ pha 2 · '+(party>=3?'2 dân binh':'Không gọi lính')+'. Tại 480, 74, 480, mỗi thành viên có chìa khóa chọn ô trống 8 hoặc 9, giữ Shift và nhấp phải lên nền. Nhóm chốt sau 10 giây. Đang thử nghiệm trong sandbox.';
 get('note').innerHTML='<strong>'+pct(density*(W.NORMAL+W.ELITE+opened))+'</strong> cơ hội chọn quái đang mở mỗi lượt · Thường '+pct(W.NORMAL*density)+' · Tinh anh '+pct(W.ELITE*density)+' · Mini boss '+pct(opened*density)+' · Hệ số rơi × '+factor.toLocaleString('vi-VN');
 get('list').innerHTML=data.rows.map(base=>{
 const m={...base};
 if(m.kind==='WORLD_GUARDIAN'){
 const row=data.party['players_'+get('party').value];
 m.hp=Math.round(m.hp*row.hp_mult);
 m.atk=Number((m.atk*row.dmg_mult).toFixed(2));
 }
 const normal=m.kind==='NORMAL',elite=m.kind==='ELITE';
 const chance=area?.normal.includes(m.id)?W.NORMAL/4:area?.elite===m.id?W.ELITE:0;
 const tag=normal||elite?data.zones.filter(a=>a.normal.includes(m.id)||a.elite===m.id).map(a=>a.name).join(' / '):m.liveMini?'Mini boss':'Guardian';
 const physical=m.bear ? .75 : m.colossus ? .85 : 1;
 const hits=[m.defense,m.res].map((v,i)=>Math.ceil(m.hp*(150+v)/(150*Number(get('power').value)*(i===0?physical:1)))).join(' / ');
 let empty=1;
 const drops=m.rolls.map(([p,a,b])=>{
   const rate=Math.min(100,p*factor);
   empty*=1-rate/100;
   return pct(rate)+' × '+a+(b===a?'':'–'+b)+'<i>'+Number((rate*(a+b)/2).toFixed(3)).toLocaleString('vi-VN')+' / 100 con</i>';
 });
 const state=m.bear?' · Còn giáp công thành':m.colossus?' · Lõi đóng, chưa có khiên':'';
 const low=Math.max(m.low,[1,1,3,3,5,5,1][zone]);
 const high=Math.max(low,Math.min(m.high,[3,3,6,6,8,8,8][zone]));
 const level=chance?('Cấp '+low+(low===high?'':'–'+high)):m.liveMini||m.kind==='WORLD_GUARDIAN'?'Cấp 8':'';
 const scaleReward=value=>Math.round(value*factor);
 const cells=['<b>'+m.name+'</b><i>'+[level,tag,...m.skills].filter(Boolean).join(' · ')+state+'</i>',normal||elite?pct(density*chance):m.liveMini?(get('ready').selectedIndex?'Chờ':'Hang riêng'):'Chìa khóa',m.hp,m.atk,m.defense,m.res,m.poise,m.walk+' / '+(m.run??'—'),hits,...drops,pct(empty*100),scaleReward(m.xp),m.gold.map(scaleReward).join('–')];
 return '<tr>'+cells.map(c=>'<td>'+c+'</td>').join('')+'</tr>';
 }).join('');
}
document.querySelectorAll('select').forEach(s=>s.onchange=draw);
draw();
</script></html>"""
(root/'review/m4/VALTHERA.html').write_text(page.replace('__DATA__',json.dumps(data,ensure_ascii=False).replace('</','<\\/')),encoding='utf8')
