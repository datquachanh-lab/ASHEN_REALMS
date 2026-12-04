# WP05_04 · Lộ trình triển khai và cổng bàn giao

**ASHEN REALMS: THE ETERNAL TOWER · M2.2b Skill System & Kits · Revision 1.0 · 03/12/2026**

**LOCKED** áp dụng cho các hợp đồng kế thừa từ Blueprint, WP-01/02 và WP04_06 Rev 1.5. **PENDING_OWNER** áp dụng cho Q01..Q30. **DEFERRED** gồm WP-03, WP-06, M3, M6 và vận hành. Baseline của WP04-S5 là **279/279 PASS**. Hồ sơ WP-05 đang ở bước thiết kế.

## 1. Thứ tự và điều kiện vào

Chặng sau nhận báo cáo và bằng chứng exit của chặng trước. Q01..Q30 chỉ trở thành đầu vào triển khai khi Owner ghi quyết định ở [WP05_06](WP05_06_OWNER_DECISION_REGISTER.md). Tất cả hành động dưới đây là kế hoạch cho đợt được duyệt.

### WP05-S1 · Catalog, config, chi phí và cooldown — PLANNED / NOT EXECUTED

**Điều kiện vào:** mốc 279/279 của WP04-S5, ký S1 và Q01, Q02, Q03, Q04, Q05, Q16, Q17, Q30. Đối chiếu inventory 279 test trước khi thay cấu hình.

**Kiểm kê test đọc YAML.** Trong src/test chỉ thấy **StatFoundationTest.yamlConfigsLoadCleanlyAndFallbackSafelyOnInvalidValues** mở trực tiếp cả config/classes.yml và config/races.yml (dòng 142–165). Test đọc thêm stats.yml, kiểm STR=10, đúng hai modifier resource cho High Elf và `VANGUARD.isEmpty()` trên danh sách stat modifier. Assertion ở dòng 165 chắc chắn xung đột khi parser nạp đúng DEC-03. Phần fallback config hỏng cuối method vẫn có giá trị. RaceAndClassModifierTest dùng blueprintDefaults() với map class rỗng trong Java. Wp04StatConfigReaderTest.packagedCombatDefaultsMatchOwnerSignOff chỉ mở config/stats.yml. Các fixture StatManager dùng blueprintDefaults() trong AshenCommandTest, Milestone21IntegrationTest, ResourceFoundationTest, nhóm ResourcePersistence/PostPatch, PlayerConnectionListenerHardeningTest, StatManagerHardeningTest và Wp01S4WiringTest không trực tiếp đọc hai YAML này. [Test đóng gói](../../../src/test/java/com/ashenrealms/rpg/StatFoundationTest.java) · [Test mặc định](../../../src/test/java/com/ashenrealms/rpg/RaceAndClassModifierTest.java) · [Reader WP-04](../../../src/test/java/com/ashenrealms/rpg/stats/Wp04StatConfigReaderTest.java)

1. Ghi nhận với Owner xung đột tại dòng 165. Khi được phép điều chỉnh harness, giữ nguyên method ID, thay duy nhất kỳ vọng lỗi thời bằng giá trị DEC-03 cụ thể, giữ kiểm tra race/STR/fallback. Nếu chưa có phân xử tương thích thì để R01 mở và chưa kết luận 279 PASS.
2. Dựng schema/loader của skills.yml theo Q01, validator, 31 ID; điền classes.yml đúng DEC-03, giữ Human theo BASE-03 A, sửa comment Umbrakin. Không thay đổi semantics của blueprintDefaults() để làm test đi qua.
3. Thực hiện quote pre-racial #34, tier/cadence, short/long CD, ICD, GCD, Focus. Cố định fixture đã ký theo phase/level, đặc biệt tie-round và Lv45/46.
4. **Exit:** WP05-QA-01..04 đạt phần S1, 31 ID hợp lệ và fixture lỗi bị từ chối, R01 có bằng chứng alignment, đủ 279 ID baseline PASS. Ghi phần adapter QA-04 còn chờ S4.

### WP05-S2 · Cast, bộ kỹ năng và hành vi solo — PLANNED / NOT EXECUTED

**Điều kiện vào:** S1 đạt, ký S2 và Q06, Q07, Q08, Q09, Q10, Q11, Q12, Q13, Q14, Q15, Q18, Q21, Q22, Q24, Q25, Q26, Q27.

