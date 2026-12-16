"""Offline proposal sheet only. No runtime imports, game configuration output or player data."""
import base64, json, zipfile
from pathlib import Path
import yaml
here=Path(__file__).resolve().parent
root=here.parents[2]
def read(name):
    return yaml.safe_load((root/'src/main/resources/config'/name).read_bytes())
cfg=read('items.yml')
rules=read('enhancement.yml')
recipes=read('recipes.yml')['recipes']
names={x['id']:x['display-name'] for x in cfg['items']}
floors=[
 ["Valthera", "1–8", "The Fallen Guardian", "Lính gác tro tàn", "Vảy thép cháy", "Thạch linh rêu", "Hạt rêu cổ", "Vệ binh thành đổ", "Tiền đồn", 12,45,2],
 ["Sylvaris", "9–16", "Ancient Forest Warden", "Hươu cốt rừng sâu", "Mảnh gạc hóa thạch", "Giáp trùng đầm lầy", "Vỏ đồng xanh", "Kỵ sĩ rễ già", "Tán ngọc", 12,45,2],
 ["Khaz Drumm", "17–23", "The Iron Colossus", "Bọ nhựa hang sâu", "Túi nhựa hắc ám", "Hỏa linh lò rèn", "Tim than hồng", "Đốc công dung nham", "Lò sâu", 13,48,3],
 ["Drak'Thar", "24–30", "Crimson Dragon Lord", "Long tích sương giá", "Nanh băng", "Thằn lằn hắc thạch", "Vảy đá núi lửa", "Long vệ song cực", "Vảy rồng", 14,50,3],
 ["Fenrir", "31–37", "Ancient Beast King", "Lang thú sấm", "Gân tích điện", "Thủy thú vực tối", "Hạch ngọc sâu", "Thú săn giông tố", "Nanh bão", 15,52,4],
 ["Noctharis", "38–45", "The Veiled Prophet", "Bọ hung nhật thực", "Cánh đồng nhật thực", "Nhện màn đêm", "Kén tơ hư ảnh", "Tư tế hoàng hôn", "Nhật thực", 16,55,4],
 ["Aurelion", "46–50+", "Celestial Sentinel", "Thiên binh thất lạc", "Lông vũ tinh thép", "Linh thể thiên quang", "Giọt linh quang", "Chấp chính tinh tú", "Thiên đỉnh", 20,65,5]
]
resources={}
with zipfile.ZipFile(root/'ui/royal/AshenRoyalFoundry.zip') as z:
    for i in cfg['materials']+cfg['stones']:
        name=i['asset']['model-key'].split(':')[1]
        art=z.read(f'assets/ashen/textures/item/{name}.png')
        resources[i['id']]=[i['display-name'],'data:image/png;base64,'+base64.b64encode(art).decode()]
for i,(world,levels,boss,*_) in enumerate(floors,1):
    assert world in (root/'MASTER_BLUEPRINT.md').read_text(encoding='utf8')
    assert boss in (root/'MASTER_BLUEPRINT.md').read_text(encoding='utf8')
    assert [x['floor'] for x in cfg['materials'][2*i-2:2*i]]==[i,i]
assert rules['stone-fusion']['ratio']==5
assert len(recipes)==18
assert all(r['tier']=='T1' for r in recipes)
def matrix():
    rows=[]
    for i,r in enumerate(recipes):
        a,b=r['material-a'],r['material-b']
        minimum=max(x['floor'] for x in cfg['materials'] if x['id'] in [a['id'],b['id']])
        rows.append([names[r['template-id']],a['id'],a['amount'],b['id'],b['amount'],r['gold-cost'],minimum])
    return rows
data=dict(floors=floors,resources=resources,rules=rules['tier-upgrades'],recipes=matrix())
sheet=(here/'template.html').read_text(encoding='utf8')
(here/'index.html').write_text(sheet.replace('/*DATA*/null',json.dumps(data,ensure_ascii=False)),encoding='utf8')
