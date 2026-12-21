# Tầng 2 · Aethelgard đến Trảng đom đóm

![Mái hồng của Lyra phía tây, lò Theren phía đông và vòm hạt sáng](court.png)

[Mẫu 12 mảnh](Sylvaris-Glade.zip) · [Tọa độ từng mảnh](tiles.json) · [Kết quả kiểm tĩnh](routes.json) · [Bản đồ gốc M4](../../../m4/MAP_BUILDER.html)

Đây là một phần của world riêng floor_02_sylvaris, X −96…175, Y 42…149, Z −320…47. Không có cổng về Z 84 trong bản cắt. Chưa gắn vào save. Chỉ dùng thử trên bản sao trống. Khi nhập phải đối chiếu min_xyz của từng mảnh, offset nội bộ bằng 0.

| Điểm nhìn | Ngày | Đêm |
|---|---|---|
| Quảng trường và hai nhà dịch vụ | [Toàn cảnh](court.png) | [Đèn dưới tán](court-night.png) |
| Từ tâm thành nhìn về bắc | [Vòm hạt sáng](grove.png) | [Lối rừng](grove-night.png) |
| Sylvan Forger Theren | [Lò rèn](forge.png) | [Bếp hổ phách](forge-night.png) |
| Elder Lyra | [Nhà sách](lyra.png) | [Tầng mái](lyra-night.png) |
| Lối qua suối | [Cầu](trail.png) | [Đường đèn](trail-night.png) |
| Cửa bãi cấp 9–11 | [Bướm ngọc](glade.png) | [Cánh sáng](glade-night.png) |

Ảnh Vista dựng từ dữ liệu khối, ánh sáng, hình bậc, kính và lá xấp xỉ. Đường lát dẫn từ (0,70,0) qua (14,70,−120), (41,70,−171) rồi vào (70,70,−228). Tượng bướm ở phía xa giữ khoảng trống phía trên bãi. Theo cấu hình terrain_v4.json và grade-book.json. Tọa độ (230,−220) trong lượt kiểm mặt phẳng cũ không dùng để xây.

## Kết quả offline

- Kiểm 18.821 cột yêu cầu trong phạm vi, 0 vật cản. Đọc ngược 12 mảnh Sponge v3 với 10.810.368 vị trí, 3.337.694 khối khác không khí.
- Tìm được đường 298 bước ô lưới tới bãi, 64 bước tới bên trong mỗi nhà qua tọa độ NPC. Không thay đổi danh sách nền hợp lệ của M4.
- 3.483 tâm tiềm năng trên mặt nạ đa giác raster, cách tâm bãi 18–44 khối, đủ 5 × 5 ô nền và 4 ô cao, có ở cả bốn hướng phần tư. Các tâm có thể chồng lấn. Đây không phải số quái có thể sinh đồng thời. Cấu hình tinh anh 2%. Chưa đo trên địa hình này bằng Paper, client hoặc Skydive.
- Tái tạo từ gốc worktree bằng `python -B -X utf8 tools/m5/sylvaris.py <thư-mục-mới>` và `java tools/m5/Vista.java <thư-mục-mới> 850 sylvaris`. SHA-256 ZIP đã kiểm `7a22c6711998081f7d48ab0775cbf81185ddc58801b124a2f3b8dea1aeabce4a`.

RELEASE HOLD.
