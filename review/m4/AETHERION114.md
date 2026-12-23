# Summit114 · Từ chiến thắng đến bốn kết cục

**RELEASE HOLD.** Khi `eternal-council.aetherion-raid` bật trong sandbox, người chơi cần hạ Aetherion trước khi bỏ phiếu mới. Cờ mặc định vẫn tắt. Không thay đổi kết cục đã xác lập, lá phiếu cũ, điều kiện chọn phe hay cấu trúc SQLite V4.

## Luồng người chơi

1. Hoàn tất bảy tầng và đạt cấp 50. Đến Eternal Nexus, tập hợp tại X 0 Y 100 Z −34. Mỗi người gõ `/ashen party aetherion`.
2. Gây sát thương hoặc hỗ trợ hiệu quả cho thành viên đã gây sát thương. Sau chiến thắng, xem quyền biểu quyết bằng `/ashen quest`.
3. Chọn một trong bốn bục ở Z −12. Dùng tay trống nhấp phải để xem, giữ Shift và nhấp phải cùng bục trong 10 giây để xác nhận. Mỗi tài khoản một phiếu mỗi mùa.

[ValtheraJournal](../../src/main/java/com/ashenrealms/rpg/world/valthera/ValtheraJournal.java) kiểm tra lại chứng nhận ngay trong giao dịch ghi phiếu theo UUID, đời nhân vật và mùa. Phiếu đã ghi hoặc mùa đã chốt vẫn đọc được mà không yêu cầu chứng nhận hồi tố. NPC và hướng dẫn dùng cùng kết quả. Việc tắt cờ sẽ khôi phục quy tắc cũ cho cả phiếu mới, nên không đổi cờ giữa mùa đang nhận phiếu.

## Kiểm chứng

- [Bài thử](../../src/test/java/com/ashenrealms/rpg/database/AetherionCouncilTest.java) sử dụng năm hồ sơ thử tự hoàn thành chuỗi bảy tầng trong cùng SQLite. Lỗi chủ động ở lần ghi chứng nhận thứ hai làm giao dịch rollback về 0. Trận mới được ghi hai lần, chỉ tạo hai chứng nhận cho người đánh và người hỗ trợ. Ba người không đóng góp không thể bỏ phiếu. Hai phiếu hợp lệ cùng chọn Tự Do Phàm Trần, kết quả giữ sau mở lại DB.
- Bốn mùa thử riêng kiểm tra từng kết cục với ngưỡng một phiếu. Kiểm thêm phiếu cũ, sai đời, đổi mùa và chọn phe. Bản đầu gọi nhầm phương thức kiểm tra giao diện nội bộ, đã chuyển bài thử sang API công khai. [Kết quả offline](aetherion114-offline.json) đạt 33/33 tập trung và 2.137/2.137 hồi quy.
- [Bộ kiểm tra Paper](../../tools/m6/summit114.py) dùng bản sao riêng, thay JAR và chỉ bật cờ trận. Không kèm plugin đo. Không đăng nhập, không có dữ liệu nhân vật thật. Đánh Boss, bỏ phiếu trên Paper, đăng nhập trực tuyến và kiểm tra giao diện bằng client còn NOT_RUN.
- [Kết quả Paper](aetherion114-paper.json) khởi động và restart với 10 plugin, khớp 9 mã thế giới, SQLite V4 toàn vẹn, cả hai lần thoát mã 0. Có 753/755 tệp giữ nguyên. Mỗi lượt xuất hiện 15 cảnh báo mốc bản đồ trước khi tải thế giới liên quan. Sandbox không lấy được khóa công khai Yggdrasil. Gói thử chỉ lưu cục bộ.
