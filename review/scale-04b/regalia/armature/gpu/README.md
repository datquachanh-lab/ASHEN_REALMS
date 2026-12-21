# M3 · Human V5 · Chi phí GPU ngoại tuyến

[SHA-256 và kết quả](measurements.json) · [Góc đối chiếu Slim](../wear/wear-slim.png) · [Classic](../wear/wear-classic.png)

## Phạm vi

Trên RTX 3060, OpenGL 3.2, khung 384 × 480, một hình người tại khoảng cách giả lập 4 khối. Đầu vào lấy từ ModelPart 1.21.4 và tư thế tổng hợp. Ba lượt mỗi bản, mỗi lượt bỏ 12 khung làm nóng rồi đo 60 mẫu qua GL_TIME_ELAPSED. Thứ tự A/B, B/A, A/B. Không tính nạp texture, chuẩn bị đỉnh CPU, đọc lại điểm ảnh hoặc chi phí vẽ thế giới. Không quy đổi thành FPS trong Minecraft.

| Dáng tay | Bản gốc p50 / p95 (ms) | Bản nén p50 / p95 (ms) |
|---|---:|---:|
| Slim | 3,852 / 5,487 | 1,125 / 1,689 |
| Classic | 3,845 / 5,533 | 1,138 / 1,695 |

## Đối chiếu

Hai texture RGBA8 chiếm 41.943.040 byte trước và 6.717.440 byte sau, chưa tính mipmap hoặc vùng nhớ phụ. compact.py chỉ lưu các khối 4 × 4 × 4 có dữ liệu và kiểm giải mã toàn bộ. UV dự phòng được kiểm tại tâm mọi texel gốc. compact.vsh loại các đỉnh không thể thuộc mặt trước theo thứ tự bốn góc đã đo. compact.fsh loại tia ngoài biên mẫu Human hiện tại. Các biên này không áp dụng mặc định cho mẫu khác.

Giữa bản cũ và mới, SHA-256 trùng cho 48 khung mỗi dáng và hai ảnh tổng hợp. Đảo thứ tự mặt theo cùng hạt giống trên hai bản cũng cho ảnh trùng nhau. So riêng thứ tự cũ và thứ tự đảo có 142 điểm khác trên Slim và 143 trên Classic. Trong đó 141 và 142 điểm tương ứng có màu trùng chính xác với phép đo khi bỏ giáp ở cả hai thứ tự. Còn một điểm mỗi dáng chưa phân xử. Chưa kết luận hết nhấp nháy trong game.

## Tái hiện

Dùng Python với NumPy, Pillow chạy ui/royal/armature/compact.py cùng đường dẫn client 1.21.4 đã khóa sau khi có gói V5-wear-local.zip và các TSV ở .runtime_sandbox/m35_armature. Gói riêng nằm trong thư mục compact. Dùng ArmCheck và BodyCheck đã biên dịch với LWJGL 3.3.3. Truyền thư mục đo và đối số full, bật -Dtiming=true để đo. Chạy riêng với -Dshuffle=true và -Dskin=true cho hai đối chứng. Không triển khai ra server chung.

**PARTIAL · F5, nhiều người xem, shader ngoài, chi phí đám đông và nhận pack thực tế chưa kiểm. RELEASE HOLD.**
