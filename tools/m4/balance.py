"""Generate the Valthera balance sheet and exact equal-level quest distribution."""
from collections import defaultdict
from pathlib import Path
from math import ceil, isclose
import yaml

root = Path(__file__).resolve().parents[2]
def config(name):
    return yaml.safe_load((root/'src/main/resources/config'/f'{name}.yml').read_text(encoding='utf8'))

db = config('valthera')
policy = config('valthera_balance')
species = policy['species']
normal = db['spawn']['dynamic_spawn']['pools']['NORMAL']
quest = db['progression']['main_quests'][1]
keys = ['mat_floor_01', 'mat_floor_02', 'stone_t1']
assert species.keys() == db['mobs'].keys()
assert quest['gather_materials'] == dict(zip(keys,[4,2])) and quest['slay_count']==8
east,west = [r['normal_pool'] for r in db['world']['wild_regions'] if 'normal_pool' in r]
assert set(east+west)==set(normal)
tiers = ['NORMAL','ELITE','MINI_BOSS','WORLD_GUARDIAN']
for group in [east,west]+[[i for i,m in db['mobs'].items() if m['tier']==t] for t in tiers[1:]]:
    first = db['mobs'][group[0]]
    expected = dict(zip(['hp','damage','def','res','poise','speed'],
                        [first['stats'][k] for k in ['max_hp','attack_damage','defense','magic_resistance','max_poise','move_speed']]))
    expected.update({r['item']:r['chance_pct'] for r in db['loot'][first['loot_table_id']]['rolls'] if r['item'] in keys})
    for k,v in expected.items():
        assert isclose(sum(species[i][k] for i in group),v*len(group)),(group,k)

# Capped states are sufficient since no materials are spent before turn-in.
delta = defaultdict(float)
for i in east:
    a,b = [species[i][k]/100 for k in keys[:2]]
    for iron,p in enumerate([1-a,a/2,a/2]):
        for core,q in enumerate([1-b,b]):
            delta[int(i in quest['target_mobs']),iron,core] += p*q/len(east)
states = {(0,0,0):1.0}
cdf = []
for n in range(1,151):
    nxt = defaultdict(float)
    for (h,a,b),p in states.items():
        for (dh,da,dbb),prob in delta.items():
            nxt[min(8,h+dh),min(4,a+da),min(2,b+dbb)] += p*prob
    states = nxt
    assert isclose(sum(states.values()),1)
    cdf.append(states.get((8,4,2),0))
def quantile(p):
    return next(i+1 for i,v in enumerate(cdf) if v>=p)

lines = ['# Valthera · Chỉ số và phần thưởng theo loài','',
'Bản cân bằng thử M4. Bảng được tạo từ valthera.yml và valthera_balance.yml bằng tools/m4/balance.py. Chưa đo thời gian chiến đấu trên client.','',
'## Mật độ quanh người chơi','',
'Mỗi 100 tick, chọn ngẫu nhiên tối đa một người đủ điều kiện mỗi ô 96 × 96 của từng khu. Loại tâm cách tâm đã chọn dưới 36 khối. Thử tối đa tám tọa độ cùng khu ở vành 18–44 khối trước khi quay mật độ và loại quái đúng một lần. Dùng số quái M4 cao nhất trong bán kính 44 của người chơi bị ảnh hưởng.','',
'| Bãi | Thường | Tinh anh |','|---|---:|---:|']
for zone in config('hunting_atlas')['world_01']['zones']:
    rate=zone['elite_pct']
    lines.append(f"|{zone['name']}|{100-rate}%|{rate}%|")
lines += ['','Tỷ lệ sau khi qua kiểm tra mật độ. Với 0–6 quái ở gần, cơ hội qua lần lượt là 100%, 90%, 80%, 60%, 40%, 20%, 0%. Bốn loài thường chia đều tỷ lệ thường mỗi bãi. Mini boss chỉ xuất hiện tại lãnh địa riêng. Xem [phân khu](HUNTING_ATLAS.md).',
'','## Chỉ số cơ bản','',
'Cột đòn VL / phép dùng 30 sát thương gốc, không chí mạng, xuyên giáp hoặc hiệu ứng. Theo DamageCalculator, số đòn bằng làm tròn lên HP × (150 + DEF hoặc RES) / 4500. ATK là sát thương nền trước giảm trừ. Tốc độ dùng đơn vị thuộc tính Paper. Cấp là khoảng trong khu vực ưu tiên. Chỉ số cơ bản cố định theo loài. Guardian tính cho một người.','',
'| Loài | Vùng hoặc nhóm | Cấp | HP | ATK | DEF | RES | Poise | Tốc độ | Đòn VL / phép |',
'|---|---|---|---:|---:|---:|---:|---:|---:|---:|']
for i,s in species.items():
    m = db['mobs'][i]
    zone = 'Đông' if i in east else 'Tây' if i in west else m['tier']
    lv = '1–3' if i in east else '3–6' if i in west else '3–8' if m['tier']=='ELITE' else '8'
    hits = [ceil(s['hp']*(150+s[k])/4500) for k in ('def','res')]
    lines.append(f"|{m['display_name']}|{zone}|{lv}|{s['hp']}|{s['damage']}|{s['def']}|{s['res']}|{s['poise']}|{s['speed']:.2f}|{hits[0]} / {hits[1]}|")
