# Summit100 · Giới hạn thông tin trên minimap

**Sandbox localhost · RELEASE HOLD.** [Đối chứng](privacy100-paper.json) · [ZIP riêng](summit100-paper.json) · [Tọa độ mốc](markers99.json)

## Điều chỉnh

Trong bản thử này, minimap hiển thị vị trí của chính người xem và các mốc công cộng. Tắt dấu người khác, kể cả đồng đội, bằng cấu hình `markers.another-players-marker` rỗng. Tắt `markers.mob-radar.enable` để tùy chọn cá nhân không bật lại radar quái. Giữ nguyên HUD tổ đội, quy tắc combat, gói tài nguyên, Core 97 và SQLite V4. Đây là lựa chọn thận trọng cho bản thử, chưa có quyết định về chia sẻ vị trí đồng đội sau đăng nhập.

Bản Summit99 có dấu player_small và mặc định radar quái tắt ở cấp người dùng. Khi kiểm đường tạo dấu người chơi khác, chưa thấy bước yêu cầu xác nhận AuthMe. Phép thử dưới đây không chứng minh từng có người chưa đăng nhập xem được tọa độ thật.

## Kết quả trên Paper

[Công cụ kiểm](../../tools/m6/Privacy100Probe.java) gọi trực tiếp các phương thức listener NMinimap đã đăng ký với chín ngữ cảnh thế giới mô phỏng. Mỗi ngữ cảnh có người xem và hai người chơi mô phỏng cách 6 và 130 khối.

| Quan sát | Summit99 | Summit100 |
|---|---:|---:|
| Dấu người ở gần | 9 | 0 |
| Dấu người ở xa | 0 | 0 |
| Dấu bản thân | 9 | 9 |
| Tổng mốc cổng và Thợ Rèn | 24 | 24 |

Ở cấu hình mới, phép thử sẽ thất bại nếu đường tạo dấu người khác truy vấn danh sách người chơi. Radar bị tắt toàn cục, không trả dấu khi mô phỏng tùy chọn cá nhân bật. Không tạo quái, ghi tùy chọn tài khoản hay mở Minecraft.

Sau hai lần đo, đã gỡ công cụ khỏi bản sao và khởi động lại. Core, AuthMe và NMinimap không có hàng người chơi. Lần kiểm hash đầu dừng do Bukkit đổi chuỗi rỗng từ nháy kép thành nháy đơn. Đã đối chiếu toàn bộ YAML và chỉ thấy khác cách viết này. Trình tạo dùng đúng dạng Bukkit lưu, giữ kiểm tra SHA-256.

Hai lượt chạy trực tiếp từ ZIP cuối đều dừng với mã 0, giữ đúng 9/9 ID thế giới và SQLite V4 toàn vẹn. Paper sẵn sàng sau 28,222 giây và 18,257 giây khi mở lại. Mỗi lượt ghi 15 cảnh báo mốc tĩnh trước khi tải xong thế giới. Kiểm tra bộ lọc sau khi tải đủ thế giới dùng công cụ đo riêng. ZIP cuối không có người chơi đăng nhập.

## Tái kiểm

[privacy100.py](../../tools/m6/privacy100.py) dùng cache và điều kiện cô lập của [Summit99](SUMMIT99.md). Gói cục bộ `.runtime_sandbox/Summit100-private.zip` giữ nguyên 740/741 tệp, chỉ thay hai tùy chọn trong cấu hình NMinimap. Không chứa công cụ đo. SHA-256 `23f441d021bc2f2aa134d370f3a99a2b56d56a9a93116180a197d748c93a8555`.

- Đọc lại bằng chứng qua `python -B tools/m6/privacy100.py --report-only` hoặc `--kit-report`.
- Trên máy QA có cổng localhost 25755 trống và thư mục đích chưa tồn tại, `--kit-run` thử ZIP cuối và restart. Để tạo lại từ Summit99, dùng `--run` rồi `--stage` trong môi trường trống.
- Chưa kiểm luồng đăng nhập, giao thức gửi bản đồ hoặc hình ảnh thật trên client. Cảnh báo khóa Yggdrasil trong môi trường offline và giới hạn hỗ trợ phiên bản của Summit98 vẫn còn.
