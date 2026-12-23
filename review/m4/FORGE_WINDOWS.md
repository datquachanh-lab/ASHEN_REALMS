# Townwalk97 · Phiên Lò Rèn

Trong Townwalk96, đường dọn phiên khi đóng bảng và thoát game chỉ dựa vào UUID. Nếu sự kiện cũ đến sau khi mở bảng mới, nó có thể xóa trạng thái hiện hành. Hai lần hỏi giá trên cùng lựa chọn cũng có thể dùng cùng mã. Đây là tình huống phát hiện khi đọc mã, chưa ghi nhận mất đồ hoặc lỗi tự nhiên trên client.

- [ForgeWindows](../../src/main/java/com/ashenrealms/rpg/gui/ForgeWindows.java) ghi nhận đúng kết nối và cửa sổ đang hiển thị. Đóng cửa sổ không hủy báo giá chat độc lập. Thoát game chỉ thu hồi yêu cầu của kết nối đó.
- [BlacksmithGui](../../src/main/java/com/ashenrealms/rpg/gui/BlacksmithGui.java) kiểm cửa sổ sau khi mở và trước khi xử lý nhấp, cập nhật nút hay đưa kết quả lên bảng. Mỗi lần đọc có mã riêng. Không tự tạo lại phiên khi nhận nhấp từ cửa sổ hết hiệu lực. Kết quả giao dịch vẫn báo trong chat nếu người chơi chỉ đóng bảng và còn đúng phiên, đúng đời.
- [BlacksmithMenuListener](../../src/main/java/com/ashenrealms/rpg/listeners/BlacksmithMenuListener.java) chuyển cả kết nối và cửa sổ tới hàm xử lý. Không đổi logic thanh toán, xác suất, giao vật phẩm hoặc schema SQLite V4.

## Kiểm chứng

[Offline](windows97-offline.json) gồm [bốn ca bổ sung](../../src/test/java/com/ashenrealms/rpg/gui/ForgeWindowsTest.java). Kiểm hai kết nối có UUID bằng nhau, phản hồi cũ, đọc lại cùng lựa chọn, cửa sổ của người khác và báo giá chat. Đối chiếu 735 đầu vào và lớp thay đổi trong JAR.

[Paper 1.21.4](windows97-paper.json) chạy localhost với [công cụ riêng](../../tools/m6/Windows97Probe.java). Công cụ đăng ký trạng thái cửa sổ tổng hợp trong bộ nhớ và gửi sự kiện trực tiếp qua đăng ký listener Lò Rèn. Inventory và sự kiện là đối tượng Paper, Player và InventoryView là proxy. Không phát sự kiện cho plugin khác.

| Thứ tự thử | Kết quả trên listener |
|---|---|
| Đóng bảng A sau khi mở B | B vẫn hoạt động |
| Đóng đúng bảng B | Phiên kết thúc |
| Mở lại B trên kết nối mới rồi nhận đóng từ kết nối cũ | Phiên mới còn |
| Kết nối cũ thoát | Phiên mới còn |
| Kết nối mới thoát | Phiên kết thúc |

Máy chủ thoát mã 0, không có người chơi hoặc hàng nhân vật. Máy chủ offline không tải được khóa Yggdrasil. Công cụ thử dùng hàm tạo PlayerQuitEvent cũ có cảnh báo loại bỏ ở phiên bản sau. Chưa kiểm thao tác mở bảng bị hủy, nhấp, đăng nhập lại, độ trễ hoặc giao dịch trên client. RELEASE HOLD.
