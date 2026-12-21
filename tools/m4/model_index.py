"""Produce a builder index strictly from the locked model manifest and native spawns."""
from pathlib import Path
import json, re, yaml, sys

root=Path(__file__).resolve().parents[2]
config=root/'src/main/resources/config'
source=(root/'src/main/java/com/ashenrealms/rpg/world/TowerPortal.java').read_text(encoding='utf8')
worlds=re.findall(r'"(floor_0[1-7]_[a-z_]+)"',source.split('FLOORS=List.of(',1)[1].split(');',1)[0])
book=json.loads((config/'tower_mobs.json').read_text(encoding='utf8'))
areas=yaml.safe_load((config/'hunting_atlas.yml').read_text(encoding='utf8'))
rows=[line.split() for line in (config/'mob_models.sha256').read_text().splitlines()]
if len(worlds)!=7 or len(rows)!=161 or len({r[2] for r in rows})!=161 or len(book)!=161:
    raise ValueError('Incomplete or duplicated manifest')
if {name:int(f) for f,name,_ in rows}!={name:m['floor'] for name,m in book.items()}:
    raise ValueError('Wrong model owner')
out=['# Tra model quái theo tầng','',
     '[Bản đồ](MAP_BUILDER.html) · [Thiết kế sân](HUNTING_ATLAS.md) · [SHA-256 từng model](../../src/main/resources/config/mob_models.sha256)','',
     'Mỗi thế giới dùng đúng 23 tệp riêng. Một loài thường có thể xuất hiện tại nhiều bãi trong cùng thế giới. Số bãi theo thứ tự trong cấu hình mặc định. Tọa độ sân ghi X, Y, Z. Nếu dùng bố cục riêng, hãy tra lại vị trí thực tế trên map.','',
     'Tỉ lệ tinh anh là xác suất lúc chọn loài cho bãi. Bảng chỉ mô tả phân bổ model.','']
seen=set()
for i,world in enumerate(worlds,1):
    area=areas[f'world_{i:02d}']
    if not world.startswith(f'floor_{i:02d}_') or len(area['zones'])!=6:
        raise ValueError(world)
    out.extend([f'## Tầng {i} · `{world}`',''])
    locations={}
    def assign(species,tier,site):
        m=book[species]
        if m['floor']!=i or m['tier']!=tier:raise ValueError(species)
        locations.setdefault(species,[]).append(site)
    for n,z in enumerate(area['zones'],1):
        out.append(f"{n}. {z['name']} · tinh anh {z['elite_pct']}%")
        if len(set(z['normal']))!=4:raise ValueError(z)
        for name in z['normal']:assign(name,'NORMAL',str(n))
        assign(z['elite'],'ELITE',str(n))
    for name,coords in area['lairs'].items():assign(name,'MINI_BOSS',', '.join(map(str,coords)))
    assign(area['guardian'],'WORLD_GUARDIAN',', '.join(map(str,area['arena'])))
    out.extend(['','| Loại | Tên | Model | Bãi hoặc tọa độ sân |','|---|---|---|---|'])
    for tier,label,count in [('NORMAL','Thường',12),('ELITE','Tinh anh',6),('MINI_BOSS','Mini boss',4),('WORLD_GUARDIAN','Guardian',1)]:
        names=sorted(k for k in locations if book[k]['tier']==tier)
        if len(names)!=count or seen.intersection(names):raise ValueError(world)
        for name in names:out.append(f"| {label} | {book[name]['name']} | `{name}.bbmodel` | {', '.join(locations[name])} |")
        seen.update(names)
    out.append('')
if seen!=set(book):raise ValueError('Unassigned models')
target=root/'review/m4/MODEL_INDEX.md'
payload='\n'.join(out)
if sys.argv[1:]==['--write']:
    target.write_text(payload,encoding='utf8')
elif sys.argv[1:] or target.read_text(encoding='utf8')!=payload:
    raise SystemExit('Index stale. Run with --write.')
print('7 worlds, 42 zones, 161 unique model assignments')
