# WP06_03 · Sổ rủi ro và điều kiện đóng

**ASHEN REALMS · M2.2c · Revision 1.0 · 03/12/2026 · Hồ sơ thiết kế**

**LOCKED** — các hợp đồng kế thừa và baseline WP05-S5 **590/590 PASS**. **PENDING_OWNER** — Q01–Q22 chưa ký. **DEFERRED** — WP-03, chức năng đầy đủ M3–M6, deploy live và Git theo BASE-08 B. Quy tắc JAR WP05-S5-EX-01 và ba hash mốc S5 nằm trong [sổ quyết định](WP06_06_OWNER_DECISION_REGISTER.md). [Kiểm toán nguồn và API hiện hành](WP06_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md)

## 1. Sổ rủi ro trước triển khai

P0 ảnh hưởng dữ liệu, quyền sở hữu gameplay hoặc tính hợp lệ của cổng. P1 ảnh hưởng hiển thị, hiệu năng hay tương thích. Tất cả đang **OPEN**. Mỗi dòng chỉ đóng khi có oracle và bằng chứng tại [QA plan](WP06_05_TEST_AND_QA_PLAN.md).

| ID | Mức | Tình huống và tác động | Kiểm soát / dấu hiệu đạt | QA đóng |
|---|---|---|---|---|
| WP06-R01 | P0 | HP dương rất nhỏ bị làm tròn về 0; snapshot cũ ghi dương ở DEATH_PENDING; aliveJoin HP=0 tranh với claim và trừ XP hai lần. | Double, sàn Q07; invalid → skip, gate bridgeReady sau restore, duy nhất death route ghi 0. Trace 2 hit cùng tick, disconnect ở death screen, 1 deathId và 1 penalty. | WP06-QA-05, WP06-QA-08, WP06-QA-14 |
| WP06-R02 | P0 | Food, potion/beacon, Totem, Gapple hoặc absorption tạo pool thứ hai / trừ hai lần. | Policy regain/resurrect theo world và Q10; ghi nhận một lần loss RPG, so raw HP, shield, tim vàng hai phía kể cả lúc break. | WP06-QA-06, WP06-QA-08, WP06-QA-14 |
| WP06-R03 | P0 | Getter expire shield, advance Focus, xóa buff, refill poise mob hoặc observer sống sau disable. | Peek thuần sau advance, không acquire state. Snapshot liên tiếp ở đúng deadline, so tất cả counters, pool, notice và số listener trước/sau detach. | WP06-QA-01, WP06-QA-02 |
| WP06-R04 | P0 | Callback worker chạm Bukkit hoặc đời cũ render sang đời mới. | Worker chỉ enqueue/dirty; capture SessionKey, generation, world; check lại trước write. Spy owner thread, 0 write stale sau reconnect, respawn hoặc close. | WP06-QA-02, WP06-QA-07, WP06-QA-10 |
| WP06-R05 | P0 | Sandbox ghi DB mẫu B83CB63A… qua working directory, đường dẫn config, junction hay hardlink. | Preflight canonical path/file ID, loại mọi alias, DB riêng; thử fixture alias phải từ chối trước boot. Đối chiếu hash bảo vệ trước/sau theo quyền S3. | WP06-QA-11 |
| WP06-R06 | P0 | “world” mặc định ngoài combat hoặc thiếu duel/arena provider làm âm tính giả. | Probe managed/unmanaged và duel/arena allow/veto, nêu danh tính provider. Thiếu nhánh dương thì giữ ca mở. | WP06-QA-11, WP06-QA-13, WP06-QA-14 |
| WP06-R07 | P1 | Dựng Component, gửi ActionBar, health, attribute/cooldown mỗi tick dù không đổi. | Dirty-check trước serialize, coalesce, TTL riêng. Đếm send/viewer/giây, ít nhất một khoảng idle và một burst, đối chiếu ngưỡng Q21. | WP06-QA-04, WP06-QA-07, WP06-QA-12 |
| WP06-R08 | P1 | Cooldown theo AMETHYST_SHARD tô nhầm tất cả icon. | Key riêng/skill nếu Q15 A; hai skill cùng material độc lập ở commit, cancel, respawn. Q15 B xác minh không áp overlay. | WP06-QA-09, WP06-QA-13 |
| WP06-R09 | P1 | HUD đè cảnh báo, tràn dòng hoặc glyph bị thiếu. | Priority/TTL, fallback font/nhãn Q02, key dựa trên nội dung hiển thị; ảnh hai client khi cảnh báo xuất hiện/hết hạn. | WP06-QA-03, WP06-QA-07, WP06-QA-14 |
| WP06-R10 | P1 | Rời miền hoặc disable còn MAX_HEALTH/scale, absorption, bar hoặc modifier. | Capture phần sở hữu; teardown idempotent, không xóa dữ liệu của writer khác; so ảnh trạng thái trước vào và sau thoát. | WP06-QA-07, WP06-QA-10 |
| WP06-R11 | P0 | Mở rộng sang boss/party/tầng thật hoặc thay SQLite, pure-Java/thread, hotbar/damage đã ký. | Rà diff/biên import, schema và 590 ID; gate design chặn chức năng DEFERRED; map từng kiểm tra tới FR. | WP06-QA-01, WP06-QA-09, WP06-QA-12 |
| WP06-R12 | P0 | Headless được ghi nhận như client thật hoặc class test lọt vào JAR theo wildcard. | Bốn nhóm hai client, verdict theo bằng chứng; S5 diff XML, CRC, class-origin và đúng ba ngoại lệ WP05-S5-EX-01, hash ảnh chụp/manifest. | WP06-QA-13, WP06-QA-14 và cổng S5 |

## 2. Khi oracle thất bại

Ngừng chặng tương ứng, giữ ID build/fixture, log và ảnh chụp để tái hiện. Dữ liệu thiếu do provider/client vắng ghi PARTIAL hoặc NOT EXECUTED. Nếu có lỗi quan sát được, ghi FAIL. Không suy PASS từ kết quả ở chặng trước. Quyền xử lý dữ liệu thật, deploy và thay đổi hợp đồng cũ vẫn thuộc Owner.
