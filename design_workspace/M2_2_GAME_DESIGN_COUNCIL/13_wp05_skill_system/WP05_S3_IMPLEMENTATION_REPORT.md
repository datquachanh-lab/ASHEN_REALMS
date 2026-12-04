# WP05-S3 · Tích hợp combat PvE và các cổng WP-04

**ASHEN REALMS · M2.2b · 03/12/2026 · S3 COMPLETE**

## Kết quả kiểm thử

`mvn -q test` kết thúc với exit code **0**. Đối chiếu từng cặp `(classname, name)` với 500 testcase đã ghi nhận trước khi sửa. Tổng XML khớp số node testcase. Các nhóm trong bảng không trùng nhau.

| Nhóm | Chạy | PASS | Failures | Errors | Skipped |
|---|---:|---:|---:|---:|---:|
| Baseline 218 + 61 + 15 + 206 | 500 | 500 | 0 | 0 | 0 |
| CombatSeamIntegrationTest | 13 | 13 | 0 | 0 | 0 |
| PvePhaseBridgeTest | 21 | 21 | 0 | 0 | 0 |
| SkillExtensionCompositionTest | 1 | 1 | 0 | 0 | 0 |
| **Tổng** | **535** | **535** | **0** | **0** | **0** |

## Hợp đồng đã nối

- **Đích đánh và quyền ghi.** Player được nhận diện bằng SessionKey và world. Mob/boss có entity UUID, world, generation và loại thật. Scene cung cấp snapshot geometry/policy. Domain lọc đích hợp lệ, sắp theo khoảng cách rồi UUID, sau đó executor áp giới hạn target của skill. Registry mob giữ HP, Poise, armor/RES, hard CC, root, slow và hạn stagger trong RAM. Mỗi lần spawn lại cùng UUID phải tăng generation. Despawn cũ không xóa đời mới.
- **Pha trễ.** Executor S2 giữ lịch hitscan, đạn bay 28/42 m/s, wave và DoT. Bridge chụp danh tính đích đã chọn và kiểm lại caster, đích, LOS, collision và policy tại impact. Burn giữ damage đã chụp. Registry kiểm generation ngay cả với mark và buff trên mob. Late tick bỏ nhịp lỡ. Mỗi cặp cast/phase/ordinal/target có một quyết định sở hữu. Entry typed của CombatHits và sink của executor dùng chung quyết định này. Adapter phải giữ ticket Ownership cùng sự kiện Vanilla tương ứng và dùng kết quả cancelVanilla khi xử lý sự kiện.
- **Pool và CC.** Player sử dụng ResourceManager, shield, PoiseManager và CcDrTracker thật. Mob/boss dùng phần xử lý trạng thái chung của WP-04 trên pool của từng đời entity. HARD_CC/ROOT dùng chung DR. Boss chuyển hard control thành Poise, có vulnerability 15% trong stagger 2 s. Mob stagger 1,5 s. Trần slow lần lượt 30% và 50%. Bash interrupt độc lập với stun DR. Bond nhận tối đa một lần redirect trước mitigation và không chuyển Poise.
- **Sự kiện sau commit.** CombatHits giữ entry Outcome cũ. HitReport mang identity, phase, element, crit, parry, lượng HP/Poise thực chi và kết quả ngắt cast. Bridge chụp token windup của victim trước hit và quyết toán đúng token. ShieldManager giữ Absorption cũ, cap 45% và thứ tự expiry/FIFO. Mỗi layer có số grant tăng dần. Notice mang số đó cùng ShieldGrantEvent có UUID tương quan của S2. Sweep phát EXPIRED ngay cả khi không có hit mới. Khi hit tiêu khiên, callback nhận trạng thái sau quyết toán HP/Poise.
- **Dodge và vòng đời.** CombatLife cập nhật lastDodgeNanos và phát callback sau Dodge thành công. Windup vẫn cho Dodge. Test dùng STA thật để kiểm refund, mini-CD, mốc khóa blink 0,799/0,800 s và trường hợp thiếu STA. Bridge hoàn phần reserve dư về đúng entry tài nguyên, tháo observer khi đóng.
- **Composition.** PaperCombat giữ setExtensions cho provider nền và thêm registerExtension với handle gỡ. Parry dừng ở consumer đầu tiên, bond chọn recipient hợp lệ đầu tiên. Duel/safe/arena hợp OR, fireElement gộp bonus và resistance. Durability đánh dấu deathId theo provider trước callback. Test trực tiếp cùng lớp Contributions mà PaperCombat sử dụng.

