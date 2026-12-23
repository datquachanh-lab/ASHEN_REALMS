# Summit119 · Bảng hành trình trong chat

Gõ `/ashen` rồi nhấp vào tên mục màu xanh. Rê chuột để đọc lệnh tương ứng. Không cần cài mod hay nhận gói tài nguyên. Vẫn có thể gõ lệnh trực tiếp.

| Khi mở | Nút ưu tiên |
|---|---|
| Đang tải | Chờ tải xong, chưa hiển thị nút chọn |
| Chưa chọn tộc | Mở bảng chọn tộc |
| Chưa chọn giới tính | Mở bảng chân dung đúng tộc |
| Cần học tại Valthera | Hỏi hướng dẫn tập luyện qua sổ nhiệm vụ |
| Đủ điều kiện chọn lớp | Mở bảng bốn lớp |
| Có lớp, tại Nexus | Tìm cổng tiếp theo |
| Có lớp, trong tầng | Dẫn đường nhiệm vụ |

Bảng có lớp còn dẫn tới Tháp, Thần Ấn, hồ sơ, trang bị, kỹ năng, bãi săn, ví, lịch sử thưởng, tổ đội, bang hội và danh vọng. Mục Lò rèn chỉ báo giá. Mọi nút gọi lệnh người chơi thông thường để kiểm tra lại điều kiện tại thời điểm bấm. Không có nút thực hiện giao dịch hay xác nhận chọn thay người chơi. Gõ `/ashen help` để xem cú pháp cũ.

Đã bỏ một lần phát gợi ý lặp trong GUI khi người chơi dùng `/ashen class` trước khi xong hướng dẫn. Đường xử lý lệnh vẫn gửi gợi ý.

## Phạm vi kiểm

[Offline](menu119-offline.json) đạt 120/120 tập trung và 2.155/2.155 hồi quy. [Paper](menu119-paper.json) ghi nhận 768 lượt chuyển đổi giữ đúng nội dung và nút. Trong gói kiểm thử, chỉ thay Core của Summit118, giữ nguyên 755 tệp còn lại. Hai lần dừng sạch, không có người đăng nhập. Vẫn có cảnh báo mốc bản đồ khi khởi động và lỗi lấy khóa online của sandbox offline.

Mẫu tại Nexus trích từ log kiểm tra, thay dấu phân cách bằng xuống dòng

```text
✦ ASHEN REALMS  ·  Nhấn vào mục để mở
Hành trình [Cổng tiếp theo] [Tháp] [Thần Ấn]
Nhân vật [Hồ sơ] [Giới tính]
Chiến đấu [Kỹ năng] [Trang bị]
Săn quái [Bãi săn] [Ví] [Thưởng]
Đồng hành [Tổ đội] [Bang] [Danh vọng]
Lò rèn [Xem giá]
Tra cứu [Danh sách lệnh]
```

- [Kiểm thử chức năng](../../src/test/java/com/ashenrealms/rpg/commands/AdventureMenuTest.java) đối chiếu thứ tự, danh sách đích, nhãn có thể bấm và 32 tổ hợp quyền cùng cờ mở thế giới.
- [Công cụ đo Paper](../../tools/m6/Menu119Probe.java) dựng thành phần chat bằng phương thức trong JAR với tham số tổng hợp. Kiểm tra chuyển đổi qua JSON của Adventure cho sáu trạng thái, 32 tổ hợp, hai vị trí và hai trạng thái giới tính. Không phát lệnh và không tạo nhân vật.
- Chưa kiểm ngắt dòng trên màn hình hẹp, nhấp chuột, chuyển mục trong phiên người chơi hay xác thực online. RELEASE HOLD.
