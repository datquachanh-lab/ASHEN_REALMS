# Summit82 · Bốn kết cục của Hội đồng

[Đối chiếu Paper](summit82-paper.json) · [Cơ chế kết cục](../m4/COUNCIL.md) · [Bản đồ gốc](SUMMIT80.md)

## Bản thử cục bộ

Tệp `.runtime_sandbox/Summit82-private.zip` có 476 tệp, 251.599.898 byte. SHA-256 `0f8ad7224c6064fcb193a87af279ff09b1a0492d8821e88120264bbe0ec0b75c`. Giữ ZIP trên máy QA vì có cache và thư viện bên thứ ba. Chỉ giải nén vào sandbox Paper 1.21.4 build 232 mới trên localhost, theo điều kiện cô lập của Summit80. Đây là bộ dữ liệu và plugin, chưa kèm trình chạy Paper, EULA hoặc hồ sơ người chơi.

Gói ghép hai kho lưu trữ Summit80 đã xác minh. Chỉ thay Core bằng [JAR 82](../m4/guild-closure82.json) và thay config.yml của plugin trong bản sao. Không ghi đè dữ liệu cũ. Đối chiếu 15 tệp văn bản có khác biệt xuống dòng giữa hai JAR sau khi chuẩn hóa CRLF. Không chuyển đổi tệp nhị phân.

## Cấu hình mùa thử

Mùa sandbox-82 dùng ngưỡng hai phiếu. Khi hòa, cần thêm phiếu hợp lệ từ tài khoản khác. Không tự chọn bên thắng. Hiệu ứng của từng nhánh được phép hoạt động nếu kết cục đó thắng và Core xác minh thành công.

| Bục tại Eternal Nexus, Y 100, Z −12 | Kết cục | Hiệu ứng sau khi thắng |
|---|---|---|
| X −9 | Phong Ấn Vĩnh Cửu | Phòng thủ và tăng hồi phục |
| X −3 | Tái Sinh Trong Tro Tàn | Thêm cơ hội nhận đá khi hụt |
| X 3 | Thần Quyền Mới | Sát thương nguyên tố và danh hiệu theo phiếu |
| X 9 | Tự Do Phàm Trần | Mở Tháp Vô Tận |

Để nhánh I hoạt động, bản sao bật hồi phục thụ động. Hồi phục cơ bản có thể xảy ra trước khi bỏ phiếu. Phần cộng thêm của Phong Ấn chỉ áp dụng khi nhánh I thắng. Đây là khác biệt gameplay so với cấu hình Summit80. Giữ nguyên công thức Core và mặc định dự án.

## Kết quả trên Paper

Cả hai lượt khởi động đều nạp đủ dịch vụ. [Plugin đo riêng](../../tools/m5/Council82Probe.java) kiểm 17 bục trống và ít nhất một phía trước hoặc sau có nền chắc, trống chỗ đứng. Tọa độ khớp hàm chọn 6 phe, 7 tầng danh vọng và 4 kết cục. Không có hiệu ứng kết cục nào hoạt động trước khi có phiếu. Chưa kiểm nhấp bục, đi bộ đến bục, bỏ phiếu và hiệu ứng sau khi chốt trên JAR 82.

Chín UUID khớp. Hai ZIP HTTP đúng mã băm trong cả hai phiên. Máy chủ dừng sạch hai lần. SQLite V4 toàn vẹn, không có nhân vật hoặc biên nhận giao dịch sau restart. Lỗi lấy khóa Yggdrasil do chạy ngoại tuyến. Không có client, không thử xác thực hoặc tải nhiều người. RELEASE HOLD.

## Dựng và đối chiếu

Dùng [công cụ cục bộ](../../tools/m5/summit82.py) với Python, psutil, PyYAML, JDK 21 và cache M4. Từ gốc dự án, `python -B tools/m5/summit82.py --stage` tạo hoặc đối chiếu ZIP. Tham số `--report-only` đọc kết quả mà không chạy Paper. Chỉ dùng `--run` trên máy thử đã được duyệt, chưa có thư mục m4_summit82. Thao tác này biên dịch plugin đo bên ngoài ZIP rồi chạy Paper hai lần.