## Trạng thái cổng

| Cổng | Kết quả | Bằng chứng và phần tiếp theo |
|---|---|---|
| WP05-QA-11 | PASS | Cùng skill qua 3 loại đích, policy/cap, 4 nhóm phase, stale generation, CC và ownership qua Java. |
| WP05-QA-12 | PARTIAL | Java seam và composition đạt. Listener pipeline trên Paper chờ S4. |
| WP05-QA-06 / 08 | PARTIAL | Nguồn Dodge và observer hit/grant thật đã đạt trên Java. Geometry và cầu nối sự kiện Paper chờ S4. |
| WP05-QA-13..16 | NOT EXECUTED | Thuộc S4. |

Ánh xạ phương thức Surefire theo từng cổng nằm trong [kế hoạch QA Rev 1.3](WP05_05_TEST_AND_QA_PLAN.md). Kiểm thử dùng đồng hồ giả và scene Java điều khiển LOS, va chạm, policy. Lượt nghiệm thu này không chạy Paper hay đóng gói JAR.

## Toàn vẹn

Trước S3, toàn bộ 178 file khớp bản sao S2. Sau S3, **166/166 file đóng băng** vẫn khớp SHA-256, gồm toàn bộ 49 file test cũ, pom.xml, YAML, các lớp WP-01/WP-02 và các tài liệu đã đóng. 10 seam Java sửa để nối cổng cùng 2 tài liệu nâng revision được liệt kê bên dưới.

Quét 18 file Java sửa/thêm ngoài PaperCombat cho 0 import Bukkit/Paper, 0 Thread.sleep và 0 System.currentTimeMillis. PaperCombat.java vẫn có đúng 9 import Bukkit/Paper từ S2. DatabaseManager.executeSync vẫn là package-private, 0 production callsites, 0 setQueryTimeout và 0 updateBatch.

