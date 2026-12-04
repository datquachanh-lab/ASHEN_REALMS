# WP04_03 · Sổ rủi ro và biện pháp giảm thiểu

**ASHEN REALMS: THE ETERNAL TOWER · WP-04 / M2.2a – Combat Foundation**  
**Revision 1.0 · 03/12/2026 · PLAN & DESIGN ONLY**  

## 1. Rủi ro phải xử lý theo chặng

P0 là nguy cơ sai dữ liệu, gây chết/phạt sai hoặc vượt ranh giới persistence. P1 là sai cơ chế, hồi quy cấu hình hoặc tài nguyên không được thu hồi. Trạng thái ban đầu của toàn bảng là **OPEN – DESIGN**. Cột bằng chứng mô tả điều phải quan sát khi được phép thực thi. Các lựa chọn gameplay trong bảng là **PENDING_OWNER**. [Sổ ký](WP04_06_OWNER_DECISION_REGISTER.md)

| ID / mức | Điều kiện và hậu quả | Kiểm soát thiết kế / người xử lý | Bằng chứng để đóng |
|---|---|---|---|
| R01 · P1 | Xóa `config.yml: base-stats.*` trong khi ProgressionRuleConfig còn đọc. CRIT hoặc HP của player cấu hình riêng quay về fallback. | S1, stat/config: ghi precedence, giữ caller cũ hoặc migrate có kiểm tra, tách CRIT-only growth khỏi early return. | WP04-QA-01/02, chứng minh giá trị legacy và cấu hình mới đều đọc đúng. |
| R02 · P1 | Lv5 nhận B=10 theo final hoặc B=13 theo model. Shield Bash lấy STR hoặc DEF dẫn tới fixture trái ngược. | S1, combat: Owner ký oracle hoặc defer resolver sang WP-05. Nhận B/S đã resolve trong calculator. | WP04-QA-03/04, biên Lv4/5/8/9 khớp lựa chọn. |
| R03 · P1 | Shield phủ toàn bộ hit và hyper-armor cùng giảm 50% Poise. Nhân đôi ngoài ý muốn hoặc triệt tiêu Poise. | S2, defense: tách absorbed/remaining, dữ liệu nguồn và policy, kết thúc stagger theo epoch. | WP04-QA-09/10, cùng hit có expected riêng cho 25%/50% sau khi ký. |
| R04 · P0 | HP=3 bị đánh 9, `CharacterResources.consume` trả INSUFFICIENT_RESOURCE. Player sống sót hoặc bị phạt ngay cả khi ghi HP thất bại. | S4, resource/bridge: bão hòa trong một thao tác với dirty/version, chỉ route lethal khi before>0 và after=0. | WP04-QA-04/13, HP=0, đúng một transition, không notify lần hai. |
| R05 · P0 | RPG lethal, Paper death và relog HP=0 lặp lại cùng một khoản phạt. | S4, lifecycle: deathId + epoch, claim trước enqueue, chỉ rearm sau respawn. Khi commit chưa rõ, ngừng tự retry và đối soát. | WP04-QA-13/14, đếm write/XP sau hai event và một relog. |
| R06 · P0 | XP worker hoàn tất sau quit/reconnect. Bản copy cũ lọt vào phiên mới hoặc unload ghi đè XP đã commit. | S3, persistence: copy-on-write, serialize write/unload, compare-and-publish gắn epoch. | WP04-QA-12, latches ép cả hai thứ tự, reopen DB và so cache/row. |
| R07 · P1 | Dùng 8 tick cho i-frame ở 10 TPS sẽ cho 0,8 s. Đổi giờ hệ thống hoặc task chạy muộn kéo dài CD. | S1/S4, clock: LongSupplier → nanoTime, so hạn khi nhận hit, tick chỉ đánh thức. | WP04-QA-05/06/08, đồng hồ giả 399/400/401 ms ở 10 và 20 TPS. |
| R08 · P0 | EntityDamageEvent vừa trừ Vanilla health vừa trừ RPG HP, hoặc adapter nhận lại event mình tạo. | S4, Bukkit: một chủ sở hữu cho mỗi cause/world, tôn trọng cancellation, cờ nguồn và deathId dùng chung. | WP04-QA-08/13, đếm một lần apply cho hit, không phạt trên hit bị từ chối. |
| R09 · P1 | Map UUID, shield expiry, CC, grace hoặc deathLock còn sống qua quit. Tái dùng epoch khiến task cũ tác động lần join mới. | S2/S4, lifecycle: cleanup đúng token, không tái dùng epoch, chỉ giữ operation đang commit hoặc CD relog có hạn. | WP04-QA-06/10/12/14, kiểm kích thước registry sau khi future settle và CD hết hạn. |
| R10 · P0 | floor/round khiến XP=15 mất 1 hoặc 2. Mẫu Lv30/Lv49 lệch curve. XP long cộng tràn hoặc vô tình hạ level/floor. | S3, progression: dùng bảng/curve và rounding đã ký, tính có kiểm overflow, preserve field ngoài phạm vi. | WP04-QA-11/13, fixture XP thấp, cap, nhiều cấp, currentFloor trước/sau. |
| R11 · P0 | Listener stat trên DB worker chạm Bukkit hoặc giữ khóa khi gọi ResourceManager, tạo deadlock. | S3/S4, integration: caller-thread Option A, runTask và guard epoch/online, nhả lock trước external call, snapshot offline. | WP04-QA-12/14, callback worker, disconnect trước dispatch, không có Bukkit call từ worker. |
| R12 · P0 | Shutdown còn worker mà combat flush trên main thread, thay schema hoặc mở rộng executeSync để “cứu” dữ liệu. | S3/S5, tech lead: đi qua async manager và shutdown WP-01; giữ file format, per-row, package-private. | S5 kiểm đủ baseline theo định danh, XML 0 lỗi/skip và kiểm phạm vi thay đổi. |

## 2. Quy tắc xử lý

Khi fixture có hai kết quả trong tài liệu V2, ghi cả hai vào phiếu Owner, chưa tính test đó đạt. Khi có lỗi P0, giữ chặng mở, lưu đầu vào, epoch/deathId, số lần commit và kết quả before/after để tái kiểm tra bằng fixture tách biệt. Bản thiết kế không yêu cầu tiêm lỗi vào server đang chạy. [Khác biệt và nguồn gốc từng số](WP04_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md) · [Ma trận QA](WP04_05_TEST_AND_QA_PLAN.md)