1. Viết CastArbiter/SkillExecutor và kiểm race giữa Dodge, Stagger, commit, quit qua fake clock/port. Tách windup khỏi cast lock của Dodge.
2. Triển khai domain 4 basic + 20 class + 7 racial, 4 passives, 7 race modifier hook và 6 fallback; bảng hành vi và phase gắn đúng catalog/decision version. Bổ sung registry cho DoT, ground zone, projectile, trap, mark và buff.
3. **Exit:** WP05-QA-05..10 đạt phần domain; 0 Bukkit/Paper import; baseline 279/279. Hành vi phụ thuộc world/lastDodge dùng fake port; các nhánh cần Q19/Q20/Q29 chờ S3 để chốt adapter/geometry và S4 để nối listener.

### WP05-S3 · PvE mob/boss và seam WP-04 — PLANNED / NOT EXECUTED

**Điều kiện vào:** S2 đạt, ký S3 và Q19, Q20, Q29. Hướng event/observer, modifier, CC thừa kế Q24/Q25/Q27 đã ký ở S2.

1. Thêm CombatTarget và sink mob/boss, gắn entity generation với world. Phân biệt direct, flight/impact, ground, DoT và routing vanilla.
2. Mở rộng seam player hiện hữu với typed hit/shield/parry/stagger; compose extensions giữ caller cũ. Truyền mốc Dodge thành công hoặc deadline tương đương cho Shadow Step theo Q29.
3. **Exit:** WP05-QA-11..12 đạt với port Java, 279/279 baseline PASS. Chứng minh hit không trùng, Poise/CC đúng loại, grant/crit proc đúng một lần; legacy provider còn nhận durability/duel.

### WP05-S4 · Hotbar, dispatcher F và adapter Paper — PLANNED / NOT EXECUTED

**Điều kiện vào:** S3 đạt, ký S4 và Q23, Q28.

1. Adapter inventory xử lý 1–7, giữ utility 8–9, tutorial blade, sơ tán/full bag, death drops; bàn giao F cho đúng một dispatcher cùng DodgeListener.
2. Nối input dedup một tick, raycast/projectile/AoE, commit mob sink, tổng hợp tốc chạy trên main thread; thêm lifecycle/CombatMailbox, epoch và life generation tại join/quit/death/respawn/disable.
3. **Exit:** WP05-QA-13..16 đạt qua adapter tests, kiểm lại phần tích hợp QA-04/06/08/10/12. Mọi oracle WP-05 có test ID và kết quả; đủ 279/279 baseline, không còn gate code mở. Lưu inventory dự kiến gồm 279 + N. Kiểm thử Paper nhiều client chuyển WP-06.

### WP05-S5 · Hồi quy toàn bộ và đóng gói — PLANNED / NOT EXECUTED

**Điều kiện vào:** S4 đạt, Owner cấp quyền **riêng cho một lần đóng gói**, có inventory baseline và N ID mới cùng hồ sơ thay đổi assertion đã duyệt. Lưu mốc pre-gate, ghi hash ba artifact và bản JAR WP04 trước clean trong phạm vi quyền S5.

1. Chạy đúng **01 lần** `mvn clean package` ở chặng được cấp phép. Giữ exit code và log. Đọc XML Surefire theo từng (classname, name), xác nhận **279/279 + N/N PASS**, 0 failure/error/skipped. N lấy từ inventory thực thi, không suy ra từ 16 kịch bản.
2. Kiểm JAR ứng viên có descriptor, config và classes đúng version, gồm skills.yml theo Q01, không lẫn test classes. Ghi kích thước và SHA-256 mới của target/AshenRPG.jar. Hash target là baseline đầu vào đến khi S5 được phép thay thế; live JAR và DB test bắt buộc khớp trước/sau từng byte theo SHA.
3. **Exit:** Lưu báo cáo và backup `.backups/post_wp05_s5_<timestamp>/` cùng sha256.csv, inventory XML và JAR ứng viên. Nếu bất kỳ kiểm tra nào lệch, báo gate failed và giữ log; không tự chạy lần đóng gói thứ hai, deploy hay mở server.

## 2. Mốc SHA-256 dùng cho đối chiếu sau này

| Artifact | SHA-256 baseline WP04-S5 |
|---|---|
| server/plugins/AshenRPG.jar | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| target/AshenRPG.jar | `C1A360EAB7AEEB53D8030C48C971C50629128D7591FD4FBB7BB0572BFCFE850B` |
| test_runtime_server/plugins/AshenRPG/ashen_realms.db | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` |

Các giá trị trên trích từ [WP04-S5](../12_wp04_combat_foundation/WP04_S5_PACKAGING_REPORT.md). Phiên thiết kế không băm lại artifact.
