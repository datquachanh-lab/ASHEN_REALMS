# WP05-S4 · Báo cáo triển khai và kiểm chứng

**03/12/2026 · M2.2b – Skill System & Kits · COMPLETE trong phạm vi tự động.**

Maven trả mã 0 cho `mvn -q test`. Surefire ghi 590 testcase phân biệt. Đối chiếu từng cặp `(classname, name)` với danh sách thu trước S4 khớp đủ 535 định danh. [Ma trận 16/16 QA và phương thức JUnit](WP05_05_TEST_AND_QA_PLAN.md) · [Sổ quyết định Rev 1.4](WP05_06_OWNER_DECISION_REGISTER.md)

## Hồi quy

| Nhóm | PASS |
|---|---:|
| Trước WP-04 | 218 |
| WP-04 | 61 |
| WP05-S1 | 15 |
| WP05-S2 | 206 |
| WP05-S3 | 35 |
| S4 · `PaperSkillLifecycleTest` | 8 |
| S4 · `PaperSkillPipelineTest` | 19 |
| S4 · `SkillHotbarAdapterTest` | 28 |
| **Tổng** | **535 + 55 = 590** |

Failures **0**, errors **0**, skipped **0**. S4 dùng sự kiện Bukkit/Paper trên classpath, terrain và scene điều khiển được, nhân vật/mob mô phỏng, clock giả, cùng CombatSkillBridge, CombatLife và ResourceManager thật. Các ca kiểm tra quyền hủy Vanilla, chống tái nhập khi ghi HP mob, hình học, epoch/generation, cooldown và số lần thay đổi trạng thái đều chạy headless. Dispatch của server thật, va chạm world thật, giao diện inventory Minecraft và nhiều client thuộc kiểm chứng runtime sau này.

## Hành vi đã nối

| Thành phần | Hợp đồng |
|---|---|
| Hotbar và PDC | Lấy race, class, level từ nhân vật đang tải trên server. Catalog quyết định quyền theo slot. Index 0 dùng weapon/tutorial riêng, 1–6 dùng skill icon, 7–8 là utility. Kiểm kiểu PDC, UUID chủ sở hữu, skill, slot và mã phát hành cho đời hiện tại. |
| Sơ tán và bảo vệ đồ | Kiểm kê cả 7 slot, ưu tiên 9–35 rồi 7–8. Khi đầy, drop tại chân có owner. Giữ stack gốc nếu đích trả thất bại. Guard kiểm nguồn, cursor, đích, phím số/offhand, drag, hopper, craft/anvil/smith, bundle, armor stand, frame và drops khi chết. |
| F và click | DodgeListener sở hữu duy nhất swap tay. Event đã bị hủy được bỏ qua. F thử Dodge một lần ở slot hợp lệ, kiểm cả hai vật để bảo vệ swap. Double-Shift dùng lại cùng Dodge. Click tay chính được hợp nhất theo UUID, slot, loại input và tick. |
| Pipeline và mục tiêu | Adapter truy vấn lại world/epoch, generation, LOS, bounding box và policy tại impact. Ray, projectile, cone và vùng đặt sử dụng snapshot tọa độ/hướng. Skill-owned hit giữ ticket hủy Vanilla. Mob dùng HP/giáp entity, pool poise theo generation và giới hạn HP trước khi ghi về entity. |
| Shadow Step | World border, LOS, quét thể tích người chơi dọc đường, mặt sàn ở chunk đã tải, chênh cao tuyệt đối ≤1,50. Trong arena, provider phải xác nhận tọa độ đích. Một veto đủ để từ chối. Các ca 0,799/0,800 s dùng cùng mốc Dodge. |
| Tốc độ | MovementSpeedResolver hợp nhất race, aim, blink và strongest slow. Một transient modifier `ashenrpg:skill_movement` áp ở main thread, sàn 40%. Trở về hệ số 1 hoặc kết thúc đời sẽ tháo modifier theo key. |
| Vòng đời | Startup hoàn tất SQLite/recovery/restore trước khi validate catalog, gắn extension và đăng ký listener. Callback worker chuyển vào CombatMailbox, tra lại player trên main thread, so epoch, life generation và online. Đổi world/quit/death retire cast, effects và issuance. Death dùng claim WP-04 hiện có. Post-respawn cấp đời và đồng bộ hotbar. Disable đóng admission và dọn đăng ký trước PaperCombat và PluginShutdown. |

**Các giá trị adapter cần biết khi kiểm runtime.** Mob dùng `MAX_HEALTH` làm poise mặc định nếu chưa có PDC `ashenrpg:max_poise`, RES mặc định 0. Tutorial blade dùng STR và nhịp/tầm melee của `basic_vanguard` cho nhân vật chưa chọn class. CDR trang bị đầu vào là 0 vì bộ stat hiện hành chưa cấp giá trị này. Party provider hiện ở chế độ solo theo Q26. Việc gắn arena provider biết hình học vùng là điều kiện để Shadow Step hoạt động bên trong arena.

## Kiểm tra tĩnh và SHA-256

- Đọc và kiểm lại cả 188 dòng manifest S3. Cả 181/181 file ngoài 5 adapter/lifecycle và 2 tài liệu được phép sửa khớp từng byte, gồm 53/53 file test cũ, pom, YAML, persistence và domain đã đóng băng.
- Đã quét 64 file Java thuộc skills, combat, database và character/recovery. Số import Bukkit/Paper, Thread.sleep và System.currentTimeMillis đều bằng 0.
- DatabaseManager còn một khai báo executeSync package-private. Toàn production có 0 callsite, 0 setQueryTimeout và 0 updateBatch. Trạng thái kit tạm được giữ trong RAM. Mailbox có ca spy dùng luồng ashen-db-worker, callback cũ ghi vào đời mới 0 lần.

