# Summit109 · Từ chọn nhân vật tới nhiệm vụ đầu tiên

Sau khi chọn tộc, hướng dẫn trước đây yêu cầu người mới tự tra hồ sơ. Xác nhận giới tính chỉ báo đã lưu. Người vừa tạo nhân vật có thể bỏ qua thông tin sân tập.

| Mốc xác nhận | Thông báo và hành động |
|---|---|
| Lần đầu lưu giới tính, chưa có lớp | Nếu có quyền hồ sơ và Core đã có hướng dẫn, hiển thị bước tập hiện tại và nút **Xem hồ sơ**. Ở Nexus với cổng hướng dẫn đang mở, chỉ rõ cổng tại (-36, 100, 50). |
| Hoàn thành hướng dẫn và đã xác nhận trên hồ sơ | Nút **Chọn lớp** mở `/ashen class` khi chưa có lớp và có quyền. |
| Chọn lớp thành công | Tại Nexus, **Tìm cổng** gọi `/ashen tower 1`. Tại một trong bảy tầng, **Xem nhiệm vụ** gọi `/ashen quest`. |

Các nút dùng lệnh cố định. Chỉ vùng nút có thể nhấp. Lệnh kiểm lại điều kiện hiện hành. Không tự chọn lớp, dịch chuyển, chuyển thưởng, đổi tuyến hay sửa dữ liệu. Không lặp bước huấn luyện khi người chơi đổi giới tính. Tách thông báo khỏi R4 và trạng thái tải pack.

## Kiểm chứng

- [Kiểm thử](../../src/test/java/com/ashenrealms/rpg/listeners/JourneyNoticeTest.java) · Đối chiếu từng lệnh, quyền, trạng thái giới tính, lớp, UUID, đời nhân vật, phiên và thế giới. [78/78 tập trung và 2.127/2.127 hồi quy](journey109-offline.json), không bỏ qua. Đối chiếu 743 đầu vào của bản dựng và bytecode bốn lớp chính đã đổi.
- [Công cụ kiểm gói](../../tools/m6/summit109.py) giữ nguyên 747 tệp từ [Summit107](SUMMIT107.md), thay riêng AshenRPG.jar. ZIP chỉ lưu trên máy QA.
- [Paper 1.21.4-232](journey109-paper.json) · Cả hai lượt có 10 plugin, 9/9 UID thế giới khớp, SQLite V4 toàn vẹn, 0 người và thoát mã 0. Mỗi lượt còn 15 cảnh báo mốc bản đồ khi khởi động và lỗi lấy khóa Yggdrasil trong môi trường offline.
- Đăng nhập, thao tác nhấp trong game và trình tự giao diện với người chơi thật vẫn NOT_RUN. RELEASE HOLD.
