# WP04-S4 · Bukkit listeners và combat bridge

**03/12/2026 · WP04-S4 COMPLETE · 279/279 PASS trên bộ test tự động**

Ba listener đã được nối vào vòng đời `AshenRPG`. ResourceManager thật xử lý HP/Poise, SQLite xử lý phạt XP và main thread sở hữu trạng thái chiến đấu. Cả 14 nhóm WP04-QA đạt trong phạm vi tự động. S5 chờ quyền đóng gói riêng. Kiểm chứng với nhiều client trên Paper thuộc WP-06. [Ma trận QA Rev 1.4](WP04_05_TEST_AND_QA_PLAN.md) · [Sổ Owner Rev 1.4](WP04_06_OWNER_DECISION_REGISTER.md)

## 1. Pipeline xử lý hit

| Bước | Hành vi tại S4 |
|---|---|
| 1. Quyền xử lý | Tôn trọng event đã hủy. Với mục tiêu player trong world RPG, adapter hủy damage Vanilla trước khi xử lý. Chặn pre-race, safe zone, NPC, invulnerable, friendly fire và PvP ngoài policy. World ngoài miền giữ event gốc. Bridge sở hữu các pool RPG của player. Mob chưa có pool RPG tiếp tục dùng đường xử lý của server. |
| 2. Grace và né | Grace kéo dài 3 s và chấm dứt khi tấn công. I-frame 400 ms chặn direct/projectile trước mọi thay đổi HP, Poise hay CC. Fall, Void, Drowning, Suffocation, Wipe, Bond và tick DoT cũ đi xuyên i-frame. |
| 3. Umbrakin | OWN-01 B dùng chi phí Dodge 22,5 STA. Người chơi khác tiêu 25 STA. |
| 4. Parry | Hook có thể nhận một direct hit và giảm phần damage còn xử lý xuống 25%. Kit cung cấp token/parry và Riposte ở WP-05. |
| 5. Bond | Nếu có người nhận hợp lệ, chia raw 75/25 trước mitigation. Nhánh chuyển hướng dùng armor của người nhận, bỏ qua parry, né, tái chia và Poise. |
| 6. DamageCalculator | Gọi calculator S1 với power và stat đã resolve. Fall dùng 3% MaxHP mỗi block vượt 3. Lava dùng 8% MaxHP mỗi giây với hook FIRE, Drowning dùng 5% MaxHP mỗi giây, Void gây lethal. Timer trễ bắt đầu chu kỳ kế từ thời điểm quan sát. |
| 7. Khiên | ShieldManager S2 trừ lớp theo hạn và FIFO rồi chuyển phần còn lại cho HP. |
| 8. HP | `applyLossUpToCurrent` trả before/applied/after/crossedZero. Tính loss và đánh version trong cùng khóa entry. Chỉ đánh dirty nếu applied dương. Callback chạy sau khi nhả khóa. Trạng thái thiếu entry trả UNAVAILABLE. Lời gọi STA/MP tiếp tục theo `consume` all-or-nothing. |
| 9. Poise/CC/tag | Lõi S2 tính Poise, dùng loss thực từ pool POISE để mở Stagger. Refill từ hạn đơn điệu khi tick hoặc khi có hit mới. CC dùng tracker S2, combat tag có hạn 6 s. |
| 10. Lethal | RPG lethal và Paper death đi qua cùng `DeathClaims`. Adapter đưa player về death screen qua `setHealth(0)` một lần sau claim. Cờ routing ngăn xử lý lại event đồng bộ. |

## 2. Dodge, tử trận và vòng đời

