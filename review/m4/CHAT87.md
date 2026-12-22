# Townwalk87 · Thông báo trong chat

[Mẫu bố cục HTML](chat87.html) · [Kết quả ngoại tuyến](chat87.json)

Nhãn đậm giúp nhận diện nội dung trước khi đọc chi tiết. Màu chỉ hỗ trợ phân biệt. Phần thân trở lại cỡ chữ thường để giữ chỗ cho tên và số lượng.

| Nhãn | Màu | Nơi dùng |
|---|---|---|
| ✦ TỔ ĐỘI | Xanh ngọc | Mời, vào lại, thành viên sẵn sàng |
| ◆ BANG HỘI | Tím nhạt | Lời mời bang |
| ⇄ TRAO ĐỔI | Vàng cam | Xem đề nghị, phân biệt dòng đưa và nhận |
| ◆ CHỢ NEXUS | Vàng cam | Xem lô và loại thao tác trước xác nhận |
| ✦ NHIỆM VỤ | Vàng | Hướng dẫn và chỉ dẫn của NPC |
| ★ PHẦN THƯỞNG | Xanh lá | Tập luyện, nhiệm vụ và thưởng Guardian mới |
| ✓ THÀNH CÔNG | Xanh lá | Giao dịch mới được xác nhận |
| ! CHÚ Ý | Đỏ | Cần đối soát, giải tán bang, lỗi ở chợ |

Lời mời và đề nghị trao đổi nêu hạn 30 giây. Phiếu chợ, loại thành viên, giải tán và chuyển kho có hạn 20 giây. Đây là thời hạn lúc tạo, không phải đồng hồ đếm ngược. Chỉ nút có hành động mới gửi lệnh. Mã giao dịch được giữ lại. Không thêm âm thanh hoặc thông báo định kỳ, không thay nội dung người chơi chat.

**Giới hạn** · Các ca kiểm nhãn, kiểu chữ, lệnh và token chạy offline. HTML là minh họa. Chưa xác minh font, ngắt dòng, thao tác chuột và khả năng đọc trong trận trên client.

## Danh vọng bang

Dùng `/ashen guild reputation` khi Hội đồng và danh vọng đang bật. Mỗi phe có tổng điểm và số thành viên đã gia nhập phe. Người chưa chọn phe có số đếm riêng. Chỉ thành viên hiện tại được xem. Điểm thuộc đời nhân vật, kể cả điểm có trước khi vào bang. Người offline vẫn được tính. Người đã rời bang không còn đóng góp vào tổng. Không có tiền thưởng mới hay thay đổi quyền bỏ phiếu.

Lượt 86 đầu dừng ở biên dịch test vì thiếu khai báo ngoại lệ restart. 86b đạt 36 ca tập trung và 2.088 ca hồi quy. 87 gồm thêm thông báo, đạt 160 ca tập trung và 2.091 ca hồi quy, không lỗi hay bỏ qua. Đối chiếu 726 đầu vào và chín lớp thông báo với JAR. Chưa đo chi phí đọc lịch sử dài của cả bang.
