# Summit136 · Nhận diện giao diện và minimap

## Vấn đề

Core trước đây chỉ nhận ID do Royal UI phát. Gói cấu hình bằng server.properties có ID riêng. Client có thể đã nạp tài nguyên nhưng máy chủ chưa cấp giao diện tương ứng. Mặt khác, Regalia nội bộ vẫn dùng kích thước bản đồ tuyệt đối từng làm minimap ngoài màn hình.

## Cách xử lý

- Khi máy chủ sở hữu gói, Core đối chiếu ID trong cấu hình và SHA-1 thuộc danh sách bốn gói đã biết. Chỉ phản hồi SUCCESSFULLY_LOADED của phiên đang online mới bật Royal UI. Trạng thái gói chỉ dùng để trình bày, không xác thực tài khoản, quyền chơi hay quyền sở hữu vật phẩm.
- Với gói chung Expedition, ValtheraVisuals 0.6 đọc cùng ID thay vì mời thêm một lần. Gói Regalia riêng vẫn cần gói model quái. Giữ Core và plugin hiển thị đồng phiên bản. Không thay bản manual đang dùng trong playtest bằng 0.6 khi chưa kiểm các tùy chỉnh riêng của bản manual.
- Regalia136 thay duy nhất cấu hình shader NMinimap. Giữ 6.600 tệp còn lại. Kiểm cả kích thước và SHA-256 trước khi Core đọc ZIP lớn. Gói UI cũ vẫn được nhận diện. Để tạo lại từ gói chuẩn khi chưa có đầu ra, chạy `python -B tools/m6/mapfix135.py .runtime_sandbox/Regalia126.zip .runtime_sandbox/Regalia136.zip --local`. Thêm `--verify-only` để kiểm bản có sẵn.

## Kiểm tra

[161 ca tập trung và 2.214 ca hồi quy](regalia136-offline.json) đều đạt. [Paper 1.21.4](regalia136-paper.json) dùng sandbox riêng, không đăng nhập, không thay đổi bản chơi.

1. Khởi động với gói chung có URL dành riêng cho thử nghiệm, không tải từ xa. [Công cụ đo](../../tools/m6/Regalia136Probe.java) gọi trực tiếp listener Core với đối tượng người chơi mô phỏng. Kiểm ID không khớp, chấp nhận, đang tải xong nhưng chưa áp dụng, từ chối, tải lỗi, tải thành công, tách hai người và bỏ qua phản hồi gói khác. Ngoài cổng game, Paper không mở HTTP riêng.
2. Bỏ công cụ, trả cấu hình sandbox về mặc định và restart. Trình kiểm tra nhận qua HTTP localhost 76.821.868 byte Regalia và 6.846.087 byte BetterModel, đối chiếu SHA-256 với hai gói đã khóa. Cả hai lượt đều đăng ký GPS, thoát mã 0 và SQLite V4 toàn vẹn. Lỗi lấy khóa Yggdrasil trong sandbox offline không xác minh đăng nhập công cộng.

Chưa xác minh thời điểm Paper phát sự kiện trạng thái trong phiên đăng nhập thật, hình ảnh minimap, chuyển động, HUD hay model quái trên máy khách. Khi thử lại, kiểm cả người đồng ý và từ chối, mở bảng chọn tộc, bảng săn, trang bị và tới cổng bằng GPS. Không ghép hai cách phát pack chung. RELEASE HOLD.
