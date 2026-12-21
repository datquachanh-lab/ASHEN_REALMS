# Sylvaris · Cây Thế Giới ở Aethelgard

[Bản đồ tương tác](index.html) · [Bộ ZIP đầy đủ](Sylvaris-Atlas.zip) · [Bản 04 cùng góc máy](before.png) · [Từ quảng trường](plaza.png) · [Đêm](plaza-night.png)

![Cây Thế Giới nhìn từ phía nam](court.png)

Từ quảng trường (0, 70, 0), đi về bắc theo đường gỗ. Tâm vòm ở (5, 70, −52). Hai gốc cây ôm lấy đường chính, đỡ viên ngọc và tán hoa trải khoảng 146 khối theo hướng đông tây. Từ mặt đường Y 70 đến đỉnh Y 159 có 90 lớp khối. Bên kia vòm là cầu của đài quan sát. Hai bên quảng trường có tám nhà trên rễ, hai hồ sen và các lối đi trên cao. Vị trí NPC và cổng giữ theo M4.

Bấm **Xem bản 04** ở góc C rồi chuyển ngày hoặc đêm. Danh sách có 17 góc. Hình Vista dựng từ khối thật với màu và ánh sáng xấp xỉ. Chưa kiểm mỹ thuật bằng client.

## Kiểm chứng bản 08

- [Region](verified.json) gồm 36 tệp, 24.964 chunk. [529 mảnh Sponge v3](tiles.json) kiểm đọc lại 737.500.000 ô. [986.847 ô thay đổi](polish.json) trên toàn tầng so với bản 04.
- [Đối chiếu Paper](paper.json) trên bản sao localhost, không đăng nhập. 176.147 phép kiểm tại 1.188 chunk không sai lệch, gồm 174.594 ô tuyến và vùng bảo vệ, 916 ô bổ sung và 637 mẫu ở 7 cột quanh cây. Kết quả [75 đường đi, sân Guardian và sáu bãi](sylvaris-qa.json) giữ nguyên sau khi lưu. Kiểm thêm bản lưu ở X 1…11, Z −66…−35 có nền đi được Y 69 và Y 70…74 thông suốt. Lõi ngọc tại (5,112,−38) là sea_lantern.
- [Nhật ký sinh quái](spawns.tsv) có 300/300 lần sinh với vị trí người chơi mô phỏng, cộng 30 lần chỉ định loài. Sandbox cô lập báo lỗi lấy khóa công khai Yggdrasil. Không đánh giá xác thực online, tải multiplayer hay client.
- Nhật ký gốc nằm trong `.runtime_sandbox/m4_sylvaris_frame08/paper.log`. Máy chủ đã lưu và dừng. RELEASE HOLD.

## Sử dụng

Giải nén ZIP, mở index.html. Để dựng trong world thử trống, chọn một trong [region](Sylvaris-Regions.zip) hoặc [schematic](Sylvaris-Frame.zip) theo min_xyz trong tiles.json với offset nội bộ bằng 0. Tầng riêng floor_02_sylvaris, X/Z −1250…1249, Y 42…159. Bộ region chỉ chứa địa hình, không bao gồm level.dat, Core, dữ liệu người chơi hay logic NPC. Giữ bản 04 riêng.
