"""Regenerate the regional assignment and field guide from the approved local M4 snapshot."""
from pathlib import Path
if not __debug__: raise RuntimeError("Assertions required")
import subprocess,yaml,sys
sys.stdout.reconfigure(encoding="utf8")
def fetch(name):
 return yaml.safe_load(subprocess.check_output(['git','show','8e9c0727119b4cce42716903985d58aa2031283b:design_workspace/M4_WORLDS_MAP_QUEST_LORE/config/m4_'+name+'.yml']).decode("utf8"))
worlds=fetch('worlds_regions')
def mobs(name):return yaml.safe_load(subprocess.check_output(['git','show','8e9c0727119b4cce42716903985d58aa2031283b:asset_workspace/m4_mobs/config/m4_'+name+'.yml']).decode('utf8'))
reg=mobs('mobs_registry')['mobs']
spawns=mobs('spawn_rules')['worlds']
quests=fetch('quests_progression')['floors']

root=Path(__file__).resolve().parents[2]
rosters={}
seen=set()
doc=['# Tập tính và khu phân bố · Bảy tầng','',
     'Dữ liệu từ bản khóa 8e9c072. Kết quả trên Paper cô lập và giới hạn từng phép đo nằm trong [Valthera](VALTHERA.md), [Sylvaris](SYLVARIS.md), [Khazrund](KHAZRUND.md), [Drak’Gor](DRAKGOR.md) và [ba tầng cuối](SUMMIT.md). Xem [bản đồ xây dựng](MAP_BUILDER.html) để tra tọa độ và kích thước sàn.',
     '', '★ là loài thuộc mục tiêu nhiệm vụ chính. Thuộc tính trong ngoặc lấy từ hồ sơ gốc. Bảng đầu ghi nguồn loài theo hồ sơ gốc. Khi xây map dùng bảng khu săn và bãi riêng phía dưới mỗi tầng. Mỗi tầng có sáu bãi săn hỗn hợp. Bốn lãnh địa mini boss dành riêng theo bộ chiêu. Guardian xuất hiện qua thử thách riêng.', '']
zone_names=[
'Rừng thông|Phế tích vịnh|Mộ cổ|Bến cảng|Rừng tuyết|Đèo cổ ngữ',
'Trảng đom đóm|Tán hoa|Đầm bào tử|Lạch rễ|Rừng thiêng|Hốc cây mục',
'Mỏ nhiệt|Hang pha lê|Xưởng bánh răng|Kênh xỉ|Hầm cổ ngữ|Thành máy',
'Cồn bọ cạp|Đồi hóa thạch|Khe xương|Trại săn|Đất tế|Vách máu',
'Nghĩa địa chuông|Mộ thất|Phố sương|Hẻm linh hồn|Giáo đường|Tháp tử thần',
'Sườn dung nham|Hồ tro|Vách băng|Trụ sét|Thung lũng lửa|Đỉnh bão',
'Đảo sao|Vườn thiên giới|Đài quan sát|Thềm trăng|Vành hoàng đạo|Cổng nhật thực']
def layout(clip):
    for key,shape,radius,reason in [
        ('charge trample dash','lane',60,'Trục lao dài, hai lối né ngang'),
        ('dive barrage','sky',62,'Vòm trời thoáng, chừa hành lang né đạn'),
        ('hook drag','hook',48,'Lối lùi sau cú kéo, vòng ngoài rộng'),
        ('pounce','pounce',56,'Bãi bật nhảy và đường né chéo'),
        ('quake sweep','ring',52,'Các vòng đồng tâm để né chấn động'),
        ('nova cyclone','orbit',54,'Đường chạy vòng tránh vùng xoáy')]:
        if any(k in clip for k in key.split()):return shape,radius,reason
    raise ValueError(clip)
