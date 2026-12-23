# Townwalk92 · Thu hồi quyền đọc danh sách theo phiên

**M6 · RELEASE HOLD** · [Bằng chứng offline](directory92-offline.json) · [Lần nạp TAB và PlaceholderAPI trước](DIRECTORY91.md)

Bản 90 có thể thu hồi quyền ngay rồi xếp việc dọn phiên sang tick sau. Trong khoảng đó bộ nhớ đệm vẫn có thể trả thông tin nhân vật cho PlaceholderAPI. Đây là đường đọc tìm thấy khi rà mã, chưa có bằng chứng người chơi thấy thông tin của người khác.

## Thay đổi

- LoginGate cấp quyền đọc riêng cho từng kết nối đã mở. Quyền đã thu hồi không mở lại khi cùng UUID hoặc cùng đối tượng trở lại. Yêu cầu trước khi đăng nhập không giữ quyền cho tương lai.
- PaperDirectory gắn quyền với thẻ thông tin khi xuất bản. TowerDisplay kiểm lại khi đọc, kể cả từ luồng khác. Quyền chỉ giữ trạng thái, không gọi Bukkit hoặc AuthMe ở luồng đọc.
- PaperSkills.ready đối chiếu đúng đối tượng Player hiện hành và quyền của phiên. Khi không bật AuthMe vẫn kiểm đối tượng. Không thay đổi công thức chiến đấu hoặc dữ liệu nhân vật.

## Phạm vi đã kiểm

[Paper 1.21.4 trên bản sao riêng](directory92-paper.json) · Hai lần bật và tắt mã 0 trên cùng Core 92, không người chơi. Lượt đầu không AuthMe, lượt sau bật AuthMe bắt buộc và NMinimap. Không cài TAB hoặc PlaceholderAPI trên hai lượt này. Kiểm khởi động với đường hiển thị mặc định, SQLite V4 toàn vẹn, không có nhân vật. Yggdrasil không lấy được khóa trong môi trường cô lập. Chưa kiểm hiển thị trong game.

112/112 tập trung và 2.102/2.102 hồi quy, không lỗi hoặc bỏ qua. 729 đầu vào khớp với cây Git đóng gói. [ValtheraDisplayTest](../../src/test/java/com/ashenrealms/rpg/listeners/ValtheraDisplayTest.java) kiểm bảy trường trên luồng đọc sau thu hồi và trước dọn dữ liệu, chưa đăng nhập, mất kết nối, mất dịch vụ và tái sử dụng đối tượng.

Chạy `python -B tools/m6/placeholder/package_local.py --qa92` với cache đã khóa. [ParserProbe](../../tools/m6/placeholder/ParserProbe.java) gọi CharsReplacer của PlaceholderAPI 2.12.3 bằng bộ tra cứu thử trên 945 thẻ tổng hợp. Tiêu đề, chân bảng, số tầng và giá trị sau thu hồi đều khớp. Không có tài khoản thật, trình kết xuất TAB hay máy khách trong phép thử.

Quyền bị thu hồi khi Core ghi nhận mất phiên. Không bảo đảm xóa ngay nội dung TAB đã gửi tới máy khách hoặc thông tin do plugin khác tự lưu. Độ trễ hiển thị, mất xác thực thực tế và người chơi reconnect vẫn cần kiểm trong game. Trạng thái PARTIAL của Townwalk91 được giữ nguyên.
