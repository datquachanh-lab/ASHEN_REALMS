"""Build the local gallery only from checked, stopped M5 handoffs."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from PIL import Image
import csv,json,re

root=Path('review/m5')
dirs=['frame03','sylvaris/frame08','khazrund/frame06','drakgor/frame04','noctharis/frame04','draconis/frame04','aetherion/frame04']
captions=['Thành cảng Dawnwatch','Dưới tán Cây Thế Giới','Đường đôi vào gương lò','Hẻm núi hai bờ','Lãnh địa Umbrakin','Phố lò rèn Drakari','Các mái vòm Seraphim']
images=['dawn','court','mine','canopy','court-night','canopy','canopy']
def read(p):return json.loads(p.read_bytes())
def digest(p):
    h=sha256()
    with p.open('rb') as f:
        for part in iter(lambda:f.read(2**20),b''):h.update(part)
    return h.hexdigest()
floors=read(Path('review/m4/grade-book.json'))['floors']
assert len(floors)==len(dirs)==7 and __debug__
edition=read(root/'heritage01/manifest.json')
assert len(edition)==7
rows=[];cards=[];seen=set()
for n,(rel,d,caption,pic) in enumerate(zip(dirs,floors,captions,images),1):
    folder=root/rel
    data=read(folder/'paper.json')
    quest=edition[n-1]
    assert quest['world']==d['world'] and quest['floor']==n and digest(root/'heritage01'/quest['zip'])==quest['sha256']
    name=d['name']
    assert n==d['floor']
    summary=' '.join(data['summary'])
    assert 'All dimensions are saved' in summary
    [checks]=re.findall(r'checks=(\d+) mismatches=0\b',summary)
    paths=data['routes'] if n==1 else data['post']['paths']
    assert len([k for k in paths if re.fullmatch(r'\d+-\d+',k)])==65
    if n==1:assert all(q['status']=='WITNESS' for q in paths.values())
    else:assert paths==read(folder/(name.lower()+'-qa.json'))['paths']
    assert data['sha256']['server/plugins/AshenRPG.jar'].lower()=='cea2b0d9b3c05758cdc7ec1dd1d51a62a6dd644a8020acd119701fe93bd611a5'
    meta=read(folder/'verified.json')
    assert meta['chunks']==24964 and meta['positions']==737500000
    regions=folder/(name+'-Regions.zip');tiles=folder/(name+'-Frame.zip')
    assert digest(regions)==meta['zip_sha256']==quest['original']
    with ZipFile(regions) as a:
        assert len(a.namelist())==len(meta['regions'])==36
        for k,v in meta['regions'].items():
            assert k.startswith(d['world']+'/region/') and sha256(a.read(k)).hexdigest()==v
    with ZipFile(tiles) as a:
        assert len(set(k for k in a.namelist() if k.endswith('.schem')))==529 and a.testzip() is None
    trials=set();models=set()
    for q in csv.DictReader((folder/'spawns.tsv').read_text().splitlines(),delimiter='\t'):
        i,t=int(q['zone_index']),int(q['trial'])
        assert 0<=i<6 and 0<=t<55 and (i,t) not in trials
        area=d['zones'][i]
        assert area['low']<=int(q['level'])<=area['high'] and q['model'] in area['normal']+[area['elite']]
        trials.add((i,t));models.add(q['model'])
    assert len(trials)==330 and not (models&seen)
    seen|=models
    image=pic+'.png'
    with Image.open(folder/image) as im:im.verify()
    page='index.html' if n>1 else 'districts.png'
    assert all((folder/f).is_file() for f in (page,'README.md','relief.png'))
    rows.append(dict(floor=n,world=d['world'],checks=int(checks),regions_sha256=digest(regions),schematics_sha256=digest(tiles),evidence=rel+'/paper.json',observed_models=sorted(models)))
    cards.append(f"""<article><a href="{rel}/{page}"><img src="{rel}/{image}" alt="{caption}"><header><span>0{n}　/　CẤP {d['zones'][0]['low']}–{d['zones'][-1]['high']}</span><h2>{name}</h2>{caption}</header></a>
    <footer><a href="{rel}/relief.png">Địa hình</a><a href="{rel}/README.md">Hồ sơ</a><a href="{rel}/{regions.name}">Địa hình gốc ↓</a><a href="heritage01/{quest['zip']}">Bản nhiệm vụ ↓</a><a href="{rel}/{tiles.name}">Schem ↓</a></footer></article>""")
    print(name,checks,len(models),flush=True)
(root/'seven.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
(root/'index.html').write_text("""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Bảy tầng · Ashen Realms</title>
<style>*{box-sizing:border-box}body{margin:4vw auto;max-width:1400px;padding:0 4vw;background:#10191d;color:#f8edd7;font:16px/1.5 system-ui}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr));gap:25px}article{background:#1b292c;border:1px solid #425051;border-radius:9px;overflow:hidden}img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover}header,footer{padding:16px 20px}footer{border-top:1px solid #354546;display:flex;flex-wrap:wrap;gap:14px;font-size:14px}span,footer a,p a{color:#edc282}span{font-size:13px;letter-spacing:.1em}h1,h2{font:normal clamp(38px,6vw,68px)/1.1 Georgia,serif;margin:10px 0}h2{font-size:31px}a{color:inherit;text-decoration:none}a:hover{color:white;text-decoration:underline}p{max-width:79ch;color:#c4d1d1;margin:20px 0 32px}</style>
<span>ASHEN REALMS　 /　 M5　 /　 BẢN DUYỆT</span><h1>Bảy tầng Tháp Vĩnh Hằng</h1>
<p><a href="nexus04/index.html">Nexus và Eternal Nexus</a> · <a href="summit05/Ashen-9-worlds-Summit.zip">Địa hình 9 thế giới · V5</a> · <a href="summit05/README.md">Hướng dẫn V5</a></p><p><a href="summit05/index.html">Đường Guardian V5 · Ngày và đêm</a> · <a href="summits.html">Thành và bãi săn V4</a></p><p>Mỗi thế giới rộng 2.500 × 2.500 khối. Chọn ảnh để xem các khu. Ảnh dựng từ khối với ánh sáng xấp xỉ. Để thử nhiệm vụ, tải bản nhiệm vụ từng tầng vào world trống. Địa hình gốc và schematic được lưu riêng. <a href="heritage01/README.md">Hướng dẫn và 19 mốc</a>.</p><main>"""+''.join(cards)+"""</main><p><a href="HOMELANDS.md">Tộc và nhiệm vụ</a> · <a href="seven.json">Đối chiếu và SHA-256</a> · <a href="../m4/MAP_BUILDER.html">Tuyến theo cấp</a> · <a href="../m4/FIELD_GUIDE.html">Sổ quái</a></p><p>Kiểm tra từng tầng trên Paper localhost với vị trí người xem mô phỏng. Chưa nghiệm thu bằng client, tải nhiều người hoặc toàn bộ hành trình qua cổng trên bộ bản đồ mới. RELEASE HOLD.</p></html>""",encoding='utf8')
print('checks',sum(r['checks'] for r in rows))
