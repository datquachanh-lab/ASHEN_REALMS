"""Validate independent per-zone roll series and publish the full table."""
import sys,math,hashlib
from pathlib import Path
assert __debug__ and sys.argv[1].isalnum()
base=Path('.runtime_sandbox/m4_townwalk21')
out=base/('fieldroll-'+sys.argv[1])
docs=Path('review/m4')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
jar=sha(base/'target/AshenRPG.jar')
assert jar=='815f688a5b451b942d55eed92a96c8809cb32d98f1a04a2d1fbe0905b921a4d0'
import zipfile
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
    classes=base/'target/classes'
    paths=[p for p in classes.rglob('*') if p.is_file() and p.suffix in ('.yml','.class')]
    assert len(paths)>754 and all(z.read(p.relative_to(classes).as_posix())==p.read_bytes() for p in paths)
raw=(out/'result.tsv').read_text().splitlines()
keys=set()
main=[]
checks=[]
for line in raw:
    fields=line.split()
    f,i,l,n,e,c,h1,u1,h2,u2,h3,u3,entry=map(int,fields[:13])
    key=f,i,l
    assert key not in keys and 1<=l<=50 and n==50000 and l>=entry
    keys.add(key)
    assert int(fields[14])==774411000+f*10000+(i-1)*100+l
    assert all(0<h<=n and h<=u for h,u in ((h1,u1),(h2,u2),(h3,u3)))
    p=float(fields[13])/100
    for prob,k in ((p,h3),(e/100,c)):
        z=abs(k-n*prob)/math.sqrt(n*prob*(1-prob))
        assert z<5,(key,z)
        checks.append(z)
    if l==entry:
        t90=math.ceil(math.log(.1)/math.log1p(-p))
        main.append(f'| {f}.{i} | {l} | {u1/500:.2f} | {u2/500:.2f} | {u3/500:.2f} | {100*p:.2f}% | {h3/500:.2f}% | {t90} |')
assert len(keys)==154 and len(main)==42
assert {(f,i) for f,i,l in keys if l==50}=={(f,i) for f in range(1,8) for i in range(1,7)}
tsv='floor zone level samples elite_pct elites hits_a units_a hits_b units_b hits_stone units_stone low stone_pct seed'.replace(' ','\t')+'\n'+'\n'.join(raw)+'\n'
page=f"""# Săn nguyên liệu và đá nâng cấp ở 42 bãi

[Chi tiết 154 tổ hợp bãi và cấp](field-roll.tsv) · [Nguồn Lò Rèn](FORGE_SOURCES.md) · [Nhịp sinh](HUNT_PACE.md)

Ở Valthera bãi 1, cấp 1, xác suất rơi ít nhất một viên đá T1 mỗi lượt là 4,81%. Sau 20 lượt vẫn còn {(1-.0481)**20:.1%} khả năng chưa thấy đá. Cấp 50 quay lại đây chỉ còn 0,2405% mỗi lượt. Khi cần đá T6, so sánh cả Draconis và Aetherion ở cùng cấp, vì cả hai cùng rơi đá T6.

Mỗi dòng lấy cấp thấp nhất của bãi. A và B là số đơn vị hai nguyên liệu theo thứ tự mã tăng dần trong tầng, tính trên 100 lượt hạ. Đá cũng tính theo viên trên 100 lượt. Hai cột % tính lượt có ít nhất một viên. Cột cuối là số lượt để có ít nhất 90% cơ hội gặp lần rơi đầu tiên theo xác suất Core, giả định độc lập và cấp cố định. Không bảo đảm rơi ở lượt đó.

| Tầng.bãi | Cấp | A | B | Đá | Core | Đo | Lượt 90% |
|---|---:|---:|---:|---:|---:|---:|---:|
""" +'\n'.join(main)+f"""

## Cách kiểm

[Hàm gọi Core](probe/FieldRollSurvey.java) · [Chạy](../../tools/m4/field_roll.py) · [Đối chiếu](../../tools/m4/audit_field_roll.py)

7.700.000 lượt ngoại tuyến, 50.000 mỗi tổ hợp. Lấy cấp đầu, cuối, cuối cộng sáu giới hạn ở 50 và cấp 50, bỏ trùng. Mỗi lượt quay loài theo zone.roll, cấp tại waypoint và vật liệu bằng hàm của tầng. Đối chiếu tỷ lệ tinh anh với cấu hình và đá với FieldSources.stonePercent. Sai lệch chuẩn hóa lớn nhất {max(checks):.3f} trên 308 đối chiếu, ngưỡng cảnh báo 5. Hai nguyên liệu chỉ thống kê sản lượng và kiểm mã, chưa đối chiếu xác suất lý thuyết. Không đo Paper, combat, tốc độ farm, tổ đội, sự kiện hay ghi ví. Chưa thay đổi cân bằng.

Candidate {jar}. SHA-256 bảng TSV {hashlib.sha256(tsv.encode()).hexdigest()}.
"""
for name,data in [('field-roll.tsv',tsv),('FIELD_ROLL.md',page)]:
    path=docs/name
    if path.exists():assert path.read_bytes()==data.encode()
    else:path.write_bytes(data.encode())
print(len(keys),max(checks))
