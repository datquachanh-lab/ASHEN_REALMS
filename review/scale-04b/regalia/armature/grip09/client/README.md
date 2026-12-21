# M3 · Grip09 HUD · PARTIAL

17/12/2026 · Một client 1.21.4 từ cache, Paper localhost, Human Vanguard nam cầm Greatsword T3 ở ô 1. RELEASE HOLD.

| Kiểm tra | Quan sát trực tiếp |
|---|---|
| [Góc thứ nhất](first.png) | Kiếm dựng bên phải, nhìn nghiêng, không che tâm hay dòng tài nguyên khi đứng. |
| [F5 trước](front.png) và [sau](nineRear.jpg) | Kiếm hướng lên, huy hiệu lưng hiện rõ. Dòng HUD ngang phần chân ở góc máy này. |
| Đánh trúng | Máu golem 100 → 68,34552 → 36,69104. [RES x1](nineHit0.jpg) và [RES x2](nineSwing.jpg) còn cách chuôi kiếm khi tay trở về nghỉ. |
| Vung kiếm | [CD 0,5 s và hạt hiệu ứng](nineSlash.jpg). Chưa bắt được lưỡi kiếm giữa nhịp vung hay CD cùng RES. Chưa loại trừ chồng chữ ở mọi trạng thái. |
| [Di chuyển](nineFlow.jpg) | Nhấn ngắn W và D không đổi tọa độ. Dòng nước thử trong bản sao đẩy X từ 1,928 đến 4,537 và Z từ 21,048 đến 19,606. Đã gỡ nguồn nước. Chưa xác minh bước chạy chủ động. |

## Đối soát

Trong `.runtime_sandbox/m35_armature/grip09_qa/play/paper.log`, 18:50:58 ghi nhận EQUIPPED_VALID/23.76, 18:52:18 nạp pack thành công, 18:53:03–41 đo máu golem, 18:54:36 đo dịch chuyển. Paper lưu các chiều và thoát mã 0. Client đã ngắt kết nối, Owner tự đóng cửa sổ.

[Đối chiếu sau shutdown](checks.json) với bản đầu vào grip07/play cho thấy 9 stack RPG khớp các trường đã đo. Hash hàng của item_instances, player_equipment, item_tx_ledger và durability_death_ledger không đổi. SQLite quick_check trả ok. Hai kiếm T3 đời 1 giữ 130/140 revision 4 và 110/140 revision 5. Client thoát mã 0. Hash client.log ghi sau khi thoát. Lỗi DNS Yggdrasil lúc 18:55:53 xảy ra sau khi Paper dừng. Phiên localhost không xác minh đăng nhập trực tuyến.
