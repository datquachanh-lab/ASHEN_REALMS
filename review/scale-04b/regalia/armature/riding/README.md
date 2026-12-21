# M3 · Human Vanguard T1 · Vạt áo theo chân

[Đứng và bước](wear-slim.png) · [24 góc Slim](motion-slim.png) · [24 góc Classic](motion-classic.png) · [Mẫu trước](../motion/motion-slim.png)

Bản thử giữ vương miện, sao, vai và huy hiệu liền trên lưng của Human nam V5. Thay vì rút ngắn toàn bộ áo, phần trên kết thúc tại đai, hai vạt dưới theo hai khớp chân. Mặc riêng giáp ngực chỉ có phần trên. Vạt dưới thuộc quần. Góc nghiêng vẫn thấy khoảng hở giữa vải và đùi khi sải chân. Đây là kết cấu chia vạt cứng, chưa có mô phỏng vải mềm. Không nhân rộng trước khi duyệt hình và kiểm F5.

## Đối chiếu ngoại tuyến

| Tâm voxel vải giao với chân | Mẫu trước | Mẫu chia vạt |
|---|---:|---:|
| Trước, 24 tư thế | 16 | 0 |
| Sau, 24 tư thế | 6 | 0 |
| Trước, 144 tư thế bổ sung | 110 | 0 |
| Sau, 144 tư thế bổ sung | 30 | 0 |

[24 tư thế](poses.txt) · [144 tư thế](sweep.txt) · [Thông số khớp](sweep.tsv) · [Atlas](pages.json)

Số liệu đếm tư thế có ít nhất một điểm giao. Đo phần vải trước và sau ở tâm voxel với khối chân và các bề mặt giáp chân, giày đã lấy mẫu. Không kiểm mọi phần thể tích, giao nhau giữa hai vạt, tay, vũ khí hoặc độ trễ. Bộ 144 mẫu dùng ba biên độ bước, đứng và cúi, 24 pha mỗi tổ hợp. Đã dùng kết quả để chỉnh mép lưng nên đây là kiểm tra hồi quy. 3.456 bản ghi khớp được so sánh giữa Slim, Classic và hai lớp giáp. Kiểm liên thông theo mặt cho mỗi nửa tà trước, vạt sau và mảnh lưng đều có một khối liên tục tiếp xúc lớp gốc.

Chạy compact.py với đường dẫn JAR client cục bộ và --split. PoseRead.java với -Dsweep=true lấy chuyển động từ lớp game với trạng thái thử. cloth_check.py --split và thêm --sweep cho bộ 144. integration.py --split tạo ZIP mới trên nền Regalia trong .runtime_sandbox/m35_armature/split. ShaderRead.java đọc gói qua bộ nạp cache Minecraft 1.21.4. BodyCheck và MotionCheck vẽ ngoại tuyến bằng shader đã nạp. 16 tổ hợp ở 3 góc cho mỗi dáng tay đều cho ảnh phân biệt, chuỗi pixel khớp bản shader thử. 144 mẫu bổ sung đo hình học, không chụp trong game.

ZIP SHA-256 b62d19f4f1c43fe830c646042be1d0698b0f3e3dfaf679768347d8b27c1cd512. R4Appearance chỉ thêm SHA-1 8fa17ed8439cf0670fd81ca0e9395d96d4f95b62 cho localhost offline. Không đổi gói mặc định.

**M3 · F5 NOT_RUN · RELEASE HOLD**

Bản sao trong split/plugin đạt 1496/1496 Maven offline, không bỏ qua ca nào. JAR SHA-256 32632F5A36B371946691313615389C630EB8FF4E71DD72022DD07F44649A651B. NativePackCheck nhận đúng từng byte qua localhost với cả bốn ZIP, bản sửa một byte đều bị từ chối. Chưa triển khai.
