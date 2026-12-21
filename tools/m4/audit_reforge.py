import sys,re,hashlib,math
from pathlib import Path
assert __debug__ and sys.argv[1].isalnum()
root=Path('review/m4')
data=(Path('.runtime_sandbox/m4_townwalk21')/('reforge-'+sys.argv[1])/'result.tsv').read_text().splitlines()
config=Path('src/main/resources/config/enhancement.yml').read_text(encoding='utf8')
costs=[int(s) for s in re.findall(r'(?m)^ +stone-cost: (\d+)',config)][:6]
pity=[int(s) for s in re.findall(r'(?m)^ +pity-threshold: (\d+)',config)][:6]
assert len(data)==2400
rows=[list(map(int,line.split())) for line in data]
for j,(id,t,k,total,craft,a,stones,left,gold) in enumerate(rows):
    assert (id,t-1)==divmod(j,6)
    assert k>0 and total==k+(0 if t==1 else rows[j-1][3])
    assert (0<craft<=k if t==1 else craft==0)
    assert a*costs[t-1]==stones and 1<=a<=pity[t-1]+1 and min(left,gold)>=0
def quant(v,q):return sorted(v)[math.ceil(len(v)*q)-1]
def line(name,v):
    return f'| {name} | {quant(v,.5)} | {quant(v,.9)} | {max(v)} |'
tab=[line('Có kiếm T1',[v[4] for v in rows[::6]])]
for t in range(6):
    tab.append(line(f'T{t+1} → T{t+2}'+(' gồm cả rèn T1' if t==0 else ''),[v[2] for v in rows[t::6]]))
tab.append(line('Từ ví trống đến T7',[v[3] for v in rows[5::6]]))
tsv='trial\tfrom_tier\tkills\tcumulative\tcraft_at\tattempts\tspent\tleft\tgold\n'+'\n'.join(data)+'\n'
body="""# Đổi sang Greatsword ở cấp 50 khi chợ trống

Số quái phải hạ trong 400 hành trình mô phỏng. Mỗi hàng nâng bậc chỉ tính phần tăng thêm. T1 đã nằm trong hàng nâng đầu tiên. Phân vị toàn tuyến tính riêng theo từng hành trình.

| Mốc | Trung vị | P90 | Cao nhất trong mẫu |
|---|---:|---:|---:|
"""+'\n'.join(tab)+"""

**Điểm nghẽn.** Người chơi đã mở Aetherion vẫn phải săn đá T1–T5 dưới hệ số chênh cấp. Đừng dùng kết quả hành trình đầu game để suy ra chi phí đổi vũ khí cuối game. Nên so sánh với phương án dùng nguyên liệu dự trữ hoặc mua tại Chợ Nexus trước khi quyết định chỉnh tỉ lệ.

Giả định Vanguard cấp 50 đã mở bảy tầng, bắt đầu với 0 vàng, 0 vật liệu, 0 đá và chưa tích lũy bảo hiểm nâng cấp. Chọn bãi 6 ở các tầng 1–5 rồi sang tầng 7 lấy đá T6. Mang số dư sang bước kế. Không mua, ghép, làm nhiệm vụ, nhận thưởng sự kiện hoặc hạ boss. Quay loài, cấp và vật liệu bằng Core, tính vàng theo ValtheraLoot, mô phỏng trừ chi phí và quay nâng theo cấu hình. Giả định luôn hạ được quái và được ghi nhận. Không phải số đo thời gian chơi, giao dịch SQLite hay Paper.

[400 hành trình](reforge.tsv) · [Mã mô phỏng](probe/ReforgeSurvey.java) · [Đối chiếu](../../tools/m4/audit_reforge.py) · [Tỷ lệ theo cấp](FIELD_ROLL.md)

Bản townwalk21. Hai lượt 01–02 dừng khi biên dịch công cụ, lượt 03 có đủ 2.400 bước. SHA-256 TSV """+hashlib.sha256(tsv.encode()).hexdigest()+'\n'
for name,text in [('reforge.tsv',tsv),('REFORGE.md',body)]:
    f=root/name
    if f.exists():assert f.read_bytes()==text.encode()
    else:f.write_bytes(text.encode())
print('\n'.join(tab))
