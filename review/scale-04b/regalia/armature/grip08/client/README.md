# M3 · Grip08 HUD · 17/12/2026 · PARTIAL

Một client từ cache, 1080×680 GUI 2, Scale04A Human Vanguard nam, Paper 127.0.0.1:25719. [Đối soát](checks.json) và [gói thử](../verified-hud.json). Pack trong cache khớp SHA-256 66f696d994b573e5ce8966e2046a26aede5b58ba3f73cf59d487bdeaaa0a7a21. Log Paper tại `.runtime_sandbox/m35_armature/grip08_hud/play/paper.log` ghi EQUIPPED_VALID/23.76 lúc 18:22:22 và SUCCESSFULLY_LOADED lúc 18:29:39. Xác thực trực tuyến không kiểm thử.

| Kiểm tra | Quan sát |
|---|---|
| [Đứng yên](first.png) | Lưỡi dựng lên bên phải, không chạm chữ Poise hay tâm ngắm. |
| [F5 trước](front.png) · [sau](rear.jpg) · [vung](frontattack.jpg) | Kiếm nằm trong tay khi đứng và ở khung vung chéo. |
| [Vung](hit0.jpg) · [trúng](hit1.jpg) · [hồi](recover.jpg) | Kiếm đi qua dòng STA rồi khuất khi CD 0.9s và RES x1 hiện. Khi kiếm trở lại, RES x1 chạm chắn tay. Không kết luận nguyên nhân từ mô phỏng. |
| [Đòn thứ hai ở F5](rearhit.jpg) | HP golem 100 → 68,34552 → 36,69104. Đã thấy CD và RES. Không quan sát thấy nhãn COMBAT cùng CD. |
| [Di chuyển](moving.jpg) | Bấm nhả W/D chưa tạo bước đi đo được. Dòng nước thử đẩy X từ 2,974 sang 7,314 ở Z 24,325. Đã bỏ nguồn nước. Chưa xác nhận chạy liên tục. |

PNG là F2, JPG là ảnh Computer Use. Chỉ dùng bản sao Grip07, không đổi nguồn. Sau khi dừng, SQLite quick_check ok, 4 bảng đối chiếu khớp, 9 instance khớp số lượng và định danh. Kiếm đang dùng ô 1 giữ 130/140 revision 4. Kiếm dự phòng giữ 110/140 revision 5, đổi từ slot NBT 9 sang 7, đã thấy ở slot 7 lúc 18:30:03 trước khi điều khiển. Không xác định nguyên nhân đổi ô. Paper và client đều thoát mã 0. RELEASE HOLD.
