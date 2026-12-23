# Summit107 · Danh sách người chơi M6

**Đã xác minh khởi động và mở lại trên localhost. Hiển thị trong game chưa kiểm. RELEASE HOLD.**

[Bằng chứng](summit107-paper.json) · [Công cụ đóng gói](../../tools/m6/summit107.py) · [Nội dung bảng](../../tools/m6/placeholder/tab-section.yml)

Gói riêng `.runtime_sandbox/Summit107-private.zip` giữ nguyên 743 tệp của [Summit106](VISITS106.md). Thêm TAB 6.3.0, PlaceholderAPI 2.12.3, AshenPlaceholders và hai tệp cấu hình. SHA-256 gói là `bc45745e8356aa8a75028c973798356313d780d2d4dabdf57e759db44a678993`. Giữ Core 106, không biên dịch lại. ZIP và JAR chỉ nằm trên máy QA.

## Phạm vi kiểm chứng

| Paper 1.21.4-232 | Khởi động | Mở lại |
|---|---:|---:|
| Plugin khởi tạo | 10 | 10 |
| Thời gian bật TAB do plugin báo | 170 ms | 203 ms |
| Trường Ashen trả rỗng khi không có người xem | 7/7 | 7/7 |
| Người chơi / hồ sơ | 0 / 0 | 0 / 0 |
| SQLite V4 / mã thoát | ok / 0 | ok / 0 |

Hai lần cùng đăng ký ashen và nminimap, giữ 9/9 UID world, phục vụ hai gói tài nguyên qua localhost và tắt TAB trước khi đóng server. Đối chiếu lại 10 JAR sau shutdown. TAB chỉ bật phần đầu và cuối bảng. Không bật chỉnh tên, sắp thứ tự hoặc đội scoreboard.

[QA91](DIRECTORY91.md) vẫn PARTIAL trong điều kiện chặn toàn bộ tên miền ngoài máy. Lượt mới chỉ thêm `check.placeholderapi.com` vào tệp hosts riêng và ngoại lệ proxy của JVM thử. Không đổi hosts Windows, DNS hệ thống hay tường lửa. Kiểm trước qua HTTPS nhận 21 dòng đúng định dạng. Không tắt phát hiện mã độc, không có lỗi tải danh sách trong hai log. Số dòng đo bằng yêu cầu riêng, chưa đo nội dung trong bộ nhớ plugin. Đây không phải chứng nhận an toàn của plugin.

Công cụ dừng trước startup khi đọc nhầm vị trí cấu hình AuthMe. Sau sửa, hai lượt Paper đã chạy. Bộ đọc báo cáo ban đầu bỏ sót mã màu ANSI của TAB. Đã chuẩn hóa màu trong bộ nhớ khi đối chiếu hai log gốc. Lệnh `python -B tools/m6/summit107.py --report-only` kiểm lại trên máy QA khi cổng 25755 rảnh, không khởi động Paper.

## Còn mở

- Chưa có lượt đăng nhập. Cần xem bảng chờ trước xác thực, cấp và tầng sau xác thực, tên bang, quy mô tổ đội, đổi tầng và đăng nhập lại bằng hai phiên. Không suy từ người xem rỗng sang người chơi thật.
- Vẫn có lỗi khóa Yggdrasil trong sandbox offline, AuthMe thiếu GeoIP, mỗi lượt có 15 cảnh báo mốc bản đồ sớm. AuthMe Legacy và NMinimap ngoài dải hỗ trợ công bố. Chưa duyệt xác thực công khai, thử tải hay triển khai.