for key,w in worlds['worlds'].items():
    floor=w['floor']
    assert key==f'world_{floor:02d}'
    east,west,north=w['wild_regions']
    assert [x['sector'] for x in (east,west,north)]==['EAST','WEST','NORTH']
    guardian=w['guardian_sanctum']
    rows=[east['normal_pool'],west['normal_pool'],north['elite_pool'],north['mini_boss_pool'],[guardian['boss_mob_id']]]
    assert list(map(len,rows))==[6,6,6,4,1]
    cfg=spawns[key]['dynamic_spawn']
    assert cfg['tier_weights_pct']==dict(NORMAL=95.5,ELITE=4.0,MINI_BOSS=0.5)
    assert set(rows[0]+rows[1])==set(cfg['pools']['NORMAL'])
    assert set(rows[2])==set(cfg['pools']['ELITE']) and set(rows[3])==set(cfg['pools']['MINI_BOSS'])
    q=quests[key]['main_quests']
    assert set(q[1]['target_mobs'])<=set(rows[0]) and set(q[1]['gather_materials'])==set(w['canonical_materials'])
    assert set(q[3]['target_elites'])<=set(rows[2]) and set(q[3]['target_mini_bosses'])==set(rows[3])
    assert q[4]['target_boss']==rows[4][0]
    targets=set(q[1]['target_mobs']+q[3]['target_elites']+rows[3]+rows[4])
    lairs={v['mob_id']:v['pos'] for v in north['mini_boss_lairs']}
    assert set(lairs)==set(rows[3])
    lo,hi=map(int,w['recommended_level'].split('-'))
    rosters[key]=dict(center=w['safe_city']['center'],reset=w['safe_city']['aggro_reset_radius'],
        arena=guardian['center'],radius=guardian['radius_blocks'],levels=[lo,hi],
        rings=[a['ring_blocks'] for a in (east,west,north)],bounds=[a.get('bounds_hint',{}) for a in (east,west)],
        east=rows[0],west=rows[1],elite=rows[2],lairs=lairs,guardian=rows[4][0])
    doc += [f"## {floor} · {w['display_name']} · cấp {lo}–{hi}",'',
            'Nguyên liệu và đá theo tầng · '+' · '.join(w['canonical_materials']+[w['canonical_drop_stone']]),'',
            '| Sinh cảnh | Loài và thuộc tính |','|---|---|']
    for names,label,tier in zip(rows,[east['name'],west['name'],north['name'],'Hang mini boss · XYZ','Đấu trường · XYZ'],['NORMAL','NORMAL','ELITE','MINI_BOSS','WORLD_GUARDIAN']):
        entries=[]
        for mob in names:
            profile=reg[mob]
            assert mob not in seen and profile['tier']==tier and profile['world_id']==key
            seen.add(mob)
            pos=lairs.get(mob,guardian['center'] if tier=='WORLD_GUARDIAN' else [])
            entries.append(('★ ' if mob in targets else '')+profile['display_name']+' ('+profile['elemental_affinity']+')'+(' · '+', '.join(map(str,pos)) if pos else ''))
        doc.append('| '+label+' | '+'<br>'.join(entries)+' |')
    a,b,c=rows[:3]
    groups=[[a[i] for i in [0,2,4,5]],[a[i] for i in [1,3,4,5]],b[:4],b[2:],a[:2]+b[:2],a[2:4]+b[4:]]
    zones=[]
    doc+=['','| Khu săn | Thường | Tinh anh | Tỷ lệ tinh anh |','|---|---|---|---:|']
    for i,(name,group) in enumerate(zip(zone_names[floor-1].split('|'),groups)):
        elite=c[[0,1,3,4,2,5][i]]
        chance=[2,3,4,4,5,6][i]
        zones.append(dict(name=name,normal=group,elite=elite,elite_pct=chance))
        doc.append('| '+name+' | '+', '.join(reg[m]['display_name'] for m in group)+' | '+reg[elite]['display_name']+f' | {chance}% |')
    rosters[key]['zones']=zones
    doc+=['','| Mini boss | Bán kính | Đặc điểm bãi riêng |','|---|---:|---|']
    territories={}
    for id in lairs:
        kind,radius,reason=layout(' '.join(reg[id]['animation_clips'][-4:]))
        territories[id]=dict(shape=kind,radius=radius)
        doc.append('| '+reg[id]['display_name']+f' | {radius} | '+reason+' |')
    rosters[key]['territories']=territories
    doc.append('')
assert len(rosters)==7 and seen==set(reg) and len(seen)==161
(root/'src/main/resources/config/hunting_atlas.yml').write_text('# Generated from 8e9c072 by tools/m4/hunting_atlas.py\n'+yaml.safe_dump(rosters,sort_keys=False,allow_unicode=True),encoding='utf8')
(root/'review/m4/HUNTING_ATLAS.md').write_text('\n'.join(doc),encoding='utf8')
print(len(seen),'species ·',len(rosters)*6,'zones')
