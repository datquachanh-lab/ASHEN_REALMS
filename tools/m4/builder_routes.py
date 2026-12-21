"""Portable, deterministic merge. Keep the accepted seven-floor builder archive intact."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import hashlib,io,re,json,sys

if not __debug__:raise RuntimeError('assertions required')
root=Path(__file__).resolve().parents[2]
d=root/'review/m4'
old=d/'M4-Builder-Seven.zip'
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(old.read_bytes())=='67301eb509280102550cd54d32ca8d7f76f4f836afeb4ef043aef76a4f7e1294'
with ZipFile(old) as z:
    assert z.testzip() is None
    files={n:z.read(n) for n in z.namelist()}
assert len(files)==12
for n in ('UPPER_BUILD.html','upper-build.json','arena-roads.json','FARM_ROUTE_V4.html','ARENA_ROADS.html'):
    assert files[n]==(d/n).read_bytes()
files['ROUTE_BOOK.html']=(d/'ROUTE_BOOK.html').read_bytes()
pg=files['ROUTE_BOOK.html'].decode()
maps=json.loads(pg.split('const worlds=',1)[1].split(",sha='",1)[0])
original=json.loads(files['upper-build.json'])['floors']
assert len(original)==len(maps)==7
for f,g in zip(original,maps):
    assert len(g.pop('paths'))==65
    for item in g['minis']+[g['guardian']]:del item['name']
    assert f==g
files['START.txt']=('''ASHEN REALMS / M4 / BẢY TẦNG / V4

Giải nén toàn bộ trước khi mở. Không cần mạng, cài mod hoặc chạy server.

1. Mở ROUTE_BOOK.html để xem đường săn. Tầng 1 Valthera được chọn sẵn.
   Chọn nơi xuất phát và đích đến. Chọn Toàn tầng để xem vị trí tương đối.
   Dùng hai mũi tên để di chuyển giữa các mốc hoặc chọn trực tiếp trong danh sách.
   Xuất CSV từng tuyến. Tọa độ Y trống là chưa có số đo. Không mặc định là Y=0.
   Gồm 252 tuyến bãi, 196 tuyến mini boss và 7 tuyến Guardian đi từ thành.
   Mốc chờ mini boss nằm trong sân. Không đặt NPC an toàn tại đó.

2. Dùng UPPER_BUILD.html để tra nền theo từng hàng Z và chỗ cần bắc cầu.
   Đọc VALTHERA_BUILD_BRIEF.md khi bắt đầu tầng 1. Dùng upper-build.json cho cả bảy tầng.
   Dùng ARENA_ROADS.html, MINI_PADS.md và GUARDIAN_FLANKS.md để chừa khoảng trống cho boss.
   FARM_ROUTE_V4.html và FIELD_GUIDE.html giúp chọn bãi theo cấp và tra vật liệu.

3. Đo chiều cao, độ dốc, khoảng trống, kiểm từng đường và điểm đáp trên save thử riêng.
   Khoảng cách trong sổ đường là tổng các đoạn nối mốc X/Z. Người chơi có thể rẽ sớm.
   Bản vẽ chưa chứng minh đi được trên địa hình thật. Chưa phê duyệt phát hành.

''' +files['START.txt'].decode().split('\n',2)[-1]).encode('utf8')
files['SHA256.txt']=''.join(sha(data)+'  '+n+'\n' for n,data in sorted(files.items())).encode('ascii')
buf=io.BytesIO()
with ZipFile(buf,'w') as z:
    for n,b in sorted(files.items()):
        assert Path(n).name==n
        if n.endswith('.html'):
            assert not re.search(r'<(?:script|img|iframe)[^>]*\bsrc=["\x27]https?://',b.decode(),re.I)
        z.writestr(ZipInfo(n),b,compress_type=ZIP_DEFLATED,compresslevel=9)
target=d/'M4-Builder-Seven-Routes.zip'
if sys.argv[1:]==['--write'] and (not target.exists() or sha(target.read_bytes())=='f4465391209b9819db10eb569f0355ce4d8b8a7668fe899a48a0f49f697e9d6c'):target.write_bytes(buf.getvalue())
assert buf.getvalue()==target.read_bytes()
with ZipFile(target) as z:
    assert z.testzip() is None and len(z.namelist())==14
    for n,b in files.items():assert z.read(n)==b
print(target.name,target.stat().st_size,sha(target.read_bytes()))
