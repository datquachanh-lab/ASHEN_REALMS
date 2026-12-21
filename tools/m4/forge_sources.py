"""Re-run the material source survey on isolated townwalk21 test output."""
from pathlib import Path
from hashlib import sha256
import xml.etree.ElementTree as ET
import json,subprocess,sys
assert __debug__ and sys.argv[1].isalnum()
base=Path('.runtime_sandbox/m4_townwalk21')
def digest(f):return sha256(f.read_bytes()).hexdigest()
inputs=[Path('pom.xml')]+[p for p in Path('src').rglob('*') if p.is_file()]
assert all(digest(p)==digest(base/p) for p in inputs)
for folder,n in [('focused-reports',73),('target/surefire-reports',1931)]:
    suites=[ET.parse(p).getroot() for p in (base/folder).glob('TEST-*.xml')]
    assert [sum(int(t.get(k)) for t in suites) for k in ('tests','failures','errors','skipped')]==[n,0,0,0]
out=base/('survey-'+sys.argv[1])
out.mkdir()
cp=suites[0].find('.//property[@name="java.class.path"]').get('value').replace(chr(92),'/')
assert (base/'target/classes').resolve().as_posix() in cp
args=out/'args.txt'
args.write_text('-cp\n"'+out.resolve().as_posix()+';'+cp+'"\n')
probe=Path('review/m4/probe/ForgeSourceSurvey.java')
subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(args),'-d',str(out),str(probe)],check=True)
f=out/'result.tsv'
with f.open('xb') as stream:
    subprocess.run(['java','-Dfile.encoding=UTF-8','-Dstdout.encoding=UTF-8','@'+str(args),'qa.ForgeSourceSurvey',str(out)],stdout=stream,check=True)
assert f.read_bytes()==(base/'survey/result.tsv').read_bytes()
data=f.read_text(encoding='utf8').splitlines()
assert len(data)==15 and data[-1]=='total=700 wrong=0'
assert [s.split('\t')[0] for s in data[:-1]]==[f'mat_floor_{i:02}' for i in range(1,15)]
rows=['| '+' | '.join(s.split('\t'))+' |' for s in data[:-1]]
page="""# Nguyên liệu Lò Rèn · Các bãi săn đầu tầng

Mẫu lấy từ tâm thành ở cấp khởi điểm từng tầng. Tỉ lệ theo mỗi lần hạ đúng loài trong điều kiện mẫu, chưa tính sự kiện. Khi đổi cấp hoặc vị trí, dùng `/ashen hunt mat_floor_01` với mã tương ứng để tính lại. Xem [hướng dẫn Lò Rèn](QUEST_ROUTE.md).

| Mã | Tên | Thế giới | Cấp mẫu | Quái và cấp ở bãi | Tỉ lệ | Lối vào từ thành |
|---|---|---|---:|---|---:|---|
"""+'\n'.join(rows)+"""

Đối chiếu offline 14 mã × cấp 1–50 tại tâm thành với dữ liệu FieldSources, kiểm tên quái, khoảng cấp, bãi và khả năng tạo tuyến. Các mức thấp hơn cấp mở tầng chỉ dùng để kiểm hàm chọn bãi. Chưa đo tần suất rơi thực hay thao tác trong client.

[Kịch bản](probe/ForgeSourceSurvey.java) · [Bộ kiểm](../../tools/m4/forge_sources.py)
"""
path=Path('review/m4/FORGE_SOURCES.md')
if path.exists():assert path.read_text(encoding='utf8')==page
else:
    with path.open('x',encoding='utf8') as fp:fp.write(page)
print(data[-1],digest(f))