| Artifact | SHA-256 trước và sau |
|---|---|
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| `target/AshenRPG.jar` | `C1A360EAB7AEEB53D8030C48C971C50629128D7591FD4FBB7BB0572BFCFE850B` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` |

## Danh mục file và SHA-256 sau S3

| Loại | File từ gốc repository | SHA-256 |
|---|---|---|
| Sửa | `src/main/java/com/ashenrealms/rpg/combat/CcDrTracker.java` | `3601876BD93C4D9BE85101DC918E242E17A1E42FA6F538878AE077D2EB47F650` |
| Sửa | `src/main/java/com/ashenrealms/rpg/combat/CombatHits.java` | `9231054F94927F4B04B192C10D373549667C5652CD9E673E76F4EBF0321A0EEB` |
| Sửa | `src/main/java/com/ashenrealms/rpg/combat/CombatLife.java` | `82C5C2B33B3CCA350408C089B1E1ED6A85A5B498A231E638B7EF5EF5FACB6040` |
| Sửa | `src/main/java/com/ashenrealms/rpg/combat/PoiseManager.java` | `17C6FAD16CC137E6CDFF478CD5A9C2063950B50FCF9495B4BACB822C2054C6CA` |
| Sửa | `src/main/java/com/ashenrealms/rpg/combat/ShieldManager.java` | `8F6D8DFDD950D0D8887E00390FA2853290D9B34C31FF10759C450BEEBCD10DEF` |
| Sửa | `src/main/java/com/ashenrealms/rpg/listeners/PaperCombat.java` | `5F2C438169E526D9BAD7CD582A36E7E573FA1BB4D819A9F19EFE6EA5E9502C56` |
| Sửa | `src/main/java/com/ashenrealms/rpg/skills/ActiveEffectRegistry.java` | `54A1FFBE957037EA8D63E484B70342DBFEA7B37142BD10E63F95E60C9187B4BA` |
| Sửa | `src/main/java/com/ashenrealms/rpg/skills/CastArbiter.java` | `3FAE8D1BD15FFC45DB4F0AA8B326F4468909617B1C5F8CF0771DC61581EEE7F1` |
| Sửa | `src/main/java/com/ashenrealms/rpg/skills/SkillExecutor.java` | `067CB44CE87C79992624B727DA46FF56889888D02672D72B4A00315D474DAAA8` |
| Sửa | `src/main/java/com/ashenrealms/rpg/skills/SkillPorts.java` | `30292C8651D14C4AEA57118C29DB068E2D0C0F45326D55584B328516810C34BF` |
| Sửa | `design_workspace/M2_2_GAME_DESIGN_COUNCIL/13_wp05_skill_system/WP05_05_TEST_AND_QA_PLAN.md` | `9272B6124D4CCCC93D949266D089B6AB62324881A98543B445B360F949C7CC57` |
| Sửa | `design_workspace/M2_2_GAME_DESIGN_COUNCIL/13_wp05_skill_system/WP05_06_OWNER_DECISION_REGISTER.md` | `AA64E26875B1F0C755A43C3CF2AB554CF8338B1BAA0C32AFB09F4ACF3BD583E6` |
| Thêm | `src/main/java/com/ashenrealms/rpg/combat/CombatCandidate.java` | `A5EE060A35811A687992C8763BD5A51CC9660D35D64E4B56EE7749729B9813D7` |
| Thêm | `src/main/java/com/ashenrealms/rpg/combat/CombatTarget.java` | `1819DA97BF7309BBEDBCF6F51A34EED927DAAFBE3367F783BEA5B46C1CE5CAFD` |
| Thêm | `src/main/java/com/ashenrealms/rpg/combat/MobCombatSink.java` | `FBFA4B16E5AC4A915BC1285DBB9675BA5E83DE8FD9D804FBC5FAE203EF7D481C` |
| Thêm | `src/main/java/com/ashenrealms/rpg/combat/NonPlayerCombatRegistry.java` | `F6C6A939CC59906CF95B42C4B1FD08BA0F33937396F658A420689D1535205948` |
| Thêm | `src/main/java/com/ashenrealms/rpg/skills/CombatSkillBridge.java` | `A717CE715FBA176F3B597857F5D37A14E622206CBC3CE1F48FA552B3CD3A9463` |
| Thêm | `src/test/java/com/ashenrealms/rpg/listeners/SkillExtensionCompositionTest.java` | `87448B1BA5CCDE1DDBF75944367BA82E30BF6F998B12AF25E2ACBEB98467169F` |
| Thêm | `src/test/java/com/ashenrealms/rpg/skills/BridgeFixture.java` | `6823B864D541174F92F517665BFF0D385B06FA61C9A53704BCBE25EA61D35E0A` |
| Thêm | `src/test/java/com/ashenrealms/rpg/skills/CombatSeamIntegrationTest.java` | `69BF6CA358BDD78208AD47BB1173E6DF7693D2302D4268F959C3378FE1246F5A` |
| Thêm | `src/test/java/com/ashenrealms/rpg/skills/PvePhaseBridgeTest.java` | `E99E968C61CFE8CFDB90D2A660DB7752E0FAFBAFB99E733A08DC2AF48022F77D` |
| Thêm | `design_workspace/M2_2_GAME_DESIGN_COUNCIL/13_wp05_skill_system/WP05_S3_IMPLEMENTATION_REPORT.md` | Xem manifest để đối chiếu hash của chính báo cáo. |

## Mốc bàn giao

`.backups/post_wp05_s3_20261203_205819/sha256.csv` bao phủ src/main, src/test, pom.xml và toàn bộ thư mục 13_wp05_skill_system. WP05-S4 sẵn sàng cho lượt riêng. WP05-S5 chờ quyền đóng gói.
