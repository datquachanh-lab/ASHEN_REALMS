# Human Vanguard T1 • Vạt sau

Thử nghiệm M3 trên bản riêng. Giữ nguyên bản dài ở ../facets. So sánh đồng bộ trong compare.mp4, video đủ hai góc nhìn trong vanguard-review.mp4. Đây là dựng GPU ngoại tuyến. Chưa chạy Minecraft hoặc kiểm chứng F5 multiplayer.

## Phạm vi

- Tách hai vạt tại eo, thu gọn cạnh trong để giảm văng trước–sau. Giữ nguyên vị trí tiếp xúc ở hông và lấy viền từ atlas V5. Mỗi vạt chuyển động theo chân tương ứng. Chưa có mô phỏng quán tính của vải.
- Gói .runtime_sandbox/m35_armature/vented/AshenRoyalRegalia.zip có SHA-256 9b2717a605c7be6e24aa74b17f7a02b4fd77339344bdb0ae5e26d340c8e21320. So từng nội dung với facets, chỉ humanoid_leggings/sentinel/human_vanguard_t1.png thay đổi trong 6.312 mục.
- ui/royal/armature/facets.py --vented --pack và cloth.py tạo gói từ bản projection và V5. Đã loại điểm đánh dấu atlas khỏi hình học trước khi đóng gói. Bản thử tagged-study.zip không sử dụng.

## Đo chuyển động

hem_check.py tính độ lệch trục trước–sau lớn nhất của tâm voxel vải phía sau dưới hông so với tư thế trung lập, tính theo pixel mô hình, loại trừ dịch chuyển điểm gốc chân. Mỗi mẫu là một chân trong một khung. Xem hem.json.

| Chuỗi | Mẫu | Đỉnh cũ | Đỉnh mới | Phân vị 95 cũ → mới |
|---|---:|---:|---:|---:|
| 144 tư thế | 288 | 10,87 | 8,56 | 9,80 → 7,64 |
| 360 khung video | 720 | 10,42 | 8,16 | 8,35 → 6,44 |

cloth_check.py --split --sweep --vented ghi nhận 0/144 tư thế có tâm voxel vải lọt vào khối chân hoặc bề mặt voxel giáp chân. Mỗi vạt liền một mảnh, tiếp xúc 14 voxel giáp. Phép đo không kiểm tra mọi giao cắt tại mép hoặc độ trễ mạng.

## Hiển thị

352 khung so với hình học voxel dựng độc lập từ atlas. Có 2.688 pixel thiếu, 1.342 pixel dư và 5.212 sai lệch độ sâu trên 15.936.432 pixel tham chiếu thấy được. Không mất trọn khung nào. Xem measurements.json và CSV. 174 ảnh đối chứng ngoài T1 khớp màu và độ sâu. Cần đối chiếu trực tiếp trên client trước khi chốt ngoại hình.

## Plugin thử riêng

Chỉ thay mã SHA-1 projection bằng d1ae3ff1d5f64fc2c7dcd9caf114473d477e6d37 trong bản sao R4Appearance.java tại .runtime_sandbox/m35_armature/vented/plugin. Maven offline đạt 1.496/1.496, không bỏ qua ca nào (regression.log). SHA-256 target/AshenRPG.jar CEA3E7C770CC9FDFE89E395CC4D196DB8710CFC44394CF67FEE55A660A8FECA6. NativePackCheck kiểm 6 gói qua localhost, byte nhận khớp và bản đổi một byte bị từ chối. Chưa thay plugin hoặc pack trên server. RELEASE HOLD.
