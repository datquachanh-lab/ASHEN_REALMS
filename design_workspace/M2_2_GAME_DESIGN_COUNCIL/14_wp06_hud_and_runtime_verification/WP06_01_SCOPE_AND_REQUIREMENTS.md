# WP06_01 · Phạm vi và yêu cầu

**ASHEN REALMS · M2.2c · Revision 1.0 · 03/12/2026 · Hồ sơ thiết kế**

**LOCKED** — các hợp đồng kế thừa và baseline WP05-S5 **590/590 PASS**. **PENDING_OWNER** — Q01–Q22 chưa ký. **DEFERRED** — WP-03, chức năng đầy đủ M3–M6, deploy live và Git theo BASE-08 B. Quy tắc JAR WP05-S5-EX-01 và ba hash mốc S5 nằm trong [sổ quyết định](WP06_06_OWNER_DECISION_REGISTER.md). [Kiểm toán nguồn và API hiện hành](WP06_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md)

## 1. Danh tính và đường bàn giao

WP02-D1 xác định **WP-06 = M2.2c – ActionBar HUD, Normalized 20-Heart Vanilla Bridge & Paper Runtime Verification**. Thứ tự phụ thuộc là WP-01 → WP-02 → WP-04 → WP-05 → WP-06. WP-03 là nhánh độc lập. WP04-S5 bàn giao combat/lifecycle đã kiểm tự động. WP05-S5 bàn giao 218 pre-WP04 + 61 WP04 + 311 WP05 = 590 định danh và 16/16 nhóm QA tự động. Cổng mới cần chứng minh điều người chơi thực sự thấy trên hai client.

## 2. Yêu cầu và nghiệm thu

| Yêu cầu | Kết quả cần bàn giao | Quyết định | Hai kịch bản nghiệm thu |
|---|---|---|---|
| WP06-FR-01 · View chỉ đọc | Chụp một Optional<ResourceSnapshot> dùng chung cho HUD và tim. Sau life.tick và bridge.advance, đọc shield/poise/CC, CD, Focus, passive và buff bằng view bất biến. Việc nhìn không expire shield, advance CD, xóa buff hay tạo mob. Có đường tháo ResourceChangeListener đối xứng, tương thích registerListener cũ. | Q14 | WP06-QA-01, WP06-QA-02 |
| WP06-FR-02 · Nội dung và nhịp HUD | Formatter thuần Java nhận HP/MaxHP, Shield, MP, STA, POISE. Policy đã ký chọn nhãn, ưu tiên Stagger/CC/tag/grace/i-frame, CD/Focus/stack/windup. So giá trị hiển thị trước khi dựng Component, gộp burst và giữ TTL hữu hạn theo G-13. | Q01–Q05 | WP06-QA-03, WP06-QA-04 |
| WP06-FR-03 · Toán tim và shield | Dùng double, thang 20 điểm = 10 tim đầy. HP dương có sàn; 45% shield tương ứng tối đa 9 điểm absorption với cùng MaxHP. Một snapshot sau CLAMP_CURRENT quyết định cả tử và mẫu. Thiếu dữ liệu hoặc đời không hợp lệ thì bỏ publish. | Q07, Q09 | WP06-QA-05, WP06-QA-06 |
| WP06-FR-04 · Publisher/bridge Paper | Một publisher ưu tiên/TTL; chỉ ghi trên main thread cho world/đời đã ready. Cô lập regain, resurrection và Gapple; hoàn trả phần hiển thị do bridge sở hữu. Nhánh aliveJoin HP=0 phải hoàn tất teleport/restore. DeathClaims/DeathPenaltyListener sở hữu lethal và XP, bridge ngưng ghi khi pending/dead. | Q06, Q08, Q10–Q13 | WP06-QA-07, WP06-QA-08 |
| WP06-FR-05 · Feedback và lifecycle | Theo lựa chọn đã ký, tách nhóm cooldown trên icon AMETHYST_SHARD, BossBar riêng cho target và VFX/SFX giới hạn ≤25 hạt nhỏ/≤40 hạt Ult. Đăng ký sau PaperSkills; tháo HUD, bar, trạng thái hiển thị lúc world/death/quit, đóng trước skills → combat → persistence. | Q15–Q17 | WP06-QA-09, WP06-QA-10 |
| WP06-FR-06 · Sandbox và headless | Sandbox Paper 1.21.4 độc lập, port loopback riêng, fixture world/safe/duel rõ ràng. Boot, recovery, console, stop và restart; kiểm 10 nhóm Final 10 §3, đo send/player/s, idle allocations và độ trễ. DB mẫu của Owner được bảo vệ. | Q18, Q20, Q21 | WP06-QA-11, WP06-QA-12 |
| WP06-FR-07 · Nghiệm thu client thật | Hai client chạy đủ bốn nhóm: inventory/PDC 36 ô; Dodge/blink/LOS/mob ±max_poise; Vanilla/death/relog/hiển thị; Nexus/Floor 1, PvE/duel và sáu solo fallback. Hồ sơ ghép định danh phiên/đời, log và hình ảnh hai phía. | Q19, Q22 | WP06-QA-13, WP06-QA-14 |

## 3. Ranh giới

| Phạm vi | Hợp đồng |
|---|---|
| WP-01/02/04/05 · LOCKED | Giữ persistence/recovery, threading, lifecycle, cân bằng và cast/settlement đã ký. View đọc và handle tháo listener của S1 chỉ bổ sung giao diện khi đã có quyền triển khai. |
| WP-03 · DEFERRED | updateBatch; WP-06 không thêm SQL để render. |
| M3 · DEFERRED | RPGItem, trang bị và độ bền thật. |
| M4 · DEFERRED | AI/encounter và UI boss toàn diện. Q16 chỉ xét target đang được theo dõi. |
| M5 · DEFERRED | Kiến trúc tầng và Sanctuary thật; sandbox chỉ cần fixture. |
| M6 · DEFERRED | PartyService thật; dùng fallback solo đã ký để kiểm phân biệt self/stranger. |
| Vận hành · DEFERRED | Deploy live và Git theo BASE-08 B. Quyền sandbox, đóng gói và deploy là các quyền riêng. |

Thiết kế chỉ trở thành mục tiêu triển khai khi đạt điều kiện vào tương ứng ở [lộ trình](WP06_04_IMPLEMENTATION_PLAN.md). Các ngưỡng, layout và ngoại lệ khác Final 02/05 cần ghi lựa chọn tại WP06_06.
