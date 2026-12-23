# Summit117 · Chọn chủng tộc

![Bảng chọn ghép từ 14 chân dung của Hồ sơ](origins117.png)

Đây là đồ họa nền trong pack ở độ phân giải gốc. Nút màu xám, ngọc lục bảo, tooltip và túi đồ do Minecraft vẽ riêng. Chưa có ảnh client.

### Cách dùng

1. Mở `/ashen race` khi chưa chọn tộc. Hàng trên theo thứ tự Human, High Elf, Dwarf, Beastfolk. Hàng dưới là Umbrakin, Drakari, Seraphim. Đây là thứ tự quê hương tầng 1–7. Không đổi ID, ordinal hay thứ tự atlas nhân vật.
2. Rê chuột để xem quê hương, nội tại và kỹ năng. Cả hai chân dung trên cùng thẻ chỉ chọn tộc. Có thể bấm thẻ khác trước khi lưu.
3. Kiểm tra tên tộc ở viên ngọc giữa hàng cuối rồi nhấn ngọc để xác nhận. Đóng trước khi xác nhận sẽ bỏ lựa chọn tạm. Sau đó chọn giới tính riêng. Lớp vẫn mở theo điều kiện hướng dẫn.

### Khi không có pack

Bảng 54 ô dùng biểu tượng Vanilla và tên ngắn. Tộc đang xem có ánh sáng trên biểu tượng. Chỉ dùng phông mới khi đúng pack Summit117 đã tải thành công. Nếu pack đến sau khi mở bảng, chỉ chuyển giao diện khi vẫn đúng phiên, đúng bảng và chưa chọn thử. Không tự đóng để đổi giao diện khi người chơi đang cân nhắc.

### Bằng chứng

- [Kiểm thử offline](origins117-offline.json) đạt 98/98 tập trung, 2.149/2.149 hồi quy. Cập nhật vị trí trong GuiSecurityTest theo bố cục mới. OriginSelectionTest duyệt tất cả ô và kiểm dữ liệu sai, chọn lại, xác nhận, mở bảng mới và độ dịch 12 ký tự.
- [Tạo pack](../../tools/m6/origins117.py) dùng 14 ô chân dung có sẵn. [Kiểm tra](../../tools/m6/summit117.py) giữ mọi tài nguyên cũ, chỉ nối thêm 12 ký tự vào phông Royal, thêm 12 PNG và một định nghĩa vật phẩm trống. Ghép lại từ pack khớp RGB với ảnh trên.
- [Paper sandbox](origins117-paper.json) tại cổng 25757 kiểm 108 ô của hai bảng bằng inventory thật, PDC, model ô bấm và ba đăng ký chống đói. Chạy lại không kèm plugin đo. Cả hai lượt không có người chơi, tải đúng hai pack qua localhost và dừng sạch. Còn cảnh báo mốc trước khi nạp thế giới và lỗi Yggdrasil khi chạy offline.
- Chưa kiểm chuột, tiêu đề, hiển thị dấu trên client, thời điểm nhận pack hoặc lưu lựa chọn bằng người chơi thật. RELEASE HOLD.
