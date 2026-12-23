# Summit99 · Cổng và Lò Rèn trên minimap

**Bản thử localhost cho Paper 1.21.4. RELEASE HOLD.** [Tọa độ đầy đủ](markers99.json) · [Kiểm NMinimap](map99-paper.json) · [ZIP không kèm plugin kiểm định](summit99-paper.json)

## Cách đọc

Cờ trắng đánh dấu cổng, dấu đỏ đánh dấu Thợ Rèn. Đây là vị trí cố định. Mốc cổng không biểu thị đã đủ điều kiện đi qua. Mốc Thợ Rèn không bảo đảm NPC đã xuất hiện ở khoảng cách xa. Không thêm dấu người chơi, quái hay khu vực an toàn. Không thay đổi chỉ đường, quy tắc qua cổng hoặc vị trí NPC.

| Thế giới | Cổng (X, Z) | Thợ Rèn (X, Z) |
|---|---|---|
| Nexus | Tầng 1–7 tại Z 50, X từ −36 đến 36 cách 12. Eternal Nexus tại 0, −50 | 22, −8 |
| Valthera | 95, 212 | 115, 172 |
| Sylvaris, Khazrund, Drak’Gor, Noctharis, Draconis, Aetherion | 0, 84 ở từng tầng | 32, −18 ở từng tầng |
| Eternal Nexus | 0, 24 | Không đặt |

## Bằng chứng và giới hạn

1. [Bộ trích xuất](../../tools/m6/MapRoutes99.java) đọc mã cổng từ TowerPortal.Route, quầy Nexus từ NexusDesk và cư dân từng tầng từ Core 97, sử dụng bố cục V4 trong gói Summit98. Tên thế giới dùng đúng mã kỹ thuật, kể cả floor_03_khaz_drumm. So toàn bộ 24 dòng với dữ liệu đã lưu.
2. [Phép kiểm trên Paper](../../tools/m6/Map99Probe.java) dùng thế giới đã nạp, kiểm hai ô có thể đi qua tại tâm từng cổng và gọi hàm chọn chỗ đứng của Core tại tám điểm rèn. Không sinh NPC. Sau khi chín thế giới đã có mặt, gọi trực tiếp phương thức staticMarkers của listener đã đăng ký với người xem mô phỏng. Kiểm tập điểm của từng thế giới, tên biểu tượng đã nạp và độ lệch trên bản đồ ở tỷ lệ mặc định. Chạy cả lần đầu và sau restart. Không kiểm đường đi tới cổng, phát gói tin, che khuất, khả năng đọc hay hiển thị trong Minecraft.
3. [Công cụ đóng gói](../../tools/m6/map99.py) đối chiếu 740 tệp giữ nguyên của [Summit98](SUMMIT98.md), chỉ thay phần static-markers trong cấu hình NMinimap. Gói riêng trên máy QA là `.runtime_sandbox/Summit99-private.zip`, SHA-256 `02d6c8fb3faa718fe78f45af41da97b8cc9c0b66ccface6ae1fdf6b3ce748cbe`. Không đưa JAR, tài khoản, dữ liệu người chơi hay log thô lên GitHub.

## Tái kiểm

Trên máy QA có Java 21 và cache localhost đã kiểm, dùng `python -B tools/m6/map99.py --report-only` cho phần đo và `--clean-report` cho gói cuối. Chỉ khi chuẩn bị môi trường thử mới có cổng 25755 trống, dùng `--clean-run` để kiểm ZIP cuối qua hai lượt Paper tự dừng. Cần thư mục đích m4_summit99 chưa tồn tại. Không sử dụng bản sao đã chạy cho một lượt mới. Trình tự tạo lại từ ZIP nền là `--run` rồi `--stage` trong môi trường trống.

Gói cuối đã khởi động và restart sạch với 7 plugin, giữ 9 UID và đúng SHA-256 cấu hình. Cả hai lần đều không lấy được khóa Yggdrasil do môi trường offline. Các giới hạn phiên bản, xác thực và plugin của Summit98 vẫn còn hiệu lực.
