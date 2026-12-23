# Summit106 · Ngoại hình khi kết nối lại

Người chơi đang chờ xác thực vẫn chiếm ô skin Vanilla. Trước đây R4 có thể bỏ sót ô này khi tính trùng. Khi hai kết nối dùng cùng UUID, sự kiện thoát muộn còn có thể xóa trạng thái của kết nối sau.

R4Visits kiểm tra đúng đối tượng kết nối. R4Appearance chỉ dùng ngoại hình khớp hồ sơ hiện hành sau xác thực. Khách chưa được nhận gói R4. Trạng thái gói của phiên trước không chuyển sang phiên mới. Vẫn dùng dự phòng Vanilla khi trùng ô, không đổi UUID hay tăng giới hạn 18 ô.

## Bằng chứng

- [Offline](visits106-offline.json) · 82/82 tập trung, 2.123/2.123 toàn bộ. Bao gồm xung đột ô, đổi kết nối, hồ sơ đến muộn và từ chối gói.
- [Paper 1.21.4](visits106-paper.json) · [Công cụ đo](../../tools/m6/Visits106Probe.java) chuyển hai sự kiện vào và hai sự kiện thoát mô phỏng cùng UUID tới hai listener đã đăng ký. Thoát phiên cũ vẫn giữ phiên mới, không phiên nào được vào sớm. Không gửi tín hiệu xác thực thành công.
- [Quy trình](../../tools/m6/visits106.py) · Gỡ công cụ đo rồi chạy hai lượt với 7 plugin. Cả hai thoát mã 0, SQLite V4 toàn vẹn, 0 nhân vật, 9/9 ID thế giới khớp. Gói riêng chỉ thay Core, 742 tệp còn lại khớp Summit105.

## Giới hạn

Đăng nhập thật, phản hồi pack của client, hiển thị nhiều người và tải thực tế đều NOT_RUN. AuthMe Legacy và NMinimap ngoài phạm vi hỗ trợ đã công bố. Mỗi lượt sạch còn 15 cảnh báo marker lúc khởi động và lỗi lấy khóa khi cô lập mạng. RELEASE HOLD.