lines += ['','Bảng ghi vùng gốc. Cấp sinh thực tế theo khu săn đang chọn trong [sổ tay](VALTHERA.html).','',
'## Phần thưởng mỗi mạng hợp lệ, cùng cấp','',
'Mỗi cột nguyên liệu quay độc lập. A là mảnh sắt, B là lõi đá. Ô ghi xác suất và số lượng khi trúng. Ví chỉ nhận A, B và đá T1. XP và vàng là ngân sách thiết kế, chưa ghi qua luồng hạ quái.','',
'| Loài | A | B | Đá T1 | XP | Vàng |',
'|---|---|---|---|---:|---:|']
for i,s in species.items():
    m = db['mobs'][i]
    r = m['stats']
    drops = {d['item']:d for d in db['loot'][m['loot_table_id']]['rolls']}
    def reward(k):
        a,b = drops[k]['min_qty'],drops[k]['max_qty']
        return f"{s[k]}% × {a}" + (f"–{b}" if a!=b else '')
    lines.append('|'+m['display_name']+'|'+'|'.join(map(reward,keys))+f"|{r['xp_reward']}|{r['gold_min']}–{r['gold_max']}|")
lines += ['','Người chơi vượt quái 1–5, 6–10, trên 10 cấp thì nhân xác suất lần lượt với 0,70 / 0,25 / 0,05. Quái cao hơn người chơi 5–10 cấp thì nhân 1,10, tối đa 100%.','',
'## Nhịp chế tạo','',
f'Đối chứng lịch sử giả định sáu loài thường xuất hiện đều. Không áp dụng trực tiếp cho sáu khu săn mới. Nhiệm vụ 2 cần 8 mạng đúng mục tiêu, 4 A và 2 B. Tính phân phối chính xác theo số mạng, 50% đạt sau {quantile(.5)} mạng, 90% sau {quantile(.9)} mạng. Sau 20 mạng đạt {cdf[19]:.1%}. Không tính tinh anh, thời gian tìm mục tiêu hay chênh cấp.',
'','100 mạng thường chọn đều kỳ vọng 60 A, 15 B, 5 đá. 100 mạng tinh anh kỳ vọng 320 A, 100 B, 37,5 đá. Kiếm Vanguard T1 cần 4 A, 2 B và 150 vàng. Lượt T1 lên T2 cần 2 đá và 200 vàng. Nếu thiếu thưởng nhiệm vụ, riêng hai đá mất trung bình 40 mạng thường chọn đều. Nhiệm vụ 1–2 dự kiến cấp tổng 450 vàng và 2 đá, đủ cho một lượt rèn và một lần thử nâng. Hãy kiểm tiến độ nhận thưởng thật trước khi mở tầng.']
# Exact joint law. Conditional on killing every rolled species at equal level.
def local_curve(zone):
    elite=zone['elite_pct']/100
    weight={i:(1-elite)/4 for i in zone['normal']}
    weight[zone['elite']]=elite
    law=defaultdict(float)
    for i,w in weight.items():
        drops={d['item']:d for d in db['loot'][db['mobs'][i]['loot_table_id']]['rolls']}
        def roll(k):
            rate=species[i][k]/100
            lo,hi=drops[k]['min_qty'],drops[k]['max_qty']
            yield 0,1-rate
            for v in range(lo,hi+1):yield v,rate/(hi-lo+1)
        for a,p in roll(keys[0]):
            for b,q in roll(keys[1]):
                law[int(i in quest['target_mobs']),a,b]+=w*p*q
    assert isclose(sum(law.values()),1)
    current={(0,0,0):1.}
    curve=[]
    for n in range(100):
        nxt=defaultdict(float)
        for (h,a,b),p in current.items():
            for (dh,da,dbb),q in law.items():
                nxt[min(8,h+dh),min(4,a+da),min(2,b+dbb)]+=p*q
        current=nxt
        assert isclose(sum(current.values()),1)
        curve.append(current.get((8,4,2),0))
    return curve

lines+=['','## Nhiệm vụ 2 theo khu hiện hành','','Giả định ví rỗng, cùng cấp, hạ mọi loài theo đúng tỷ lệ xuất hiện kể cả tinh anh. Chưa tính thời gian tìm quái, sai khác địa hình, cấp hoặc phần thưởng khác.','',
        '| Khu | Trung vị số mạng | Số mạng để 90% đạt | Đạt sau 20 mạng |','|---|---:|---:|---:|']
for zone in config('hunting_atlas')['world_01']['zones']:
    curve=local_curve(zone)
    def limit(p):return next((n for n,v in enumerate(curve,1) if v>=p),'Không đạt')
    lines.append(f"|{zone['name']}|{limit(.5)}|{limit(.9)}|{curve[19]:.1%}|")
lines+=['','Mộ cổ và Bến cảng cho nguyên liệu nhưng không có loài thuộc mục tiêu bước 2. Ưu tiên hai bãi cấp 1–3.']
(root/'review/m4/BALANCE.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print(f"Q2 median={quantile(.5)}, p90={quantile(.9)}, by20={cdf[19]:.1%}")
