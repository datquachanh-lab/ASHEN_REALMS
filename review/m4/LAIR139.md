# Summit139 · Quyền săn khi nhiều người cùng vào sân

Tiếp nối [cơ chế mảnh và hòm](FRAGMENTS138.md). RELEASE HOLD.

## Quy tắc hiện hành

- Mỗi lần kiểm tra sân, Paper dùng cùng danh sách người chơi cho điều kiện xuất hiện và bộ đếm vắng người. Chỉ người hợp lệ trong đúng lãnh địa, đã ghép mảnh đúng sân mới có thể kích hoạt hoặc duy trì mini-boss. Một người chưa mở sân vẫn chiếm chỗ khi kiểm khoảng cách an toàn.
- Menu tính tình trạng mở theo người xem. Nhiệm vụ ưu tiên sân đã mở trước khi so thời gian chờ và khoảng cách. Nếu mọi lựa chọn đều khóa, người chơi thấy mã mảnh cần ghép và lệnh tra chợ. Khi chưa đọc xong quyền, menu báo đang xác minh.
- Không đổi xác suất, thời gian hồi, bản đồ hay điều kiện Guardian của Summit138.

## Bằng chứng

[Offline](lair139-offline.json) đạt 171/171 ca tập trung và 2.229/2.229 ca hồi quy. Đã kiểm các trường hợp đứng gần khác sân, chờ xác minh, thiếu quyền, hết thời gian vắng người và chọn nhiệm vụ ở cả bảy tầng.

Một ca **riêng** SevenFloorBindingTest dùng cùng mã đã biên dịch, kiểm hồ sơ SQLite V4 tổng hợp đã có đủ ấn. Cả 28 lần thử nhận thưởng mini-boss khi thiếu quyền đều bị từ chối. Sau khi ghép đúng, mỗi lần hạ hợp lệ chỉ nhận thưởng một lần. Kiểm quyền vào Guardian thường trước và sau ghép trên cả 7 tầng. Đọc lại sau khi mở lại SQLite đủ 35 quyền. Ca này cấp vật liệu qua ví thử, bổ sung phần chìa chưa rơi để kiểm điều kiện vào sân. Không dùng kết quả này đo xác suất.

[Paper 1.21.4 localhost](lair139-paper.json) đã đọc địa hình của 28 sân ở lần chạy đầu. Mỗi sân kiểm vị trí giả định ở cách tâm khoảng 31 khối. Một người thiếu quyền không mở được sân. Thêm người đủ quyền thì tìm được ô hợp lệ. Đứng sát tâm thì ngăn xuất hiện. Khi chỉ còn người thiếu quyền, bộ đếm chờ kết thúc đúng ngưỡng với mốc tick mô phỏng. Lần khởi động sau bỏ công cụ đo, 9 UID world trùng. Đã dừng sandbox. Môi trường cô lập ghi cảnh báo phân giải hostname và lỗi lấy khóa Yggdrasil. Xác thực công cộng nằm ngoài phạm vi.

**Chưa chạy** đăng nhập, truy đuổi, giao chiến, hiển thị menu trên client và kiểm tải đông người. Không triển khai lên máy chủ playtest hay production.

JAR thử SHA-256 `f8a9a87b5f3de0b8da071d893631f15d746f07f20404df170cf5ab2f67bf487b`. Gói riêng Summit139 giữ 761 mục khác của Summit138 nguyên trạng.