| Artifact | SHA-256 trước và sau |
|---|---|
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| `target/AshenRPG.jar` | `C1A360EAB7AEEB53D8030C48C971C50629128D7591FD4FBB7BB0572BFCFE850B` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` |

## File thay đổi

Đường dẫn tính từ gốc dự án.

| File | Thao tác | SHA-256 |
|---|---|---|
| `design_workspace/M2_2_GAME_DESIGN_COUNCIL/13_wp05_skill_system/WP05_05_TEST_AND_QA_PLAN.md` | Sửa | `B7656418597423ADE6A4EBF1C6D50B94496526FCE6C45E4DACEEB9388F4CB07A` |
| `design_workspace/M2_2_GAME_DESIGN_COUNCIL/13_wp05_skill_system/WP05_06_OWNER_DECISION_REGISTER.md` | Sửa | `B2BB14E7E39835F862457EF0AE7A10B019B1B7C788A85F5902E339C0C0EA618C` |
| `src/main/java/com/ashenrealms/rpg/AshenRPG.java` | Sửa | `05A2CCCD59B9E3AC0CCD6F0AF1747386430C48E36D43896F6B041AAA3B9E8BA9` |
| `src/main/java/com/ashenrealms/rpg/combat/MobEntityHealth.java` | Thêm | `211E12FA3438C000D50403DAB7B71C4F3711B779964C53E4049431EA9C35F637` |
| `src/main/java/com/ashenrealms/rpg/listeners/CombatDamageListener.java` | Sửa | `DC6459EEE56572AA65E2BFF5BEE15A68F5285A43731CB26553D165B354BCEF89` |
| `src/main/java/com/ashenrealms/rpg/listeners/DodgeListener.java` | Sửa | `0B4A701D3DD7BF10928FC0C26E2EB52950A4BF861F62C62D56AC8C543C667038` |
| `src/main/java/com/ashenrealms/rpg/listeners/PaperBlink.java` | Thêm | `134615E23645E72290ACAC5EE5CAC6DF7C857CA0069D130BB634380DC6C933C2` |
| `src/main/java/com/ashenrealms/rpg/listeners/PaperCastInput.java` | Thêm | `898E67DEE347D0F6F852E93BFBAF92C2665F4781E03772535CBE604AAC906FB4` |
| `src/main/java/com/ashenrealms/rpg/listeners/PaperCombat.java` | Sửa | `1F9C9B92E53209BEECC5A90CF6191B3DFAC2846B9A686377415B71F554E97972` |
| `src/main/java/com/ashenrealms/rpg/listeners/PaperHotbar.java` | Thêm | `6CA43216E3C80CEE620C97F19FE07C64DFCF9D6E43001E8AFD9295888CF634AF` |
| `src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java` | Thêm | `1774635AACB5CE112C44EC29B2F7A59FBC1F736B84B7B5727C272EFDD4207358` |
| `src/main/java/com/ashenrealms/rpg/listeners/PaperSkillScene.java` | Thêm | `47FEA6001FE1384F6AB3179EBBFFD674CDEA0E2924238E2865577684CFDF5396` |
| `src/main/java/com/ashenrealms/rpg/listeners/PlayerConnectionListener.java` | Sửa | `E968CFAD5608B5D42BB1E347713C9307B3CDA8176B091783E7AB7CAE986558E6` |
| `src/main/java/com/ashenrealms/rpg/listeners/SkillHotbar.java` | Thêm | `2EEF52538C81B0D6CFAD9A9D11ED66C693C8FB70C31BCC42168D0EE69B607A5E` |
| `src/main/java/com/ashenrealms/rpg/listeners/SkillInventoryListener.java` | Thêm | `6A94A774B752F1AECA0F1990A12428B6C930826F51C6A75DA555A529995FA5B1` |
| `src/main/java/com/ashenrealms/rpg/listeners/SkillLives.java` | Thêm | `D2FBCA01C6728338930D149CA0A1F29CC59EA31717FC8CA477662A4A565FBF20` |
| `src/test/java/com/ashenrealms/rpg/listeners/PaperSkillLifecycleTest.java` | Thêm | `22CA174EBE08AA6FD27502EF69A1E38B72C34222A2B5B678039751783BE5524B` |
| `src/test/java/com/ashenrealms/rpg/listeners/PaperSkillPipelineTest.java` | Thêm | `D504D63BA247CFCC7093ABCB670747508F3651F0CB46D425C224627645980590` |
| `src/test/java/com/ashenrealms/rpg/listeners/SkillHotbarAdapterTest.java` | Thêm | `8010A9BFB1608EAB99C1344F54CD3DC341FE0DED86945EE6523A7528D933A123` |
| `src/test/java/com/ashenrealms/rpg/skills/PaperBridgeHarness.java` | Thêm | `58423F8A9C41624B4FCF5C71C0429F57C29EFCC7B856629512CB2CD94AC84CDD` |

Báo cáo này là file mới. Hash của chính báo cáo nằm trong manifest backup để tránh tự tham chiếu.

## Mốc bàn giao

`.backups/post_wp05_s4_20261203_215405/sha256.csv` liệt kê 202 file của src/main, src/test, pom.xml và toàn bộ thư mục 13_wp05_skill_system. Kiểm tra lại manifest trên cả bản sao và workspace. WP05-S5 chờ Owner cấp quyền đóng gói riêng. BASE-08 B còn hiệu lực. Paper runtime, HUD và Normalized 20-Heart Bridge chưa thực hiện.
