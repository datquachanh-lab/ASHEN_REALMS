# Human Vanguard · Tà trước tách theo chân

[Đứng và bước](wear-slim.png) · [Chuyển động Classic](motion-classic.png) · [Chuyển động Slim](motion-slim.png) · [Số đo](overlap.txt)

Thử nghiệm offline độc lập. Không thay bản Regalia tích hợp. compact.py với tham số --cloth áp dụng cloth.py vào thể tích V5 trước khi nén. Phần tà dưới đai thuộc lớp quần trong thử nghiệm này. Khi chỉ mặc giáp ngực sẽ không có tà dài trước. Huy hiệu vẫn nằm nguyên trên lớp áo, gấu sau được rút ngắn và bỏ độ xòe cố định. Cần xem lại độ dài trước khi chọn phương án.

MotionCheck và BodyCheck dùng cùng 24 tư thế và cùng 16 tổ hợp tại 3 góc cho mỗi dáng tay như mẫu trước. Cả 16 tổ hợp cho hình phân biệt ở từng góc. Đây là phép đo GPU ngoài game.

cloth_check.py kiểm tâm voxel vải dưới đai với khối chân nền và các ô có giáp chân, giày tại từng tư thế. Tà trước từ 16/24 tư thế có giao xuống 0/24. Áo sau vẫn giao ở 6/24 tư thế cả trước lẫn sau. Mật độ lấy mẫu và độ dài khác nhau nên tổng số điểm không dùng làm tỷ lệ cải thiện. Phép đo không kiểm toàn bộ thể tích, đường may, tay, độ trễ hoặc hình trong client. Không chứng minh tránh mọi xuyên vải.

**PARTIAL** · Chỉ giữ thay đổi tà trước làm cơ sở. Chưa chấp nhận rút ngắn áo sau. F5 NOT_RUN · RELEASE HOLD.
