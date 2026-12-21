# Kiểm tra chuyển động Human Vanguard T1

[24 mẫu Slim](motion-slim.png) · [24 mẫu Classic](motion-classic.png) · [Thông số khớp](poses.tsv)

PoseRead.java dùng mã cache 1.21.4 để dựng gdh và gco riêng cho mỗi dáng người và từng lớp giáp. Đầu vào do kịch bản đặt, gồm 12 bước chạy, 6 tư thế vung tay đứng và 6 tư thế vung tay cúi, có xoay đầu. Mỗi dòng TSV ghi số mẫu, lớp, bộ phận, vị trí XYZ và góc XYZ theo radian. MotionCheck.java đặt từng bộ phận theo góc riêng của nó, dùng phép quay ZYX, khoảng cách tới tâm 4 khối, FOV dọc 70 độ. Camera xoay 15 độ mỗi ảnh, thay đổi góc cao. Không chạy game, không có vũ khí cầm tay hay địa hình.

Chạy PoseRead.java ở chế độ Java source-file với classpath 1.21.4 tại m35_armature. Biên dịch cùng lúc ArmCheck.java, BodyCheck.java và MotionCheck.java với LWJGL. Chạy ArmCheck với -Dmotion=true, hai đối số là đường dẫn integration và full. Thư mục cần poses.tsv, các TSV hình học, bản V5-wear-local.zip và test.vsh, test.fsh của ShaderRead.

Sai lệch lớn nhất theo từng thành phần vị trí và góc đều bằng 0 cho 24 mẫu × 6 phần × 2 kiểu tay × 2 lớp giáp. Đây là đối chiếu các khớp trước khi vẽ. Chưa đo sai số trên client thật hoặc độ trễ lúc di chuyển.

**Mỹ thuật còn lỗi.** Bước chạy rộng ở hàng 1 và 2 cho thấy chân vượt qua vạt trước và áo choàng sau. Hàng 4 cho thấy áo choàng bị nâng ngang theo thân. Chưa duyệt cho các tộc khác. F5 NOT_RUN. RELEASE HOLD.
