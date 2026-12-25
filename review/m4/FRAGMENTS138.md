# Summit138 · Mảnh triệu hồi và chìa Guardian

## Vòng săn trên 7 tầng

Mỗi tầng có 4 sân B1–B4. Cùng số B trên hai tầng dùng hai mã khác nhau. Chỉ người kết liễu nhận vật phẩm theo cơ chế chia chiến lợi phẩm hiện tại. XP tổ đội vẫn đi theo luật có sẵn.

| Nguồn | Mảnh triệu hồi | Hòm niêm phong | Mảnh chìa |
|---|---|---|---|
| Quái thường | 25% × 1 | 3% | Không |
| Tinh anh | 55% × 1 | 10% | Không |
| Mini-boss Bi | Không | Không | 75% × 1 phần i |
| Hòm săn | 1–2 cùng loại và 1 nguyên liệu tầng | Không | Không |

Hai lượt rơi mảnh và hòm độc lập. Chọn đều một trong bốn loại triệu hồi. Áp dụng hệ số giảm chiến lợi phẩm khi lệch cấp cho quái thường và tinh anh. Mảnh chìa theo tỷ lệ riêng của mini-boss. Tỷ lệ là thông số thử. Trước đây nhiệm vụ cấp chứng nhận cố định, chưa có tỷ lệ rơi từng phần để so sánh.

- `/ashen hunt keys` trên tầng đang chơi cho biết tên từng mini-boss, mã mảnh, số dư, tình trạng ghép và các nút thao tác.
- `/ashen hunt open` mở một hòm tầng hiện tại. Hòm là vật phẩm trong ví, không đặt rương vật lý giữa bản đồ.
- `/ashen hunt bind 1` ghép 3 mảnh B1. Thay 1 bằng 2, 3 hoặc 4 theo sân. Ví dụ tại Valthera, 3 `summon_1_1` mở Armored Warbear. Mỗi sân vẫn tuân thủ khoảng cách, sức chứa và thời gian hồi.
- `/ashen hunt bind boss` ghép 1 mảnh mỗi loại từ `key_1_1` đến `key_1_4` ở Valthera. Không thể dùng 4 mảnh trùng. Mỗi người vào Guardian thường phải có cả chứng nhận nhiệm vụ bước 4 và chìa đã ghép. Không thu hồi các tầng đã mở. Vô Tận và raid giữ luật riêng.
- `/ah find t1` tại Nexus mở danh sách theo tầng. Dùng `/ah wallet` để bán và `/ah mine` để xem lô đã đăng. Mảnh rời và hòm chưa mở có thể giao dịch trực tiếp và qua kho bang. Ví dụ `/ah sell key_1_4 1 150` là đăng một mảnh giá 150 vàng cho cả lô, cần xác nhận. Đây chỉ là ví dụ giá.

## Quyền và cân bằng

Quyền mở sân gắn với UUID, đời nhân vật, tầng và loại. Ghép một lần, không mất khi thua. Thay đổi số dư và biên nhận nằm trong cùng giao dịch SQLite V4. Không tự ghép khi nhặt hoặc mua. Khởi động lại dùng biên nhận cũ. Mảnh dư vẫn có thể bán. Tác động cần theo dõi là cầu giảm khi phần lớn người chơi kỳ cựu đã mở đủ sân.

Ước tính riêng cho người chơi tự farm, không mua hàng, mở mọi hòm và không bị giảm vì chênh cấp. Mô phỏng 20.000 lượt mỗi nhóm bằng Python Random(138), nhận ngẫu nhiên theo bảng trên, dừng khi đủ 3 mảnh của từng B. Trung vị là 65 quái thường hoặc 28 tinh anh, phân vị 90 là 99 hoặc 42. Thu đủ 4 phần chìa cần trung bình 5,33 lần hạ nếu chỉ đánh lại đúng con còn thiếu. Đây là ước tính thiết kế, chưa đo thời gian chờ sân và giá chợ trong game.

## Kiểm chứng

- [Kiểm thử offline](fragments138-offline.json) đạt 160/160 tập trung và 2.226/2.226 hồi quy, 0 bỏ qua. Lượt 138b lỗi một ca SealRouteTest vì mất cụm “Nhận chìa khóa”. 138c bổ sung “Nhận chìa khóa thô” và hướng dẫn ghép, giữ nguyên kiểm thử. Đã kiểm 28 định danh, biên tỷ lệ, cách ly tầng và đời nhân vật, trừ đúng loại, giao dịch trực tiếp, hoàn tác khi tràn số và phát lại biên nhận sau restart.
- [Paper localhost](fragments138-paper.json) khởi động hai lần, đóng sạch. Công cụ gọi dịch vụ của JAR thật với ba ví nhân tạo trong SQLite riêng, hai người mua tranh cùng lô, một mua thành công, lô khác được trả lại. Tổng 300 vàng, không còn lô mở, 5 biên nhận chợ, 2 ghép và 1 mở hòm. Đã đóng và mở lại DB thử trong phiên đầu. Lần khởi động thứ hai kiểm tải plugin khi bỏ công cụ đo. Có 31 cảnh báo marker sớm mỗi lần như hồ sơ kiểm tra bản đồ.
- Bản dựng chứa thay đổi ValtheraHost có sẵn ở worktree so với 137m. Không chỉnh file đó trong phần này. SHA-256 AshenRPG.jar `E31518B23F415337385A648DAF916F866E4E41E82219274DBE9E2D1B09A0FA0A`.
- Chưa đăng nhập client. Chưa nghiệm thu trận thật, việc chọn mục tiêu khi đội có người thiếu quyền, giao diện và tỷ lệ lưu thông của mảnh. Không thay máy chủ playtest đang dùng. RELEASE HOLD.
