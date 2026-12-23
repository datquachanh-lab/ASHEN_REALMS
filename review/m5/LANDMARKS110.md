# Summit110 · Dịch vụ trên bản đồ Nexus

![Bảy điểm dịch vụ và tọa độ tại Nexus](legend110.png)

Bảng trên minh họa bảy mẫu 9 × 9 phóng lớn. Trong game, cấu hình NMinimap yêu cầu kích thước 7 × 7 và giữ đúng chiều khi xoay bản đồ tròn. Cờ trắng vẫn đánh dấu vị trí của cổng. Hình đe thay dấu đỏ ở Lò Rèn của Nexus và cả bảy tầng. Các dấu cố định không cho biết NPC đang đứng tại đó hoặc cổng đã mở cho người xem.

## Đối chiếu

- [Danh sách mốc](landmarks110-points.json) lấy từ [NexusDesk](../../src/main/java/com/ashenrealms/rpg/listeners/NexusDesk.java), TowerPortal và danh sách cư dân. Giữ nguyên tọa độ của 16 cổng và 8 điểm rèn. Thêm 6 quầy tại Nexus. Không bật radar quái hoặc vị trí người khác.
- [Công cụ đo](../../tools/m6/Landmarks110Probe.java) kiểm ô đứng của NPC bằng hàm Core, hai ô thông tại tâm cổng, bộ lọc từng world, biểu tượng và độ lệch trên bản đồ với người xem tổng hợp. Không sinh NPC, không tạo tài khoản.
- [Công cụ tạo gói](../../tools/m6/landmarks110.py) so sánh bốn biến thể trái, phải, tròn và vuông cho mỗi biểu tượng. Kiểm cả giá trị alpha, bỏ qua hai cột siêu dữ liệu của NMinimap. Giữ nguyên shader và các tệp mỹ thuật cũ. [Bảng chú giải](../../tools/m6/legend110.py) dựng trực tiếp từ mẫu pixel.
- 15 cảnh báo gồm 8 cổng về và 7 điểm rèn ngoài Nexus. Khi NMinimap nạp cấu hình, Core chưa báo sẵn sàng cho các thế giới này. Các cảnh báo vẫn được giữ trong log để phát hiện sai lệch.

## Lịch sử kiểm thử

Lần đóng gói đầu dừng vì công cụ thiếu import. Gói kế tiếp dùng Core 109 bị từ chối với `Large Regalia archive`, thiếu dịch vụ HTTP Regalia. Paper đã tắt sạch. Không sử dụng bản đó. Log riêng có SHA-256 `70e078dc73632aa409eb8f9ca6c32bdc06a5d21b5667ccf1064c85dae4f2efac`.

Core 110 đăng ký riêng gói 74.903.057 byte theo SHA-256 và SHA-1 giao thức. Không nới giới hạn cho gói khác. Kiểm tệp đúng kích thước nhưng sai nội dung và hai kích thước lệch một byte.

## Bản bàn giao

Chỉ dùng `.runtime_sandbox/Summit110b-private.zip` trên máy QA. SHA-256 `a3aed69a52e396aa6f9e4c181b25c249227e3798ac017097c67b0a194ff19073`. Gói gồm 755 tệp, giữ nguyên 745 tệp của Summit109, thay Core, Regalia và cấu hình NMinimap, thêm 7 PNG. Không kèm công cụ đo, tài khoản, playerdata hay cơ sở dữ liệu.

- [Offline](landmarks110-offline.json) đạt 59/59 tập trung và 2.128/2.128 hồi quy, đối chiếu 743 đầu vào. [Paper](landmarks110-paper.json) mở và restart với 10 plugin, phát đúng hai ZIP qua HTTP loopback, 74 glyph khớp bản sinh trong cả hai lượt. SQLite V4 toàn vẹn, 9/9 ID thế giới khớp, không đăng nhập. Lỗi khóa Yggdrasil trong môi trường offline vẫn còn.
- Phiên đo riêng sau restart ban đầu bị chặn do công cụ chỉ chấp nhận tên thư mục cũ. Sau khi thêm đúng đường dẫn sandbox mới vào công cụ, kiểm lại 30/30 vị trí trên bản có Core 110. Đã chuyển plugin đo ra khỏi server sau khi tắt.
- Trình tự tái lập trên máy có cache và các đầu vào đã khóa gồm `python -B tools/m6/landmarks110.py --probe`, sau đó `--assemble`. Cần thư mục mới. Để đối chiếu các bản ghi sẵn có, chỉ dùng `--report-only`. Không thay đổi gói nếu byte sinh ra lệch mã băm.

Chưa kiểm thao tác, độ rõ, chồng biểu tượng hoặc hiển thị bản đồ trên client Vanilla. NMinimap và AuthMe Legacy vẫn ngoài phạm vi phiên bản đã công bố. **RELEASE HOLD.**
