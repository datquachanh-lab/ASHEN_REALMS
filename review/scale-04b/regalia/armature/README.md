# M3 · Human Vanguard V5 · Thử khối giáp tay trên lớp mặc

[Ảnh OpenGL](poses.png) · [Số đo](corner-check.txt) · [Dấu vân tay](offline.json)

**PARTIAL · Minecraft NOT_RUN · RELEASE HOLD.** Chỉ dùng với bản sao studio 1.21.4. Không dùng gói thử làm bản Regalia chung.

## Cách hoạt động

Lấy 652 tam giác từ nhóm Arm R của Human nam V5, bỏ bàn tay, lớp da và băng tay. Dữ liệu 64 × 128 × 64 chứa 38.155 ô có vật liệu. Tay còn lại được phản chiếu. Chưa đối chiếu các chi tiết bất đối xứng riêng của tay trái.

Chương trình đổ bóng suy ra trục của từng tay từ vị trí và UV mặt trước giáp. Dùng vị trí đã diễn hoạt trong cùng khung hình để chiếu khối giáp, không dùng đồng hồ hoặc tọa độ máy chủ. Không có ItemDisplay, thực thể phụ hay nhân vật thay thế. Phần thân và chân vẫn dùng lớp biped. Gói thử chỉ chứa mẫu Human, mũ T2 và thân T1, kèm ô skin Kai cố định của studio. Không có logic chọn tộc, giao dịch hoặc cấp đồ.

## Kiểm tra độc lập

- Mã ở ui/royal/armature. Chạy prepare.py rồi pack.py với đường dẫn JAR client Vanilla 1.21.4 cục bộ. Cần gói native và sunward.zip đã khóa trong hai tập lệnh. Dữ liệu thử nằm trong .runtime_sandbox/m35_armature.
- ArmCheck.java chạy Java 21 và LWJGL 3.3.3 với OpenGL 3.2 ẩn. Đầu vào là thư mục trên, dùng packed.rgba đọc lại từ PNG trong ZIP. Dựng sáu ảnh, tiếp đến 24 tư thế × tám hoán vị thứ tự đỉnh. So sánh bốn mép ngoài với chiếu độc lập các góc của từng ô có vật liệu. Sai số tối đa 0,897 px trên khung 320 × 320. Phép đo không đánh giá độ đúng của từng điểm ảnh bên trong.
- Bốn đối chứng gồm mặt UV lân cận, texture thường, texture cùng kích thước thiếu dấu và phép chiếu trực giao có dấu. Kiểm thêm khôi phục 512 × 256 texel gốc của lớp mặc tại tâm từng texel từ hai lớp.
- Chương trình thay định nghĩa rendertype_armor_cutout_no_cull trong pack thử. Dấu riêng giới hạn nhánh chiếu khối, nhưng việc ghi độ sâu có thể làm tăng chi phí cả khi vẽ giáp thường. Chưa đo hiệu năng, tương thích shader ngoài, các lớp phủ hay khả năng nạp thật.

## Cần kiểm trực tiếp

Xác minh client nạp được chương trình, UV và phép biến đổi đúng với dữ liệu thật. Kiểm F5 trước và sau khi chạy, xoay, sử dụng vũ khí, cúi, hai dáng tay và người xem thứ hai. Kiểm giao diện túi đồ, góc nhìn thứ nhất, giáp sắt thường, hỗn hợp các tier và từ chối pack. Không nhân rộng tới khi xác nhận không xuyên, không lệch khi chuyển động và mỹ thuật đạt yêu cầu.
