# KQ · Kiểm tra chéo JAR và ba pack M3

[Đối chiếu offline](verification.json) · [Đăng nhập lại trên bản sao sau nâng bậc](rejoin.json)

## Kết quả

Mã KP trong JAR được gọi trực tiếp bằng trình kiểm riêng. 18 mẫu × 7 tộc × 4 class × 7 bậc cho 3.528 đầu vào. Với vũ khí, class nằm trong mẫu gốc. Bốn class xem cùng một công thức vũ khí thấy cùng một thiết kế theo tộc và bậc. Đây là kiểm tra hình ảnh, không kiểm quyền trang bị. Tổng cộng 588 mẫu vũ khí và 1.176 mẫu Sentinel. Mỗi mã xuất hiện trên cả vật liệu và thẻ Lò Rèn nên có 3.528 nhánh thuộc 34 bộ chọn. Số nhánh trùng số đầu vào do cách tính khác nhau.

- Kiểm chữ ký SHA-1 do RoyalUi trả về, định nghĩa vật phẩm, đường dẫn model, PNG 64×64, UV, giới hạn tọa độ và mã hình ảnh. Trình kiểm không dựng hình trong Minecraft.
- Atelier giữ nguyên các nhánh vũ khí khi dùng Sentinel. Compact và Atelier không chứa nhánh Sentinel nên vật liệu dùng đường dự phòng. Mỗi thẻ Lò Rèn quay lại định nghĩa Compact khi không khớp mã. ForgeIcon trả null cho menu không pack.
- Ban đầu trình kiểm đòi mọi định nghĩa vật liệu trong Compact phải bằng Vanilla. So sánh đủ danh sách vật liệu cho thấy 3 nhánh kỹ năng có sẵn. Kiểm riêng rìu sắt / Heavy Strike, kiếm vàng / Counter Stance, ngọc lục bảo / Elven Focus. Sau nhánh trang bị, từng nhánh kỹ năng phải giữ nguyên mã và model, sau đó mới tới định nghĩa Vanilla 1.21.4. Không sửa JAR hoặc pack.
- Phiên đồ họa đã vào server trên bản sao KP sau nâng. Dừng sạch theo yêu cầu trước khi nhận pack, không điều khiển máy. So sánh 7 bảng và 9 vật phẩm sau khi thoát với bản sao nguồn. Danh sách trường của từng vật phẩm theo [KP](../kp/result.json). Chưa xác minh hình ảnh client, giáp khi mặc hoặc nghiệm thu RC-19B.

## Tái lập offline

Tại gốc worktree, chạy `python -B review/scale-04b/kq/verify.py <client-1.21.4.jar>` bằng JDK 21 và Python có Pillow, PyYAML. Cần JAR KP đã lưu và XML Surefire của SentinelArtTest trong `.runtime_sandbox/kp_sentinel/target` để nạp đúng dependency Maven đã có. Chỉ biên dịch VisualKeys trong thư mục tạm. Kiểm nguồn lớp ở thời điểm chạy để loại trừ target/classes. Không chạy Maven, Paper hoặc client.

RELEASE HOLD · Chưa mở M4.
