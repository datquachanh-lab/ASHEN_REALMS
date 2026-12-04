# WP04-S5 · Báo cáo đóng gói WP-04

**03/12/2026 · WP04-S5 COMPLETE · 279/279 PASS**

Owner đã cấp quyền riêng cho một lần `mvn clean package`. Lần chạy duy nhất kết thúc với exit code **0**, Maven **BUILD SUCCESS**. Gói WP-04 (M2.2a – Combat Foundation) đã hoàn tất cổng hồi quy và tạo JAR ứng viên. [Log đầy đủ](../../../.backups/post_wp04_s5_20261203_060848/mvn_clean_package.log) · [Exit code](../../../.backups/post_wp04_s5_20261203_060848/build_exit_code.txt)

## 1. Môi trường thực thi

| Thuộc tính | Giá trị quan sát |
|---|---|
| Java | OpenJDK Temurin 21.0.13.1+2-LTS, 64-Bit Server VM |
| Maven | Apache Maven 3.10.2, commit 61b8bc355f4c4325463c22aa9afe4e7811a290f8 |
| Maven home | C:\Program Files\Apache\maven |
| Java home | C:\Program Files\Eclipse Adoptium\jdk-21.0.13.10002-hotspot |
| Hệ điều hành | Maven báo Windows 11, amd64. RuntimeInformation báo Microsoft Windows 10.0.26300 |
| Locale / encoding / timezone | en_US / UTF-8 / Asia/Saigon |
| Snapshot trước cổng | 03/12/2026, khoảng 06:08 +07:00 |
| Lệnh | `mvn clean package`, đúng 01 lần |
| Kết thúc | 2026-12-03T06:09:44+07:00 |
| Thời gian Maven | 43,664 s |

Bản ghi nguyên văn gồm `java -version`, `mvn -version`, hệ điều hành và timestamp được lưu cùng backup. [Environment snapshot](../../../.backups/post_wp04_s5_20261203_060848/environment.txt)

## 2. Surefire và diff định danh

| Nhóm | Test chạy | PASS | Failures | Errors | Skipped |
|---|---:|---:|---:|---:|---:|
| Baseline trước WP-04 (110 M2.1 + 11 WP-02 + 97 WP-01) | 218 | 218 | 0 | 0 | 0 |
| WP04-S1 | 13 | 13 | 0 | 0 | 0 |
| WP04-S2 | 15 | 15 | 0 | 0 | 0 |
| WP04-S3 | 16 | 16 | 0 | 0 | 0 |
| WP04-S4 | 17 | 17 | 0 | 0 | 0 |
| **Tổng** | **279** | **279** | **0** | **0** | **0** |

Đã chụp toàn bộ cặp `(classname, name)` trước clean. Sau đóng gói, đọc toàn bộ `TEST-*.xml`, kiểm tổng đếm và các node failure/error/skipped. So sánh tập định danh cho kết quả **0 thiếu, 0 thêm, 0 trùng**, do đó không có đổi tên hay thay thế test. Bản chụp JSON giữ đầy đủ định danh cho việc kiểm toán. [Trước cổng](../../../.backups/post_wp04_s5_20261203_060848/pre_gate_inventory.json) · [Sau cổng](../../../.backups/post_wp04_s5_20261203_060848/post_gate_verification.json)

## 3. JAR ứng viên

| Thuộc tính | Kết quả |
|---|---|
| Đường dẫn | `target/AshenRPG.jar` |
| SHA-256 trước clean | `DC73C86CC72ADAF2062AB3F740991599A9EE33C654D80A9B5C639FA88C814BFB` |
| SHA-256 sau package | `C1A360EAB7AEEB53D8030C48C971C50629128D7591FD4FBB7BB0572BFCFE850B` |
| Dung lượng | **14680009 bytes** |
| Tổng entry ZIP | 402 |
| Entry bắt buộc | **19/19 có mặt** |
| Kiểm tra ZIP CRC | Đạt cho toàn bộ entry |
| Resource | Có đầy đủ file từ src/main/resources. plugin.yml được Maven filtering thay project.name/project.version theo pom.xml. Các resource còn lại khớp nội dung nguồn. |

