# Summit104 · Guardian bảy tầng

**Bản thử cục bộ, RELEASE HOLD.** [Đối chiếu ZIP và hai lượt Paper](summit104-paper.json) · [Công cụ tái kiểm](../../tools/m6/summit104.py)

Gói `.runtime_sandbox/Summit104-private.zip` có SHA-256 `6702129181c59a357c88e008e616347a898b95f42383ae7ea8979e3916cd917b`. Giữ 740 tệp của [Summit100](SUMMIT100.md), thay duy nhất AshenRPG.jar bằng [Core 103](../m4/warden103-offline.json). Sáu tệp class mới hoặc đổi nội dung đều thuộc cảnh báo Guardian. Không chứa trình quan sát hoặc plugin QA. Lượt tạo ZIP đầu tiên gặp lỗi đọc lại chỉ mục trong RAM do dùng chung ZipInfo. Đã sửa trình ghi để sao chép chỉ mục. Kiểm lại toàn bộ ZIP từ đĩa trước khi chạy.

| Phạm vi | Kết quả |
|---|---|
| Paper 1.21.4 build 232 | Khởi động 28,583 giây, mở lại 18,380 giây. Cả hai thoát mã 0, giữ 9 ID thế giới, hai gói tài nguyên qua localhost, SQLite V4 toàn vẹn, 0 hồ sơ. |
| [Valthera](../m4/ECLIPSE101.md#townwalk102) | GuardianFight sau chuyển đổi khớp lớp đo trên Core 101. Chỉ đo combo Nhật Thực. |
| [Tầng 2–7](../m4/WARDEN103.md) | WardenFight sau chuyển đổi khớp lớp đo trên Core 103. Kiểm riêng 48 chiêu, hai vị trí mỗi chiêu trên bản sao có công cụ QA. |
| Tích hợp | Bảy plugin được nhận diện. AuthMe và NMinimap có log kích hoạt. Giữ tắt radar quái và dấu người khác kể cả đồng đội. |

Mỗi lượt còn 15 cảnh báo mốc minimap trước khi thế giới sẵn sàng và lỗi lấy khóa Yggdrasil khi ngoại tuyến. Giữ giới hạn hỗ trợ phiên bản [Compass88](../m4/COMPASS88.md). Không đăng nhập, không đo client, sát thương, lượt chơi tự nhiên hay tải đồng thời. Kết quả đo hình học trên bản sao không chứng nhận trận đánh trong ZIP.

Đọc lại bằng `python -B tools/m6/check_warden104.py --report-only` và `python -B tools/m6/summit104.py --report-only` khi cổng localhost 25755 trống. Chỉ dùng `--run` trên máy QA Windows JDK 21 có cache tương ứng và thư mục đích chưa tồn tại.
