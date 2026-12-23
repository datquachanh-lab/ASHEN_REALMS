# Summit127 · NMinimap trên Paper 1.21.4-232

F1-02 · Đã kiểm gói dữ liệu trên server, chưa kiểm người chơi. RELEASE HOLD.

Trong NMinimap 1.0.9-quickfix-3, PacketEventsEntityHook.spawnItemFrame gửi ITEMSTACK ở 9 và BLOCK_FACE ở 8. teleportItemFrame tiếp tục gửi BLOCK_FACE ở 8. Trên Paper 1.21.4, ItemFrame.DATA_ITEM là 8, DATA_ROTATION là 9. Lỗi client tại trường 9 khớp với xung đột này.

[Plugin đi kèm](../../tools/m6/Frame127.java) thay riêng hai phương thức trên hook NMinimap. Hướng nằm trong dữ liệu spawn. Khi đổi hướng chính, chỉ tạo lại khung ảo phía trước của người xem. Giữ nguyên bản đồ, cờ ẩn, các khung trên/dưới và luồng gói khác. Phiên bản bị khóa vì dùng trường nội bộ. Nếu kiểm tra thất bại, adapter yêu cầu tắt minimap. Không dùng hot reload.

[Chạy thử](../../tools/m6/frame127.py) · Lượt đầu dừng vì kiểm sai dấu ID. SpigotEntityIdUtil.nextEntityId cấp từ −1000000 giảm dần. [Lượt b](frame127-paper.json) dùng bản đồ thực của plugin và kiểm ID riêng của ba khung. Cả fresh và restart đều mã hóa gói spawn và metadata bằng PacketEvents, đọc bằng codec Paper đủ sáu hướng, khớp thực thể, mã bản đồ và kiểu dữ liệu. Kiểm font và mốc sau khi nạp world. Giữ nguyên 761 tệp của Summit126. Môi trường cô lập báo lỗi lấy khóa online, cảnh báo tên máy và mốc trước lúc nạp world.

Trên sandbox playtest đã dừng, đã đặt AshenFrame127.jar và trả tên NMinimap.jar cho lần mở sau. Giữ nguyên Core và Visuals v6 riêng của playtest. Bản này chưa kèm menu Summit126. Không mở lại VPN hoặc client.

Còn kiểm bằng client 1.21.4 có pack, đăng nhập, bật /mm, xoay qua bốn hướng, nhìn lên/xuống, chuyển tầng và vào lại. Theo dõi mất kết nối, nhấp nháy, khung thừa và sai vị trí. Khi cần quay lại, dừng sạch rồi đổi đuôi cả hai JAR minimap và adapter thành .disabled. /ashen map độc lập ở bộ Summit127.
