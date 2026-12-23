# Townwalk108 · Dữ liệu bảng người chơi qua PlaceholderAPI

[Đo trên Paper](directory108-paper.json) · [Nguồn công cụ](../../tools/m6/Directory108Probe.java) · [Chạy và đối chiếu](../../tools/m6/directory108.py)

Bản sao [Summit107](SUMMIT107.md) giữ nguyên Core 106 và mười plugin. Công cụ thứ 11 chỉ ở bản sao QA. Paper 1.21.4-232 tắt mã 0, SQLite V4 toàn vẹn, không có người chơi hoặc nhân vật. Lỗi lấy khóa Yggdrasil vẫn xuất hiện trong môi trường offline.

## Những gì đã đo

Công cụ đọc mẫu đầu và cuối bảng từ cấu hình TAB của sandbox, tạo thẻ bằng TowerDisplay.card rồi đưa vào cache qua TowerDisplay.put. PlaceholderAPI xử lý mẫu qua expansion AshenPlaceholders đã đăng ký trong Paper và đọc lại từ Core. Đối chiếu cả mã màu, xuống dòng và dấu tiếng Việt.

- Đủ 945 tổ hợp của 7 tộc, 4 lớp hoặc chưa chọn, 7 tầng cùng hai Nexus, quy mô 5, 2 hoặc 0. Với nhóm 5 và 2, hồ sơ thử cấp 50 có bang BìnhMinh. Khi không có nhóm, hồ sơ cấp 1 không bang. Đã kiểm riêng số tầng và hai truy vấn ngoài danh sách cho phép về vàng và UUID.
- Mỗi tổ hợp có hai đối tượng Player mô phỏng cùng UUID. Đối tượng sau chưa có thẻ trả rỗng. Thẻ có tuổi mô phỏng 2 giây và thẻ vừa bị thu hồi quyền đều trả rỗng cả bảy trường. Khi dọn phiên trước, phiên sau vẫn đọc được Nexus và tổ đội 0. Kết thúc còn 0 thẻ.

## Giới hạn

Thử trực tiếp tại cache hiển thị bằng dữ liệu tổng hợp và cờ quyền trong bộ nhớ. Không mở quyền AuthMe, không đăng nhập và không ghi hồ sơ. Chưa kiểm luồng phát thẻ từ sự kiện qua cổng hay rời nhóm, chọn mẫu chờ của TAB, nhịp làm mới nội dung trên màn hình hoặc hai người thật. **RELEASE HOLD.**
