# Townwalk113 · Tích hợp chiến đấu Aetherion

**RELEASE HOLD** · [Offline](aetherion113-offline.json) đạt 94/94 tập trung và 2.135/2.135 hồi quy. [Paper](aetherion113-paper.json) xác minh đăng ký, địa hình và trạng thái chờ, chưa có lượt đánh trên client.

## Trận thử

Cờ `eternal-council.aetherion-raid` mặc định tắt. Bản sao Summit110b bật riêng cờ này, dùng Hội đồng và đủ 7 tầng. Tại Eternal Nexus, tới X 0 Y 100 Z −34. Người chơi đơn hoặc mỗi người trong tổ đội gõ `/ashen party aetherion` trong 30 giây. Lệnh yêu cầu toàn đội ở sân. Truy vấn SQLite có 200 tick để hoàn thành. Phiên, đời nhân vật, vị trí, cấp, đội hình và bảy ấn phải khớp. Hết 15 phút, chết, rời sân hoặc đổi đội sẽ hủy trận.

[AetherionRaid](../../src/main/java/com/ashenrealms/rpg/listeners/AetherionRaid.java) điều phối vòng đời, dùng Husk tạm không AI, chưa có mẫu mỹ thuật Boss riêng. Mức thử 96.000 HP cơ sở, sát thương 270, Poise 780, giáp 74, kháng 67, hệ số theo số người của Guardian. [Bốn đòn](AETHERION112.md) dùng cơ chế sát thương Core. Mỗi đòn đi qua MobCombatSink, giới hạn theo pha trước khi trả lượng HP thực trừ. Hiển thị máu Vanilla không ghi ngược HP vào trận. Mục tiêu được giới hạn theo đội đăng ký. Hỗ trợ thực tế cho người đã đánh Boss cũng được tính. Chưa thay đổi phiếu hoặc điều kiện kết cục.

## Bằng chứng và giới hạn

- [Bài thử SQLite và combat](../../src/test/java/com/ashenrealms/rpg/database/AetherionTrialTest.java) dùng 300 HP, ba đòn 9.999 chỉ trừ 100 mỗi pha. Kiểm người ngoài, đòn trùng tick, thay đổi HP ngoài Core, tái sử dụng UUID với spawn generation mới và ghi chiến thắng. Chưa thử đủ đội hoặc xác minh bonus hỗ trợ trên Paper.
- [Công cụ sandbox](../../tools/m6/raid113.py) kiểm hash gốc trước giải nén và chạy [probe](../../tools/m6/Raid113Probe.java) trên Paper 1.21.4-232. Có đúng một listener cho hai loại sự kiện, nền và khoảng trống 709 cột đúng, không có Boss chờ. Không đăng nhập. SQLite V4 kiểm toàn vẹn đạt, không có nhân vật. Dừng sạch mã 0. Sandbox không lấy được khóa công khai Yggdrasil, chưa kiểm xác thực online.
- Còn cần kiểm hành vi ở ranh giới vùng an toàn, sát thương thực, triệu hồi và thu hồi thực thể, người ngoài, đổi đội, hỗ trợ, đến hạn, chiến thắng và đọc lại sau restart. Không suy ra các kết quả này từ đăng ký listener.
