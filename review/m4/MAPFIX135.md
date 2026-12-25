# Summit135 · Giữ minimap khi phân phối gói Expedition

[GPS Summit134](PASSAGE134.md) cần bản đồ hiện đúng trên client. Trong báo cáo playtest, người chơi xác nhận bản sửa dùng kích thước tương đối đã hiện minimap. Kết quả đó có trước bản GPS.

## Gói phân phối

[Công cụ dựng gói](../../tools/m6/mapfix135.py) nhận đúng gói gốc Summit132 đã khóa. Chạy trong thư mục riêng với đường dẫn đầu ra chưa tồn tại.

```
python -B tools/m6/mapfix135.py .runtime_sandbox/AshenExpedition132.zip .runtime_sandbox/AshenExpedition132_mapfix.zip
```

Thêm `--verify-only` để đối chiếu ZIP sẵn có. Công cụ kiểm từng tệp và dấu kiểm toàn ZIP. Chỉ `assets/nminimap/shaders/include/config.glsl` đổi. Tệp này dùng kích thước 0,18 và khoảng cách mép 0,02. 13.506 tệp còn lại giữ nguyên. Không đưa ZIP riêng tư lên GitHub.

- Dấu SHA-256 của gói tạo lại trùng bản đang ở thư mục phát pack playtest, `81dc3655c5311b2a51daff54d9fe14b90f06f1882cfb1cc9d8c395ddcdbded23`.
- Với chế độ Core phát pack qua HTTPS, đường dẫn có tên cuối chính xác `AshenExpedition132_mapfix.zip` dùng SHA-1 `89e39b50fb91e93fd8afc38ca8d3dc456c5db297`. Mọi URL hợp lệ cũ khác giữ dấu kiểm Summit132. Khi dùng server.properties để phát pack, giữ duy nhất cơ chế đó. Không bật song song hai cơ chế.
- Chế độ hai gói localhost vẫn là cấu hình cũ. Khởi động lại kiểm tra khả năng trở về cấu hình đó, chưa chứng minh shader cũ hiển thị đúng.

## Bằng chứng

[Kiểm thử ngoại tuyến](mapfix135-offline.json) đạt 148/148 tập trung và 2.212/2.212 hồi quy. [Paper](mapfix135-paper.json) chạy cổng 25757 trên localhost. [Công cụ kiểm](../../tools/m6/Mapfix135Probe.java) xác nhận đúng URL thử dành riêng, SHA-1, một listener GPS và không bật R4 động. Không tải qua HTTPS. Lượt hai bỏ công cụ và cấu hình tạm, nạp lại GPS và phục vụ hai pack nội bộ. Cả hai lần SQLite V4 toàn vẹn, không tạo nhân vật, thoát mã 0. Lỗi lấy khóa Yggdrasil trong môi trường offline được ghi ở cả hai lượt.

**Chưa nghiệm thu** lượt đăng nhập thật, tải ngoài, hướng khi quay camera, tỷ lệ bản đồ và tuyến trên client. Khi được thử, chọn Valthera từ quảng trường Nexus, đi qua góc rẽ, kiểm tuyến tắt lúc chuyển thế giới. Tại Dawnwatch chọn bãi trong `/ashen hunt`, kiểm góc quay, chọn lại để tắt, so bản đồ người bên cạnh. Không đổi playtest đang chạy. RELEASE HOLD.
