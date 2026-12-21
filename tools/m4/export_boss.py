"""Extract locked boss specs without running the asset production script."""
from pathlib import Path
import ast
import json
import subprocess
import yaml
from decimal import Decimal

root=Path(__file__).resolve().parents[2]
cfg=root/'src/main/resources/config'
review=root/'review/m4'
rev='8e9c0727119b4cce42716903985d58aa2031283b'
path='asset_workspace/m4_mobs/world_01_valthera/scripts/upgrade_world_01_boss_mechanics.py'
src=subprocess.check_output(['git','show',rev+':'+path],cwd=root).decode('utf-8-sig')
spec=ast.literal_eval(next(n.value for n in ast.parse(src).body if isinstance(n,ast.AnnAssign) and n.target.id=='BOSS_MECHANICS_SPEC'))
world=yaml.safe_load((cfg/'valthera.yml').read_text(encoding='utf8'))
stats=yaml.safe_load((cfg/'valthera_balance.yml').read_text(encoding='utf8'))['species']
boss=spec['world_guardian']
monsters=spec['minibosses']+[boss]
assert {m['mob_id'] for m in monsters}=={k for k,m in world['mobs'].items() if m['tier'] in ('MINI_BOSS','WORLD_GUARDIAN')}
lines=['# Valthera · Bốn mini boss và Fallen Guardian','',
'Thiết kế từ `'+rev+'` và chỉ số M4 hiện hành. Bảng dùng Poise và tốc độ trong bản thiết kế boss. Các giá trị này thay thế dự thảo cho mục đích cân bằng, chưa áp dụng vào AI Paper. Thử nghiệm Paper chỉ đo HP đơn, không xác nhận sát thương hay hành vi.',
'', '## Độ khó Fallen Guardian theo tổ đội','',
'| Người | HP | ATK | HP mỗi người nếu chia đều | Thêm diện rộng | Gọi lính |',
'|---:|---:|---:|---:|---|---|']
for n in range(1,6):
    row=spec['dynamic_boss_scaling_blueprint'][f'players_{n}']
    assert row==world['rules']['dynamic_boss_scaling'][str(n)+('_player' if n==1 else '_players')]
    hp=stats[boss['mob_id']]['hp']*Decimal(str(row['hp_mult']))
    atk=stats[boss['mob_id']]['damage']*Decimal(str(row['dmg_mult']))
    lines.append(f"|{n}|{hp:.0f}|{atk:.2f}|{hp/n:.1f}|{'Có' if row['extra_aoe'] else 'Không'}|{'Có' if row['summon_adds'] else 'Không'}|")
lines+=['','ATK × hệ số là giá trị tham chiếu trước giảm trừ cho một người. Không nhân thêm số nhịp khi thiết kế chưa phân bổ sát thương từng nhịp. Mốc HP còn lại, thời gian báo đòn và cách tránh lấy từ hồ sơ bàn giao.','']
clips=set()
for m in monsters:
    k=m['mob_id']
    s=stats[k]
    lines+=[f"## {world['mobs'][k]['display_name']}",'',
            f"HP {s['hp']} · ATK {s['damage']} · DEF {s['def']} · RES {s['res']} · Poise {m['poise']} · Đi / chạy {m['walk_speed']} / {m['run_speed']}",'']
    if m is boss:
        lines+=[f"Thời gian đến cuồng nộ {m['enrage_seconds']} giây.",'']
        lines+=[f"- **{r['name']}** {r['detail']}" for r in m['core_mechanics']]
    else:
        lines+=['- '+r for r in m['signature_mechanic']['rules']]
    for phase in m.get('phases',[m]):
        if 'phase' in phase:
            lines+=['',f"### {phase['hp_range']} · {phase['title']}",'',phase['behavior']]
        lines+=['','| Chiêu | Báo / tác dụng / hồi thế (ms) | Hồi (s) | ATK × hệ số | Vùng | Hiệu ứng | Đối sách |','|---|---|---:|---:|---|---|---|']
        for a in phase['skills']:
            assert a['clip'] not in clips
            clips.add(a['clip'])
            dmg=s['damage']*Decimal(str(a['dmg_mult']))
            lines.append(f"|{a['name']}|{a['windup_ms']} / {a['active_ms']} / {a['recovery_ms']}|{a['cd_s']}|{dmg:.2f}|{a['shape']}|{a['status']}|{a['counterplay']}|")
    lines.append('')
assert len(clips)==24
(review/'BOSSES.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
(review/'boss-spec.json').write_text(json.dumps(dict(revision=rev,path=path,design=spec),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
