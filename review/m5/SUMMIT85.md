# Summit85 · Kiểm tra gói tích hợp M6

**Đạt trong phạm vi khởi động và khởi động lại trên localhost. RELEASE HOLD.** Cả hai phiên đều đã đóng. Không mở Minecraft.

## Hai tệp cục bộ

Trong `.runtime_sandbox` cần giữ cả `Summit82-private.zip` và `Summit85-update.zip` (20.673.502 byte). Bản cập nhật gồm manifest và `plugins/AshenRPG.jar`. Không có bản đồ, tài khoản, DB hay plugin bổ sung trong bản cập nhật. [SHA-256 của hai ZIP, Core, Paper và log](summit85-paper.json).

Công cụ [summit85.py](../../tools/m5/summit85.py) chỉ áp dụng vào một thư mục mới. Nó kiểm tra SHA-256 gói nền, Core cũ và mới rồi so sánh từng byte của 475 tệp còn lại trước khi chạy Paper. Các điều kiện và cấu hình của [Summit82](SUMMIT82.md) vẫn giữ nguyên, kể cả chu kỳ hội đồng `sandbox-82`. Không áp dụng vào máy chủ đang chơi.

## Cách tái lập trong môi trường QA

Cần Java 21, Python và thư viện của bộ kiểm thử M4, cache Paper 1.21.4-232, sandbox M4 đã duyệt EULA và cổng localhost 25755 trống. Các file nhị phân riêng không có trên GitHub.

- `python -B tools/m5/summit85.py --stage` đóng gói từ bản build đã kiểm [Core 85](../m4/gear85.json) và log hồi quy cục bộ. Bỏ qua nếu đã có gói cập nhật.
- `python -B tools/m5/summit85.py --run` tạo mới `m4_summit85`, từ chối ghi đè thư mục đã có. Tự dừng sạch hai lượt. Không cần làm lại trên máy đã có bằng chứng.
- `python -B tools/m5/summit85.py --report-only` đối chiếu gói, log, UID và DB đã đóng, không mở Paper.

## Kết quả

| Đo trên Paper | Lượt đầu | Khởi động lại |
|---|---:|---:|
| Thời gian đến Done | 35,972 s | 23,866 s |
| Người chơi / hồ sơ | 0 / 0 | 0 / 0 |
| SQLite V4 integrity_check | ok | ok |
| AshenRoyalRegalia qua localhost | 74.865.829 byte | 74.865.829 byte |
| Gói mô hình qua localhost | 6.794.569 byte | 6.794.569 byte |
| Mã thoát | 0 | 0 |

Chín UID khớp gói nền. Core ghi nhận 161 model và 28 skin. Có lỗi lấy khóa công khai Yggdrasil và hai cảnh báo hostname mỗi lượt trong môi trường offline. Chưa kiểm xác thực online, hiển thị client, tiến trình nhiệm vụ, chiến đấu hay tải nhiều người. Không chuyển kết quả QA83 thành kết quả chơi trên Core 85.

## Danh sách người chơi

`python -B tools/m6/placeholder/package_local.py --qa85` kiểm chữ ký Core và đối chiếu văn bản đầu/cuối danh sách với mẫu sau khi thế biến. 945 tổ hợp khớp. Chỉ so chữ, bỏ mã màu. Cache thiếu PlaceholderAPI và TAB nên hai plugin thực tế giữ **NOT_RUN**. Không cài thêm plugin vào gói.
