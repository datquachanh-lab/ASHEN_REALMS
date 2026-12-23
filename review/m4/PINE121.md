# Summit121 · Có thể rèn vũ khí đầu tiên từ ví trống không?

**Có trong bốn hành trình offline của Human.** Bản thử tắt quà tập luyện như gói Summit120. Không cộng vàng hay ghi nguyên liệu vào ví bằng mã chuẩn bị dữ liệu.

## Từ hồ sơ mới đến vũ khí đã lưu

[Số liệu và mã băm](pine121-offline.json) · 41/41 ca tập trung, 2.162/2.162 hồi quy. Hai lượt cho số liệu trùng nhau. Giữ nguyên Core của Summit120.

[Phép thử](../../src/test/java/com/ashenrealms/rpg/database/EarnedWeaponTest.java) mở bốn SQLite V4 tạm. Mỗi nhân vật chọn Human nam. Kiểm chọn lớp bị chặn trước khi xác nhận hoàn thành hướng dẫn qua API. Sau khi chọn lớp, thử rèn khi số dư bằng 0. Không có instance được tạo. Dùng đúng [lựa chọn của Lò Rèn](../../src/test/java/com/ashenrealms/rpg/gui/StarterSelection.java).

| Lớp | Vũ khí | Giá | Quái thường đã hạ | Vàng trước rèn | Mảnh / lõi trước rèn | Vàng còn lại |
|---|---|---:|---:|---:|---:|---:|
| Vanguard | Greatsword | 150 | 13 | 150 | 6 / 2 | 0 |
| Arcanist | Staff | 160 | 14 | 163 | 6 / 2 | 3 |
| Ranger | Longbow | 155 | 14 | 163 | 6 / 2 | 8 |
| Warden | Tower Mace | 165 | 15 | 177 | 6 / 3 | 12 |

Đây là số đo của seed 121. Đầu vào là các lượt hạ tổng hợp tại Rừng Thông. Core áp dụng cấp độ, bảng rơi, hệ số chống farm, điểm kinh nghiệm, ví và biên nhận. Kiểm lại biên nhận đầu, từng số dư, trừ phí, owner, generation, Tier và một lần gọi hàm giao thử. Sau khi mở lại DB, phát lại cùng mã rèn không gọi giao lần nữa. Còn đúng một instance, mỗi biên nhận đã giao còn nguyên checksum.

## Phân bố số lần hạ

[Mô phỏng](../../src/test/java/com/ashenrealms/rpg/world/valthera/PineHarvest.java) dùng cùng 4.096 seed 0–4095 cho mỗi lớp. Chọn quái thường theo vùng đầu của Valthera V4, bỏ qua tinh anh. Tính lại cấp sau mỗi lần hạ. Đối chiếu số lần hạ của seed 121 với thử nghiệm SQLite ở cả bốn lớp.

| Lớp | Trung vị | Phân vị 90 | Cao nhất mẫu | Thiếu mảnh sau 27 | Thiếu lõi sau 27 |
|---|---:|---:|---:|---:|---:|
| Vanguard | 14 | 27 | 99 | 11 | 398 |
| Arcanist | 15 | 27 | 99 | 3 | 398 |
| Ranger | 14 | 27 | 99 | 3 | 398 |
| Warden | 15 | 27 | 99 | 3 | 398 |

**Mossy Stone Core** là nguyên nhân chính của các lượt kéo dài. 398/4.096 lượt mỗi lớp thiếu lõi sau 27 quái, khoảng 9,72%. Không có lượt nào còn thiếu vàng ở mốc đó. Các nhóm thiếu có thể trùng nhau. Khi thiếu lõi, dùng `/ashen blacksmith cost` rồi nhấn **Tìm bãi** hoặc tra `/ashen hunt mat_floor_02`. Chưa thay tỷ lệ rơi.

Không quy đổi thành số phút. Mẫu không tính thời gian tìm quái, chết, tranh bãi, lập đội, nhiệm vụ, chợ hay sự kiện. Chưa đo sát thương, thao tác tập luyện, click rèn hay ItemStack trên Paper. Chưa chứng minh bảo đảm rơi trước mốc 99. RELEASE HOLD.
