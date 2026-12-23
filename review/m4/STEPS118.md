# Summit118 · Từ quê hương đến lớp nhân vật

[Chọn tộc](ORIGINS117.md) → chọn giới tính theo chân dung → chọn lớp khi đủ điều kiện.

![Bảy trang giới tính theo quê hương và một trang chọn lớp](steps118.png)

Ảnh ghép từ nền gói tài nguyên. Minecraft vẽ thêm nút, tên khi rê chuột và túi đồ. Bốn thẻ lớp dùng ba biểu tượng kỹ năng tiêu biểu mỗi lớp. Rê chuột để xem mô tả, chỉ số, kỹ năng và giá rèn nếu được phép.

- `/ashen gender` mở hai chân dung của tộc hiện tại. Thẻ đang dùng có dấu ✓ trong tên. Khoảng chờ đổi giới tính vẫn do dịch vụ nhân vật kiểm tra.
- `/ashen class` giữ điều kiện mở lớp. Thứ tự từ trái sang phải là Vanguard, Arcanist, Ranger, Warden. Khi thiếu hướng dẫn, bảng có thể trả thêm gợi ý luyện tập.
- Nhấn thẻ để xem trước, có thể đổi ý. Nhấn ngọc lục bảo ở giữa hàng cuối để xác nhận. Đóng bảng trước khi xác nhận sẽ bỏ lựa chọn tạm. Mỗi bảng đối chiếu vị trí, mã trên vật phẩm và thẻ đã chọn.
- Với gói 117, bảng tộc vẫn có ảnh. Hai bảng mới dùng nút Vanilla nếu thiếu gói 118. Phiên bản mới giữ nguyên thứ tự ID, điều kiện chọn lớp và dữ liệu nhân vật.
- [Bộ tạo nền](../../tools/m6/steps118.py) đọc tài nguyên riêng Regalia117b. [Kiểm định](../../tools/m6/summit118.py) đối chiếu từng tệp cũ, ghép 96 mảnh mới và so RGB với ảnh này. Không đưa JAR hoặc gói máy chủ riêng lên GitHub.

### Phạm vi kiểm chứng

- [Offline](steps118-offline.json) đạt 130/130 tập trung và 2.152/2.152 hồi quy, không bỏ qua ca nào. Đối chiếu 758 đầu vào và lớp đóng gói. Ba kiểm thử mới duyệt vị trí, chọn lại, mã sai, đóng mở bảng độc lập và bộ ký tự của từng trang.
- [Paper](steps118-paper.json) với [công cụ đo](../../tools/m6/Steps118Probe.java) tạo 28 inventory thật, kiểm 1.512 ô theo vị trí, mã PDC và model ẩn của thẻ. Bảy tộc × hai bảng × hai chế độ × 54 ô. Chạy lại sau khi loại công cụ đo.
- Chưa xác minh bằng người chơi thật việc nhận pack, căn chỉnh chữ và hình, rê chuột, nhấn xác nhận hay đăng nhập lại sau khi lưu. Không dùng kết quả kiểm ô để kết luận các thao tác này đã đạt.

RELEASE HOLD.
