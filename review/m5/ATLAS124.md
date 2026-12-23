# Summit124 · Tìm đường bằng bảng chat

Người chơi có thể tra vị trí kể cả khi không dùng gói Regalia. Bản đồ tròn vẫn cần gói tài nguyên.

1. Gõ `/ashen map` hoặc mở `/ashen` rồi chọn **Bản đồ** ở dòng Tra cứu.
2. Rê lên tên một mốc để đọc tọa độ và hướng. Nhấn tên để xem lại trong chat.
3. Đi một đoạn hoặc quay mặt rồi nhấn **Đo lại**. Nhấn **Bản đồ** để đổi đích. Liên kết từ thế giới khác chỉ mời mở lại danh sách.

Thí dụ ở quảng trường Dawnwatch, đứng tại (95,5 | 66 | 175,5) và nhìn về Nam, người giao nhiệm vụ tại (78 | 66 | 172) ở hướng Tây, bên phải, cách khoảng 17 khối ngang. Lò rèn ở hướng Đông, bên trái, cách khoảng 20 khối. Hướng theo tám cung và khoảng cách làm tròn theo mặt phẳng XZ. Độ cao tính riêng theo Y của khối dưới vị trí chân. Hãy đi theo đường có sẵn, vì đường thẳng có thể đi qua tường, vách dốc hoặc khu vực có quái.

## Phạm vi

[Ngoại tuyến](atlas124-offline.json) đạt 37/37 tập trung, 2.172/2.172 hồi quy. [Paper](atlas124-paper.json) đối chiếu 46 liên kết với cấu hình NMinimap, danh sách cư dân thực trong 9 thế giới và điểm đứng tổng hợp ngay tại từng mốc. Kiểm tra tuần tự hóa JSON và khởi động lại sạch với cùng gói. Không thử người chơi thật.

- [LocalAtlas](../../src/main/java/com/ashenrealms/rpg/listeners/LocalAtlas.java) đọc cổng từ TowerPortal và mốc NPC từ danh sách cư dân của Core. Không cần đọc tệp riêng của NMinimap trong lệnh người chơi. Tọa độ biểu thị địa điểm, không xác nhận NPC hiện đang xuất hiện.
- [Lệnh](../../src/main/java/com/ashenrealms/rpg/commands/AshenCommand.java) yêu cầu quyền hồ sơ và hệ thống Dawnwatch hoạt động. Mỗi lần bấm kiểm lại phiên, vị trí, thế giới và danh sách mốc. Không tin tọa độ do người chơi gửi. Không ghi DB, không tự dịch chuyển, không thay đổi quyền qua cổng. Nút **Điều kiện** ở Nexus gọi bảng Tháp hiện có.
- [Kiểm thử](../../src/test/java/com/ashenrealms/rpg/listeners/LocalAtlasTest.java) kiểm hướng, chênh cao, vị trí tại đích, mã lạ, đổi thế giới, cổng về và nút đo lại. Bảng hành trình giữ các nút cũ và bổ sung nút Bản đồ theo quyền.
- Chưa điều khiển client, chưa kiểm nhận gói, độ dài dòng chat hoặc thao tác thực tế. Giữ RELEASE HOLD.
