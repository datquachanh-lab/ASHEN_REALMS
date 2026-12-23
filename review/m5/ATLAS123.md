# Summit123 · Bản đồ nhỏ của bảy tầng

![Bố cục ngoại tuyến tại Dawnwatch](atlas123-preview.png)

[Ảnh minh họa](../../tools/m6/atlas_preview123.py) dùng khối trên cùng của các chunk Valthera từ bản sao đã tắt, tọa độ NPC và biểu tượng của bản thử. Màu địa hình, độ phóng đại và hướng bắc cố định được chọn để đọc dễ hơn. Ảnh không phải ảnh chụp Minecraft.

## Cách đọc

Mặc định cho người mới dùng Vanilla là bản đồ tròn ở góc trên trái. Bộ shader Regalia đặt cạnh 86 đơn vị GUI, cách mép 8 đơn vị. Viền đồng vàng có bốn điểm ngọc. Người chơi cần nhận gói tài nguyên. Lệnh của NMinimap là `/minimap` hoặc `/mm`. Giữ tắt radar quái và vị trí người chơi khác.

- Dấu chấm than vàng chỉ người giao nhiệm vụ. Vòm xanh chỉ người giữ cổng. Cờ trắng là vị trí bước qua cổng.
- Ở Dawnwatch, túi vàng chỉ thương nhân và rương chỉ kho. Đe đánh dấu lò rèn.
- Đây là địa điểm cố định. Dấu chấm than không thể hiện tiến độ nhận nhiệm vụ, cờ không xác nhận quyền qua cổng và biểu tượng không chứng minh NPC đang hoạt động.

## Kiểm chứng

[46 địa điểm](atlas123-points.json) gồm 30 mốc giữ nguyên, 7 người giao nhiệm vụ, 7 người giữ cổng và 2 điểm dịch vụ riêng của Valthera. [Bộ tạo](../../tools/m6/atlas123.py) đọc tọa độ từ Core. [Trình kiểm tra](../../tools/m6/Landmarks110Probe.java) chạy với Core Summit122 và cấu hình mới, kiểm khối tại chỗ cùng listener của NMinimap trong 9 thế giới. Người xem mô phỏng. Không đưa plugin đo vào bộ phát hành thử.

[Kiểm tra ngoại tuyến](atlas123-offline.json) gồm 117 ca tập trung và 2.169 ca hồi quy. Kiểm tra tệp cùng kích thước nhưng sai nội dung bị từ chối. Bản Core mới nhận thêm Regalia123, giữ quyền mở UI chọn tộc và các bước tạo nhân vật. Các gói cũ vẫn được nhận theo dấu kiểm riêng.

[Paper 1.21.4 build 232](atlas123-paper.json) đã phục vụ đúng Regalia123 qua localhost ở lần mở đầu và lần khởi động lại. Hai lần có cùng ánh xạ 90 glyph, bốn biến thể viền đúng từng pixel, cùng 46 mốc cấu hình và 9 UID thế giới. Mỗi lần có 31 cảnh báo chờ tải thế giới, đúng tập mốc ngoài Nexus và đều trước khi Core báo thế giới tương ứng sẵn sàng. Hai lần tắt sạch với SQLite V4 trống. Sandbox ngoại tuyến không lấy được khóa Yggdrasil, không kiểm xác thực online.

## Hạn chế

Chưa chạy client, chưa kiểm xoay, va chạm HUD, độ rõ ở từng mức GUI, chuyển tầng, từ chối gói hoặc reconnect. Phiên bản [NMinimap](../m4/COMPASS88.md) còn rủi ro tương thích với client 1.21.4. Không công khai dữ liệu máy chủ, không thay đổi production. RELEASE HOLD.
