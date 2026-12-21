"""Run from the worktree root. Uses the existing offline m4_supply classes only."""
from pathlib import Path
import hashlib, csv, json, subprocess, tempfile, os
from collections import defaultdict

if not __debug__:raise RuntimeError("checks required")
root=Path.cwd()
base=root/".runtime_sandbox/m4_supply"
dst=root/"review/m4"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
jar=base/"target/AshenRPG.jar"
assert sha(jar)=="c637057ff5d8a189134a6c8a6336475d861c4362b008f3104eb59db3610c7ff2"
source=root/"tools/m4/ForgeSurvey.java"
assert all((base/p).read_bytes()==p.read_bytes() for p in Path("src").rglob("*") if p.is_file())
assert (base/'pom.xml').read_bytes()==Path('pom.xml').read_bytes()
args=(base/'fixture.args').read_text()
with tempfile.TemporaryDirectory(dir=base,prefix="survey_") as folder:
    work=Path(folder)
    assert args.count('".;')==1 and os.name=='nt'
    cp=work/'probe.args'
    cp.write_text(args.replace('".;', '"'+work.name+';'),encoding='utf8')
    subprocess.run(['javac','-encoding','UTF-8','-proc:none','@'+str(cp),'-d',str(work),str(source)],check=True,cwd=base)
    for file in ['initial.tsv','repeat.tsv']:
        subprocess.run(['java','-Xmx500m','@'+str(cp),'com.ashenrealms.rpg.world.valthera.ForgeSurvey',str(work/file)],check=True,cwd=base)
    assert sha(work/'initial.tsv')==sha(work/'repeat.tsv')
    data=(work/'initial.tsv').read_text(encoding='utf8')
rows=list(csv.DictReader(data.splitlines(),delimiter='\t'))
assert len(rows)==168
groups=defaultdict(dict)
for row in rows:
    f,n,l,k=[int(row[key]) for key in ('floor','zone','level','interval')]
    assert 1<=f<=7 and 1<=n<=6 and k in (0,26)
    assert int(row['p90'])>=int(row['p50'])>=0
    assert sum(int(row[v]) for v in ('goldLast','stoneLast','both','free'))==2000
    assert float(row['stone100'])>0 and float(row['stoneMini'])>0
    assert k not in groups[f,n,l]
    groups[f,n,l][k]=row
