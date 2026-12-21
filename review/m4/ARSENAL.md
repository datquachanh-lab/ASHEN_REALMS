# M4 · Tự rèn 12 vũ khí qua bảy tầng

[Tiếp theo · Giáp, phụ kiện, sửa chữa và hoàn tất bảy món T7](ARSENAL_COSTS.md) · Chi phí vũ khí phía dưới là mốc trước khi nâng cả bộ.

**Kết quả ngoại tuyến.** Bốn nhân vật Human độc lập đã đi hết 35 bước nhiệm vụ mỗi người, nhận bảy ấn, mở cả bảy tầng và đạt cấp 50. Mỗi nhân vật giữ ba vũ khí khác instance sau khi mở lại SQLite V4. Vũ khí khởi đầu được nâng lên T7, hai món còn lại giữ T1. Không thêm vàng, đá hay nguyên liệu vào ví.

## Khi nào có thể rèn?

Tầng ghi trong ngoặc là nơi người chơi tự kiếm đủ hai loại nguyên liệu theo hành trình đã chạy. T1 là bậc sản phẩm, không đồng nghĩa có thể tự làm ở tầng 1. Giao dịch với người khác nằm ngoài phép thử.

| Lớp | Món khởi đầu ở Valthera | Món thứ hai | Món thứ ba |
|---|---|---|---|
| Vanguard | Greatsword | Longsword (2) | Warhammer (2) |
| Arcanist | Staff | Grimoire (3) | Wand (4) |
| Ranger | Longbow | Crossbow (4) | Twin Daggers (5) |
| Warden | Tower Mace | Halberd (5) | Runic Blade (6) |

Cả 12 lần rèn đều đủ nguyên liệu ngay khi giao bước 2 của tầng tương ứng, tính cả vật liệu dư các tầng trước. Không suy rộng sang nhân vật đã tiêu nguyên liệu cho giáp, ghép đá hay giao dịch.

## Đối chiếu SQLite sau khi đóng hồ sơ

| Lớp | Lượt hạ mô phỏng | Dòng giao dịch | Lượt nâng | Vàng nhận | Vàng đã chi | Vàng còn |
|---|---:|---:|---:|---:|---:|---:|
| Vanguard | 10.491 | 10.674 | 6 | 575.525 | 12.370 | 563.155 |
| Arcanist | 10.556 | 10.750 | 17 | 572.121 | 64.905 | 507.216 |
| Ranger | 10.508 | 10.698 | 13 | 574.340 | 24.840 | 549.500 |
| Warden | 10.544 | 10.742 | 21 | 574.974 | 80.785 | 494.189 |
| Tổng | 42.099 | 42.864 | 57 | 2.296.960 | 182.900 | 2.114.060 |

Bốn hồ sơ giữ lại 92,0% vàng trong mẫu chỉ chi cho ba lần rèn và nâng một vũ khí. Số lần nâng có yếu tố ngẫu nhiên. Không dùng bốn mẫu để xếp hạng chi phí lớp. Draconis cần 2.193–2.256 lượt hạ, nhiều nhất trong bảy tầng ở cả bốn hành trình. Chưa đo thời gian thực, chi phí sửa đồ hoặc thất bại khi giao chiến.

**Cần cân nhắc trước khi chốt P05–P08.** So sánh thêm ngân sách khi có giáp và sửa chữa, thời gian săn thực tại Draconis và độ chênh tiếp cận vũ khí phụ. Nếu mục tiêu là mỗi lớp đều có lựa chọn thứ hai sớm, ưu tiên xem lại cặp nguyên liệu của Halberd và Crossbow. Giữ nguyên giá, cơ chế nâng, công thức và tỷ lệ rơi hiện tại.

## Phương pháp và giới hạn

- [Kịch bản](probe/ArsenalJourney.java) dùng lớp đã chọn và cờ hướng dẫn hoàn thành. Bắt đầu cấp 1, ví rỗng và không có instance. Dùng dịch vụ Core để quyết toán, chế tạo và nâng bậc. Mô phỏng kết quả săn, chiến thắng Guardian và xác nhận nhận đồ. Kiểm mỗi giao dịch Guardian lặp không cấp lại.
- Đóng và mở lại SQLite sau mỗi tầng, tổng cộng 28 lần. Kiểm lại vàng, ví, instance, trạng thái bước 5 và quyền qua tầng. [Đối chiếu độc lập](../../tools/m4/arsenal_report.py) đọc lại ledger theo thứ tự, so SHA-256 payload, owner và generation, số dư, XP, tier, revision, công thức và thời điểm rèn với cấu hình. [Dữ liệu và hash](arsenal.json).
- Thư mục thử `.runtime_sandbox/m4_townwalk09/first-forge-Arsenal01`. Không dùng dữ liệu thật. Không có người chơi thật, Paper, PDC, GUI, kiểm chứng combat hoặc trang bị từng món trong phép thử này. RELEASE HOLD.
