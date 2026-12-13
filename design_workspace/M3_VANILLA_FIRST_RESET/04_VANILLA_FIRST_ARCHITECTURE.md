# Kiến trúc Vanilla-first

**PROPOSED — Luồng chính.** Minecraft Vanilla gửi thao tác chuẩn tới Paper. Core xác thực nhân vật, quyền, cooldown, resource, mục tiêu và inventory; sau đó cập nhật trạng thái có thẩm quyền. Lớp hiển thị nhận kết quả đã chấp nhận, ánh xạ ID gameplay sang biểu hiện có version. Lỗi tải pack, mất người xem hoặc reload không hoàn tác sát thương, tiêu hao hay phần thưởng.

| Miền | Hợp đồng đề xuất (PROPOSED) |
|---|---|
| Player và tùy biến | Entity player, camera, tay và slot mặc định. Giữ skin người chơi; phân biệt race/class bằng phối màu, huy hiệu, tên, trang bị và lựa chọn ngoại hình đã duyệt. Không yêu cầu đổi skin tài khoản. Cánh, đuôi và animation toàn thân tùy ý nằm ngoài baseline player. |
| Vũ khí và giáp | Server quản lý stack, slot, damage và số lượng. Registry ánh xạ item ID ổn định sang model handheld, texture equipment hoặc biểu tượng pack. Mỗi định danh có tên và vật phẩm Vanilla thay thế. Đổi pack không đổi dữ liệu vật phẩm hay công thức. |
| RPG UI và accessibility | Dùng menu inventory hiện có cho thao tác, action bar/boss bar cho thông tin ngắn, văn bản cho chi tiết. Tín hiệu nguy hiểm dùng cả hình dạng và chữ/âm thanh khi phù hợp. Owner duyệt hành vi khi từ chối pack; đề xuất vẫn cho chơi với giao diện cơ bản. |
| Combat và skill effects | Server xác nhận hit và chi phí trước khi phát hiệu ứng. Adapter hiển thị dùng âm thanh, particle và animation Vanilla phù hợp; lọc theo khoảng cách và giảm hiệu ứng trang trí khi đông. Telegraph cần thiết cho né đòn vẫn đọc được ở cấu hình thấp. |
| Monster, NPC và boss | Core giữ AI, hitbox, tương tác, pha boss và loot. Adapter riêng theo loại thực thể ánh xạ appearance ID sang hình thể Vanilla hoặc biểu hiện đã được duyệt. Đổi adapter không đổi quy tắc va chạm, sát thương hay phần thưởng. Chưa chọn engine. |
| Multiplayer và lifecycle | Khi join, respawn, đổi world hoặc vào tầm nhìn, tạo lại phần nhìn từ state server hiện tại; loại sự kiện cũ theo phiên/version. Không dùng snapshot item của client để sửa inventory. Hai viewer có mức chi tiết khác nhau vẫn thấy cùng slot, mục tiêu và pha combat. |
| Phân phối và vận hành | Phiên bản pack và bảng mapping đi theo cặp; chuẩn bị pack fallback. Đo thời gian join, lỗi tải pack, thời gian tick, tải mạng theo viewer và số entity ở cảnh boss. Ngưỡng và quy mô thử chờ Owner duyệt. |

VERIFIED — Hồ sơ M3_UX_83 ghi nhận nền item model, helmet, texture worn armor và tooltip trên 1.21.4, cùng giới hạn hình thể player. UNKNOWN — Độ trung thực trên tất cả slot, loại skin, GUI scale và tải nhiều người cho baseline này. Không có kết quả runtime mới.
