"""Read the delivered region archives, never the running server's world."""
import re,json,sys,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from sylvan_verify import reader
base=Path('review/m5')
java=Path('src/main/java/com/ashenrealms/rpg')
routes=(java/'world/valthera/Heritage.java').read_text(encoding='utf8')
races=(java/'race/Race.java').read_text(encoding='utf8')
book=json.loads(Path('review/m4/grade-book.json').read_bytes())['floors']
chapters=re.split(r'\(Race\.',routes)[1:]
published=json.loads((base/'seven.json').read_bytes())
assert __debug__ and len(book)==len(chapters)==len(published)==7
report=['# Bảy quê hương · Bản đồ M5','',
'[Bản đồ](index.html) · [Nhiệm vụ](../m4/HERITAGE.md) · [Tộc](../../src/main/java/com/ashenrealms/rpg/race/Race.java) · [Cổng](../../src/main/java/com/ashenrealms/rpg/world/TowerPortal.java)','',
'| Tầng | Map | Tộc | World | Cấp bãi | Cấp di sản | Mốc đúng |','|---|---|---|---|---|---|---|']
details=[];count=ok=0
for d,c,row in zip(book,chapters,published):
    rid,f,level=c.split(',')[:3]
    n=int(f)
    name=d['name']
    world=d['world']
    match=re.search(r'\b'+rid+r'\(\s*"[^"]+",\s*"([^"]+)",\s*(\d+),',races)
    assert int(match[2])==n==row['floor']==d['floor'] and world==row['world']
    folder=(base/row['evidence']).parent
    archive=folder/(name+'-Regions.zip')
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==row['regions_sha256']
    edition=json.loads((base/'heritage01/manifest.json').read_bytes())[n-1]
    assert edition['original']==row['regions_sha256'] and edition['world']==world
    archive=base/'heritage01'/edition['zip']
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==edition['sha256']
    sites=re.findall(r'site\((-?\d+),(\d+),(-?\d+),"([A-Z_]+)"',c)
    passed=0
    with TemporaryDirectory() as t,ZipFile(archive) as z:
        out=Path(t).resolve()
        for x,y,b,mat in sites:
            x,y,b=map(int,(x,y,b))
            k=f'{world}/region/r.{x//512}.{b//512}.mca'
            if not (out/k).exists():z.extract(k,out)
            actual=reader(out/world)(x,y,b)
            assert actual.startswith('minecraft:'),actual
            passed+=int(actual=='minecraft:'+mat.lower())
            details.append(f'| {n} | {x}, {y}, {b} | {mat.lower()} | {actual[10:]} |')
    ok+=passed;count+=len(sites)
    report.append(f"| {n} | [{name}](heritage01/{edition['zip']}) | {match[1]} | {world} | {d['zones'][0]['low']}–{d['zones'][-1]['high']} | {level} | {passed}/{len(sites)} |")
assert count==ok==19
report+=['',f'Đọc trực tiếp ZIP region của [bản nhiệm vụ](heritage01/README.md). Có {ok}/{count} mốc khớp loại khối và tọa độ. [Paper](heritage01/paper.json) đã kiểm đường ngắm từ ô liền cạnh. Chưa nhấp trong client. Tên world kỹ thuật tầng 3 vẫn là floor_03_khaz_drumm. Không thay ID tộc, thứ tự lựa chọn hoặc quyền qua cổng. Các phép thử Paper trên bản đồ dùng JAR trước khi sửa nhãn quê hương. RELEASE HOLD.','','| Tầng | X, Y, Z | Cần có | Đã xuất |','|---|---|---|---|',*details]
(base/'HOMELANDS.md').write_text('\n'.join(report)+'\n',encoding='utf8')
print(ok,count)
