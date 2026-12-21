"""Build the runtime overlay without rewriting the historical balance sheet."""
from pathlib import Path
import yaml
from math import ceil

root = Path(__file__).resolve().parents[2]
def data(name):
    return yaml.safe_load((root/"src/main/resources/config"/(name+".yml")).read_text(encoding="utf8"))

stats = data("valthera_balance")["species"]
names = data("valthera")["mobs"]
profiles = data("valthera_behaviour")["profiles"]
lines = [
    "# Valthera · Thông số chiến đấu hiện hành",
    "",
    "Với 18 loài dưới đây, Poise và tốc độ đi/chạy lấy từ thiết kế chuyển động đã khóa. Hai cột đó thay thế số thử trong [bảng cân bằng trước](BALANCE.md). HP, ATK, DEF, RES và phần thưởng giữ nguyên. Đơn vị tốc độ là thuộc tính di chuyển của Paper. Tốc độ chạy là mục tiêu của bộ tìm đường, chưa đo quãng đường thực tế.",
    "",
    "| Loài | HP | ATK | DEF | RES | Poise cũ → mới | Đi / chạy | Phát hiện / giới hạn truy đuổi (khối) |",
    "|---|---:|---:|---:|---:|---:|---:|---:|"
]
for key,p in profiles.items():
    m=p["movement"]
    s=stats[key]
    lines.append(f"| {names[key]['display_name']} | {s['hp']} | {s['damage']} | {s['def']} | {s['res']} | {s['poise']} → {m['poise']} | {m['walk_speed']:.2f} / {m['run_speed']:.2f} | {m['aggro_range']} / {m['leash_range']} |")
lines += ["", "## Nhịp kỹ năng", "",
    "Tính theo tick, mỗi giai đoạn làm tròn lên riêng. Hồi chiêu tính từ lúc bắt đầu vận. Cột sát thương là tổng lý thuyết trước phòng thủ khi tất cả nhịp đều trúng. Vùng trúng mô tả ý đồ gốc. Đạn quét từng đoạn theo tick, đòn lao kiểm quãng đường thực đã đi. Xem [bằng chứng Paper](VALTHERA.md).",
    "",
    "| Loài | Chiêu | Báo / hiệu lực / hồi thế | Hồi chiêu (giây) | ATK × hệ số | Vùng dự kiến |",
    "|---|---|---:|---:|---:|---|"]
for key,p in profiles.items():
    for skill in p["skills"]:
        timing=" / ".join(str(ceil(skill[k+"_ms"]/50)) for k in ("windup","active","recovery"))
        lines.append(f"| {names[key]['display_name']} | {skill['name']} | {timing} | {skill['cd_s']} | {stats[key]['damage']*skill['dmg_mult']:.2f} | {skill['shape']} |")
lines += ["", "## Các hệ số đang thử trong sandbox", "",
    "Tài liệu gốc nêu tên một số trạng thái nhưng không định lượng toàn bộ. Các giá trị dưới đây cần đối chiếu khi có người chơi.",
    "",
    "- Chảy máu I, II và độc lần lượt dùng 8%, 12% và 6% ATK nền mỗi 0,5 giây. Cùng loại làm mới thời hạn. Gale-Eye Snipe gây choáng ngắn 0,5 giây và chảy máu 3 giây.",
    "- Làm chậm I/II giảm 15%/30%. Xuyên giáp dùng 25%, nghiền Poise nhân 1,5 sát thương Poise. Hiệu ứng giảm công áp dụng vào lúc chốt thông số đòn.",
    "- Vận tốc đẩy ngang/dọc thường 0,55/0,18, mạnh 0,85/0,28, hất lên 0,12/0,52. Đạn thường đi 1,6 khối mỗi tick, đạn xuyên đi 2,4 khối. Ba tia quạt tách nhau 12 độ.",
    "- Di chuyển trên mặt đất dùng thân Husk. Chưa hoàn tất quỹ đạo bổ nhào từ trên cao của Scavenger Crow."]
(root/"review/m4/BEHAVIOUR.md").write_text("\n".join(lines)+"\n", encoding="utf8")