Danh sách entry trọng yếu đã kiểm tra trực tiếp trong JAR

- `plugin.yml`
- `config/stats.yml`
- `com/ashenrealms/rpg/stats/StatGrowth.class`
- `com/ashenrealms/rpg/stats/DamageCalculator.class`
- `com/ashenrealms/rpg/stats/StatConfig.class`
- `com/ashenrealms/rpg/combat/CombatClock.class`
- `com/ashenrealms/rpg/combat/ShieldManager.class`
- `com/ashenrealms/rpg/combat/PoiseManager.class`
- `com/ashenrealms/rpg/combat/CcDrTracker.class`
- `com/ashenrealms/rpg/combat/CombatHits.class`
- `com/ashenrealms/rpg/combat/CombatLife.class`
- `com/ashenrealms/rpg/combat/DeathClaims.class`
- `com/ashenrealms/rpg/character/SessionRegistry.class`
- `com/ashenrealms/rpg/character/XpProgression.class`
- `com/ashenrealms/rpg/character/XpResult.class`
- `com/ashenrealms/rpg/character/CharacterManager.class`
- `com/ashenrealms/rpg/listeners/CombatDamageListener.class`
- `com/ashenrealms/rpg/listeners/DodgeListener.class`
- `com/ashenrealms/rpg/listeners/DeathPenaltyListener.class`

Maven Shade ghi cảnh báo trùng `META-INF/MANIFEST.MF` giữa AshenRPG và sqlite-jdbc 3.49.1.0. Build vẫn thành công và kiểm tra entry/CRC/resource đều đạt. Những log SEVERE/exception do bộ test tiêm lỗi được giữ nguyên trong log đầy đủ. Kết quả test dựa trên XML Surefire và exit code. [Log đóng gói](../../../.backups/post_wp04_s5_20261203_060848/mvn_clean_package.log)

## 4. Toàn vẹn nguồn và artifact

137/137 file thuộc src/main/, src/test/ và pom.xml khớp từng byte với manifest S4 ở cả trước và sau cổng. Tập đường dẫn cũng khớp, không có thêm hoặc mất file. [Manifest S4](../../../.backups/post_wp04_s4_20261203_060024/sha256.csv)

| Artifact bảo vệ | SHA-256 trước và sau |
|---|---|
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` |

Quét production xác nhận `DatabaseManager.executeSync()` có đúng một khai báo package-private, 0 callsite. Số lời gọi `setQueryTimeout()` và `updateBatch()` bằng 0. Cả 45 file pure-Java thuộc database, recovery, combat và các domain XP/stat/damage được kiểm tra đều có 0 import Bukkit/Paper.

## 5. Mốc bàn giao và phạm vi kế tiếp

Backup chứa src/main/, src/test/, pom.xml, toàn bộ tài liệu WP-04, log và exit code build, môi trường, danh mục test trước/sau, bản chụp target/surefire-reports/ và target/AshenRPG.jar. Manifest liệt kê SHA-256 của mọi file trong backup, ngoại trừ chính manifest. Đã đọc lại manifest, kiểm tập đường dẫn và đối chiếu từng hash của bản gốc lẫn bản sao. [Manifest bàn giao](../../../.backups/post_wp04_s5_20261203_060848/sha256.csv)

**WP-04 đóng cổng packaging.** WP-03 tiếp nhận updateBatch, WP-05 tiếp nhận kit/skills/hotbar PDC, WP-06 tiếp nhận HUD, Normalized 20-Heart Vanilla Bridge và kiểm chứng Paper runtime nhiều người. Phần runtime nhiều người ở trạng thái **NOT EXECUTED**. BASE-08 Option B tiếp tục hiệu lực. Phiên S5 chưa deploy vào live hoặc test server, chưa boot Paper, chưa thao tác Git. [QA Rev 1.5](WP04_05_TEST_AND_QA_PLAN.md) · [Owner Register Rev 1.5](WP04_06_OWNER_DECISION_REGISTER.md)