assert len(groups)==84 and all(set(g)=={0,26} for g in groups.values())
out=dst/'forge-survey.tsv'
out.write_text(data,encoding='utf8',newline='\n')
notes="""# Chi phí săn để nâng một món

[Bảng số liệu](forge-survey.tsv) · [Mã mô phỏng](../../tools/m4/ForgeSurvey.java) · [Kiểm tra và xuất bảng](../../tools/m4/forge_survey.py) · [Lò Rèn](NEXUS.md)

## Đọc kết quả

Mỗi dòng là một khu với cấp nhân vật cố định ở đầu hoặc cuối dải cấp. Cột **Săn khu** tính quái thường và tinh anh theo trọng số sinh. Cột **Kèm mini** thay lần hạ thứ 26, 52, 78… bằng một mini boss chọn đều từ bốn sân của tầng. Đây là giả định để so sánh nguồn đồ. Mô phỏng không thay đổi tỷ lệ spawn. Không suy thời gian từ số lượt vì còn khóa sân 600 giây, tranh chấp, quãng đường và thời gian chiến đấu.

- Hai số mỗi ô là trung vị và phân vị 90 của số lần hạ để có đủ chi phí cho đến khi nâng thành công. P90 là mức mà khoảng 90% mẫu không vượt quá. Số 0 nghĩa là trợ cấp đủ, vẫn phải làm nhiệm vụ.
- Mô phỏng một món đã ở bậc tương ứng, chưa có điểm bảo hiểm. Ở tầng 1–6 chỉ cộng vàng và đá hai nhiệm vụ đầu, trừ giá Greatsword ở tầng 1. Không mang số dư tầng trước hay tính thêm loot lúc làm nhiệm vụ. Tầng 7 là phép đo tùy chọn nâng thêm một món T6 với ví rỗng. Người đã có bằng chứng T7 hợp lệ không phải nâng T8.
- Mỗi khu và cấp lấy 20.000 mẫu quái trong khu cùng 20.000 mẫu mini bằng quy tắc chọn cấp, bảng rơi và hệ số chênh cấp của Core. Lấy lại mẫu theo cặp vàng và đá, 2.000 hành trình cho mỗi phương án. Cùng hạt giống trong hai phương án. Không tính mua bán, ghép đá, sự kiện, Guardian, sửa đồ hoặc tăng cấp trong lúc săn.
- Cột đá/100 chỉ tính quái trong khu. **Nút thắt** ghi tài nguyên thường đạt đủ sau cùng trong phương án kèm mini. Mỗi dòng dựa trên cùng một tập mẫu, không dùng chênh lệch nhỏ để xếp hạng khu.

| Tầng | Khu | Cấp | Đá/100 | Săn khu P50 / P90 | Kèm mini P50 / P90 | Nút thắt |
|---:|---|---:|---:|---:|---:|---|
"""
for (f,n,l),g in sorted(groups.items()):
    a,b=g[0],g[26]
    assert a['stone100']==b['stone100'] and a['name']==b['name']
    last=max(('goldLast','stoneLast','both','free'),key=lambda k:int(b[k]))
    label=dict(goldLast='Vàng',stoneLast='Đá',both='Cả hai',free='Đủ sẵn')[last]
    notes+=f"| {f} | {a['name']} | {l} | {float(a['stone100']):.2f} | {a['p50']} / {a['p90']} | {b['p50']} / {b['p90']} | {label} |\n"
notes+="""
## Kiểm tra chi phí và bảo hiểm

Tỷ lệ áp dụng cho từng lần thử trước bảo hiểm. Khi đủ số lần trượt liên tiếp ở bậc đích, lần tiếp theo thành công. Chi phí tối đa trong bảng là tổng cho một lần lên bậc, trước khi trừ trợ cấp.

| Bậc | Thành công | Lượt tối đa | Đá tối đa | Vàng tối đa | Đá hỗ trợ | Vàng hỗ trợ ròng |
|---|---:|---:|---:|---:|---:|---:|
"""
for f in range(1,7):
    r=next(r for r in rows if int(r['floor'])==f)
    attempts=int(r['pity'])+1
    notes+=f"| T{f} → T{f+1} | {float(r['chance']):.0%} | {attempts} | {attempts*int(r['stoneCost'])} | {attempts*int(r['goldCost'])} | {r['grant']} | {r['cash']} |\n"
a,b=groups[6,6,45][0],groups[6,6,45][26]
notes+=f"""
## Đề xuất kiểm chứng

Ở {a['name']} cấp 45, đá đạt đủ sau cùng trong {a['stoneLast']}/2.000 mẫu chỉ săn khu. Khi kèm mini, vàng đạt đủ sau cùng trong {b['goldLast']}/2.000 mẫu. Cần đo riêng thời gian đi lại, chờ sân và thời gian hạ quái ở Draconis trước khi đổi chi phí. Việc thêm mini có thể giảm số lượt nhưng chưa chứng minh giảm thời gian thực.

Đã chạy hai lượt độc lập cùng hạt giống 763144059, kết quả trùng từng byte. Kiểm cấu hình và lớp Core tại bản m4_supply. Mô phỏng ngoại tuyến, không xác nhận tỷ lệ quan sát trên client. RELEASE HOLD.

- JAR đối chiếu \x60{sha(jar)}\x60
- Mã đo \x60{sha(source)}\x60
- TSV \x60{sha(out)}\x60
"""
(dst/'FORGE_SURVEY.md').write_text(notes,encoding='utf8')
print(len(rows),sha(out))