- Phím F ở slot 0–6 và hai lần nhấn Shift trong 300 ms dùng chung CD. `CombatLife` kiểm epoch, Stagger, immobilize, cast lock và death pending. Sau khi trừ STA thành công mới cấp i-frame, cast lock và CD. Vector ngang dài 1,10 lấy theo yaw, giữ fallDistance. Hop +0,15 Y chỉ khi grounded hoặc trong 100 ms sau grounded.
- Mỗi life có một claim gồm UUID, epoch và deathId. XP commit qua API S3. Hai lethal liên tiếp, tín hiệu death của Paper và khôi phục khi join lúc HP bằng 0 được kiểm tra cùng một kịch bản SQLite. Kết quả là XP 15 → 14, giữ nguyên level và floor. SQLite từ chối ghi hoặc báo kết quả cần đối soát đều phát warning. Claim đã nhận không tự retry. Nếu respawn sớm, chỉ mở life kế khi khoản XP cũ đã settle.
- Respawn và alive-join khôi phục đủ bốn pool, dọn shield/CC/Stagger/tag, cấp grace và gọi hook durability. Cổng Sanctuary đọc `sanctuary-spawns.floor_<N>` từ `combat.yml` nếu file đã tồn tại. Thiếu tọa độ hợp lệ hoặc world tầng dùng spawn của `world_nexus`. Nếu Nexus cũng thiếu, dùng spawn world mặc định và log WARNING. Cooldown đăng ký với thời lượng trên 15 s giữ theo UUID đến hạn rồi được dọn.
- Mặc định nhận bảy world tầng, `world_eternal_nexus` và safe zone `world_nexus` theo roadmap. World tùy chỉnh có thể khai báo qua danh sách `combat-worlds`. Khi dịch sát thương từ mob chưa có profile RPG, adapter dùng base damage của event làm đầu vào. Extension mặc định cho duel/parry/Bond/durability chờ hệ thống tương ứng cung cấp. [Danh mục world của dự án](../../../docs/DEVELOPMENT_ROADMAP.md)
- Worker chỉ đưa Runnable vào mailbox Java. Một task lặp của BukkitScheduler chạy trên main thread xử lý mailbox và timer. Observer stat xác minh cả snapshot và epoch trước khi đồng bộ resource max. Hành động cho player còn kiểm enabled, epoch và online khi thực thi. Quit dọn theo token. Đăng ký xảy ra sau SQLite/recovery/resource restore. Disable đóng admission, mailbox, observer, timer và listener trước `PluginShutdown.stop`.

## 3. Kết quả và bằng chứng

| Nhóm | Chạy | PASS | Failures | Errors | Skipped |
|---|---:|---:|---:|---:|---:|
| Baseline + S1 + S2 + S3 | 262 | 262 | 0 | 0 | 0 |
| S4 · Wp04CombatBridgeTest | 8 | 8 | 0 | 0 | 0 |
| S4 · Wp04CombatLifecycleTest | 6 | 6 | 0 | 0 | 0 |
| S4 · Wp04PaperAdapterTest | 3 | 3 | 0 | 0 | 0 |
| **Tổng** | **279** | **279** | **0** | **0** | **0** |

`mvn -q test` thoát mã 0. Đối chiếu XML Surefire trước/sau theo từng `(classname, name)` xác nhận đủ 262 định danh cũ và 17 định danh mới. Các ca dùng ResourceManager thật, fake nanos, adapter điều khiển được, fixture Bukkit Location/Configuration và SQLite tạm. Hai luồng cùng trừ 9 HP khi current=3 chỉ tạo một cạnh lethal. Test listener stat quan sát đúng thread `ashen-db-worker`, sau đó mới thực hiện kiểm tra online trên thread điều phối. Ca tắt admission giữa lúc chờ SQLite xác nhận lỗi cần đối soát vẫn được ghi nhận. Từng phương thức đã được ánh xạ tại [ma trận WP04-QA-01..14](WP04_05_TEST_AND_QA_PLAN.md).

**Kiểm tra tĩnh.** Trong production, `executeSync` có một khai báo package-private và 0 callsite, `setQueryTimeout` và `updateBatch` có 0 lời gọi. Đã quét 45 file ở database, recovery, combat và các lớp domain XP/stat/damage liên quan với kết quả 0 import Bukkit/Paper. S4 giữ nguyên 126/126 file khóa trong manifest S3, gồm toàn bộ 37 file test đã có, CharacterManager, YAML, schema và pom.xml. [Manifest S3](../../../.backups/post_wp04_s3_20261203_053326/sha256.csv)

