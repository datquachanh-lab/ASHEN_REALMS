# Townwalk111 · Aetherion tại Eternal Nexus

**Phạm vi** · Logic trận và chứng nhận trên SQLite V4. Chưa bật trận trên Paper. RELEASE HOLD.

[Thiết kế](../../MASTER_BLUEPRINT.md) phân biệt Guardian tầng 7 với Aetherion cấp 50 tại world_eternal_nexus. [AetherionTrial](../../src/main/java/com/ashenrealms/rpg/world/valthera/AetherionTrial.java) nhận ảnh chụp đội hình và hệ số Guardian hiện có. ValtheraJournal kiểm tra cấp thực trong DB và đường qua cả bảy tầng khi vào và khi ghi. ValtheraLoot.atomicRaid dùng hàng rào generation cho một hoặc nhiều người trong cùng giao dịch.

## Quy tắc thử nghiệm

- Chia HP thành ba phần bằng nhau. Một lần đánh chỉ kết thúc tối đa một pha. Tick chuyển pha không nhận thêm sát thương. HP gốc do bên gọi cung cấp, 300 là giá trị của test.
- So khớp UUID thực thể, thế giới, phiên, đời sống, đời nhân vật và đội hình. Bên tích hợp cần lấy danh sách người đang sống trong đấu trường từ server, hủy trận khi đội hình thay đổi và chặn tác động từ người ngoài.
- Chỉ người đã gây sát thương hợp lệ được ghi nhận. Cần bổ sung đóng góp hỗ trợ trước khi mở cho đội có healer. Mỗi mùa giữ chiến thắng đầu tiên theo UUID và đời nhân vật. Không cấp vật phẩm, vàng hay phiếu bầu.
- Cách chia pha và điều kiện đóng góp còn cần kiểm định cân bằng.

## Đối chiếu

[AetherionTrialTest](../../src/test/java/com/ashenrealms/rpg/database/AetherionTrialTest.java) dùng SQLite tổng hợp, chạy tuyến bảy tầng cho một nhân vật, kiểm đòn vượt ngưỡng, ghi lặp, mở lại DB, tách mùa và loại phiên cũ. [Số liệu offline](aetherion111-offline.json). Chưa xác minh trận nhiều người thành công hoặc rollback giữa các thành viên.

## Trước khi mở trận

TowerSanctuary.safe hiện bảo vệ cả Eternal Nexus. Tách vùng chiến đấu, giữ an toàn cho cổng và bàn thờ. Gắn sự kiện chiến đấu thật, tín hiệu báo đòn, hồi phục khi hủy trận và xác minh trên Paper. Quyền hội đồng hiện hành và phiếu cũ giữ nguyên. Chưa đổi điều kiện mở kết cục.