| Artifact | SHA-256 trước và sau S4 |
|---|---|
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| `target/AshenRPG.jar` | `DC73C86CC72ADAF2062AB3F740991599A9EE33C654D80A9B5C639FA88C814BFB` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` |

## 4. File bàn giao

| Đường dẫn từ gốc dự án | Thay đổi | SHA-256 sau S4 |
|---|---|---|
| `src/main/java/com/ashenrealms/rpg/AshenRPG.java` | Sửa | `6C72A21A0ADD7B9ADC751985A892571AC501471C000D91ABA7A2D749A57F893B` |
| `src/main/java/com/ashenrealms/rpg/listeners/PlayerConnectionListener.java` | Sửa | `D1F650D6A76E2CC144F2ACEB313FB514C934629E5A594FECA515C4B6DC4269E0` |
| `src/main/java/com/ashenrealms/rpg/resources/CharacterResources.java` | Sửa | `26617B453FCA108B3078D87CBD3186FC2B0BE9565C82D30379A8EA3973EA0362` |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceManager.java` | Sửa | `F04B09C1B60380636F5FDC8CEE596125713B22D79DF300A944F6302997672490` |
| `src/main/java/com/ashenrealms/rpg/stats/StatManager.java` | Sửa | `D609864479AA86BD0878898105EE5CC452AB4A7ECCE700014FC76851953C256F` |
| `src/main/java/com/ashenrealms/rpg/combat/CombatHits.java` | Thêm | `CFFBDABD615B42EFDD2A281C059BE56A5619B1330F87F2BE904A7B5A6D21EE1C` |
| `src/main/java/com/ashenrealms/rpg/combat/CombatLife.java` | Thêm | `5AAD6C95CE7E09AEA4CB8F20C91781FF39E7193634D3601DFB47047210757387` |
| `src/main/java/com/ashenrealms/rpg/combat/CombatMailbox.java` | Thêm | `87B0323AA90583BE812F89325F1E2326FE584FC4CAAF77730C56A3F266A046CE` |
| `src/main/java/com/ashenrealms/rpg/combat/CombatStatListener.java` | Thêm | `309E021FB111330BA6C5B19C43DD827C3825F1480FCC2BEA5127B833AA65E132` |
| `src/main/java/com/ashenrealms/rpg/combat/DeathClaims.java` | Thêm | `43D0083997DB9955BA3EA4438D61C7FF845926C185B9B4339B772E5DFB5CB954` |
| `src/main/java/com/ashenrealms/rpg/combat/DodgeMovement.java` | Thêm | `AA91C738AC76FE3F3E1FA9F04E076CEE7FDE99E8F049CC9B6264D14934AB6E42` |
| `src/main/java/com/ashenrealms/rpg/combat/SanctuaryResolver.java` | Thêm | `A3047EABC9C780E031FD0B2FAB17F1FA1CC6F8FC96B22C4D53620904CDD22DA9` |
| `src/main/java/com/ashenrealms/rpg/listeners/CombatDamageListener.java` | Thêm | `AFABF7600934A270AAD4451FDAE0F61518CB0A61BB91D42FD70CE5CB3A39D287` |
| `src/main/java/com/ashenrealms/rpg/listeners/DeathPenaltyListener.java` | Thêm | `4F264D7D61A6C74AEC81F08054C521AB22ED6E8D18BA11A0D5245CD8B5706E9E` |
| `src/main/java/com/ashenrealms/rpg/listeners/DodgeListener.java` | Thêm | `C73861DDF56AA041DC28BC64D987AEFA6FA34A1AB82FB9274AFE118CF58D205C` |
| `src/main/java/com/ashenrealms/rpg/listeners/PaperCombat.java` | Thêm | `853B9E02AFD6D4D73EF5707CB21B5FB21C97E81590938E91E41DDD2C77DE310D` |
| `src/test/java/com/ashenrealms/rpg/character/Wp04CombatLifecycleTest.java` | Thêm | `4201980CC4C94652DC9A520FAB9DF1552422C2CE0DC6CCC137A77A9943BB9257` |
| `src/test/java/com/ashenrealms/rpg/combat/Wp04CombatBridgeTest.java` | Thêm | `F0212125BAC1411A2D0106E8316BBC7A74696BF02B291CEF023FB9E06BAAED67` |
| `src/test/java/com/ashenrealms/rpg/listeners/Wp04PaperAdapterTest.java` | Thêm | `54FF6CE0BDD88AAD7E92202D18F5280BEE28A3474A72BDB16CFE752998A4F311` |
| `design_workspace/M2_2_GAME_DESIGN_COUNCIL/12_wp04_combat_foundation/WP04_05_TEST_AND_QA_PLAN.md` | Sửa | `B0E985FBB96DE5DAAC8F6782984DD1DFDA53F8E96A60821E53A84CC9FC63012C` |
| `design_workspace/M2_2_GAME_DESIGN_COUNCIL/12_wp04_combat_foundation/WP04_06_OWNER_DECISION_REGISTER.md` | Sửa | `CFE7F6A5E3BFE8EED54B57E06E4EF527632460FABB9447128CD4828DED141A66` |

Báo cáo này là file mới. SHA-256 của chính báo cáo nằm trong manifest để có thể đối chiếu độc lập. Mốc backup gồm `src/main/`, `src/test/`, `pom.xml` và toàn bộ thư mục tài liệu WP-04. [Manifest sau S4](../../../.backups/post_wp04_s4_20261203_060024/sha256.csv)
