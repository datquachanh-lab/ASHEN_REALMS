# WP01-S4 — Nối recovery vào vòng đời plugin

**97/97 subcase WP-01 PASS.** Lượt nghiệm thu sau phán quyết Owner chạy `mvn -q test`, exit code **0**. XML Surefire có **218 test, 218 PASS, 0 failures, 0 errors, 0 skipped**. [Test Plan](WP01_DATABASE_SHUTDOWN_TEST_PLAN.md)

| Nhóm | Test chạy | PASS |
|---|---:|---:|
| M2.1 + WP-02 | 121 | 121 |
| WP01-S1 | 4 | 4 |
| WP01-S2 | 14 | 14 |
| WP01-S3 | 63 | 63 |
| WP01-S4 | 16 | 16 |

## Hành vi đã kiểm chứng

- `AshenRPG.onEnable()` khởi tạo SQLite, mở và xác minh ledger trước khi replay character log. Tài nguyên được khôi phục trước khi plugin đăng ký listener, command và timer. Nếu startup recovery lỗi, plugin ghi SEVERE và dừng trước khi cho người chơi dùng cache. Khi log character rỗng, S3 giữ file ban đầu 41 byte.
- `onDisable()` đi qua `PluginShutdown.stop`. Thứ tự là hủy task scheduler, chờ worker và gọi hai callback trong `FINAL_PERSISTENCE`. Resource flush thành công sẽ clear cache tài nguyên ngay cả khi character flush lỗi. T10 dùng timer mô phỏng cùng load/unload thật trên DB worker. T12 giữ worker bằng latch, kiểm tra số lần vào callback và gọi close, audit SQL bằng trigger, thử lại cả OS lock và quyền mở của manager thứ hai.
- `CharacterManager` chụp snapshot theo thứ tự UUID sau drain. Cùng bộ snapshot và timestamp được dùng cho từng lệnh `repository.update()` và cho file export khi gặp lỗi. Nếu C lỗi sau khi A/B đã commit, cache còn nguyên và cả A/B/C được xuất. Trigger audit sau restart xác nhận chỉ C được ghi lại. Nếu thời gian của C không đủ để chứng minh nên áp dụng, C được quarantine và bản ghi gốc được giữ.
- `ShutdownResult.recoveryExportSucceeded()` là true khi cần export sau lỗi flush và toàn bộ export cần thiết đã thành công. Flush sạch, worker còn sống hoặc có export thất bại đều cho cờ false. Khi export lỗi I/O, kết quả giữ riêng trạng thái đóng SQLite và log SEVERE liệt kê UUID chịu ảnh hưởng.
- `resource_recovery.log` vẫn là file append-only. Khi khởi động, reader kiểm tra giới hạn kích thước, dấu kết dòng và CRC32 dưới khóa JVM/OS. Các snapshot `SHUTDOWN_FAILURE` được nạp qua lệnh SQLite có điều kiện freshness ngay trong câu ghi. Dữ liệu bằng hoặc mới hơn và nhân vật được tạo lại sau snapshot được giữ nguyên.
- Trên NTFS, sau một lần replay có compaction, quy tắc R9-02 của S3 giữ backup và terminal state đến phiên sau. Nếu cần export mới vào chính log đang giữ ở phiên đó, S3 từ chối ghi; S4 báo export thất bại, giữ cache và ghi `[DATA_RECOVERY_UNSAFE]`.

## Phán quyết Owner cho T16-A và T17-B

`updated_at` là trường thứ 12 trong canonical payload v2. Hai giá trị 1000 và 2000 tạo ra payload khác byte. CRC32 của hai payload đó chỉ có thể bằng nhau khi xảy ra va chạm. Fixture nghiệm thu dùng payload giống hệt 12 trường và kiểm chứng trực tiếp bằng `assertArrayEquals`. T16-A dùng `updated_at=2000` ở cả hai phía. T17-B dùng `updated_at=1000` ở cả hai phía và `record_written_at_epoch_ms=1250` trong frame có CRC hợp lệ. Cả hai xác nhận 0 lần ghi đè vào bảng players, ledger có bản ghi và log được dọn. Các file mã nguồn, định dạng và test S3 khớp nguyên mốc backup S3.

## Ánh xạ Surefire

Đối chiếu inventory Mục 6 với tên lớp và phương thức trong XML cho kết quả 97 ID khác nhau ứng với 97 phương thức PASS khác nhau. 81 ánh xạ trước S4 được đọc từ báo cáo S2 và S3 rồi kiểm tra lại trong lượt chạy này. 16 ánh xạ S4 nằm dưới đây.

| Subcase | ClassName.methodName | Kết quả |
|---|---|---|
| T05-1 | `Wp01S4WiringTest.t05_1_bothFailuresPreserveState` | PASS |
| T09-1 | `Wp01S4WiringTest.t09_1_restartRestoresOnlyNewerResources` | PASS |
| T10-1 | `Wp01S4WiringTest.t10_1_cancelTimerBeforeDrain` | PASS |
| T11-1 | `Wp01S4WiringTest.t11_1_failedCharacterFlushReplayedBeforeLoad` | PASS |
| T12-1 | `Wp01S4WiringTest.t12_1_survivingWorkerIsSoleCloseOwner` | PASS |
| T16-A | `Wp01S4WiringTest.t16_a_identicalSnapshotAt2000` | PASS |
| T16-B | `Wp01S4WiringTest.t16_b_olderPayloadQuarantined` | PASS |
| T17-A | `Wp01S4WiringTest.t17_a_newerPayloadHeuristicallyApplied` | PASS |
| T17-B | `Wp01S4WiringTest.t17_b_distinctWriteTimeWithIdenticalPayloadAt1000` | PASS |
| T17-C | `Wp01S4WiringTest.t17_c_appliedLedgerHitNeverReadsPlayers` | PASS |
| T17-D | `Wp01S4WiringTest.t17_d_clockAnomalyBlocksReplay` | PASS |
| T31-A | `Wp01S4WiringTest.t31_a_resourcesClearedAndCharacterExported` | PASS |
| T31-B | `Wp01S4WiringTest.t31_b_resourcesClearedButCharacterExportFailed` | PASS |
| T36-A | `Wp01S4WiringTest.t36_a_partialRowsReplayOnlyC` | PASS |
| T36-B | `Wp01S4WiringTest.t36_b_ambiguousCRemainsForReview` | PASS |
| T36-C | `Wp01S4WiringTest.t36_c_partialRowsAndExportIoFailure` | PASS |

## Thay đổi production so với mốc sau S3

| Đường dẫn | Thay đổi | SHA-256 sau S4 |
|---|---|---|
| `src/main/java/com/ashenrealms/rpg/AshenRPG.java` | Lifecycle Bukkit và thứ tự recovery | `BF4122D24C7C77907977BE9D8D9F3B55905F6F330019DE86D88D8023B63660C3` |
| `src/main/java/com/ashenrealms/rpg/PluginShutdown.java` | Mới. Điều phối hủy scheduler và ghép kết quả của hai manager | `118DC48158B97FDFF38D9826F1595C528E36E69327055E72D61317D3D8569D65` |
| `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java` | Startup replay, per-row flush và export snapshot | `438E9B85382B417E011208A4F1E3EFA811D4A53FBD91BAE8DFD8DBB7648FA602` |
| `src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java` | Truyền kết quả flush qua cùng coordinator single-flight | `063BAC3C0E4F8D92484142B2C8B9085DD73AC0F16CF52D52F0F772325FB08361` |
| `src/main/java/com/ashenrealms/rpg/database/ResourceRepository.java` | Khôi phục tài nguyên bằng điều kiện timestamp trong SQLite | `94146D1993E19FF2F7F00AC12E83CFE81B70D5528FBEAB5C83179C7274AC0D0E` |
| `src/main/java/com/ashenrealms/rpg/database/ShutdownResult.java` | Thêm kết quả export và giữ constructor cũ | `034E618F083BA8980C821A8DE2251DA673C972F7C2F0A719516161A817589442` |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceManager.java` | Startup restore và kết quả export tài nguyên | `1E1764DB0D1BB99FB2AB273934BB0120503F9A34B101715B140D1F2CCD900920` |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceRecoveryLog.java` | Đọc log tài nguyên dưới khóa, kiểm tra CRC32 | `57F4214282AA06A9C0C0018372F64AFDB973B6748FC381372993D9C2CFE8FB92` |

Đã xác minh `DatabaseManager.executeSync()` vẫn package-private, 0 production callsites. Có 0 import Bukkit trong `database/` và `character/recovery/`, 0 lời gọi `setQueryTimeout()` và 0 `updateBatch()` trong production. `CharacterRepository.java` và phần Copy-on-Write của `setTutorialCompleted()` được đối chiếu với bản sao S3. Toàn bộ file test trước S4, YAML, schema migrations và `pom.xml` khớp SHA-256.

## Artifact được bảo vệ

| Đường dẫn | SHA-256 trước và sau, khớp M2.1 |
|---|---|
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| `target/AshenRPG.jar` | `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `796D227612C2B52CD464F25B75A98EAD2F4318838DDE86973D9050C78C317F0C` |

## Backup và cổng runtime

Mốc `.backups/post_wp01_s4_20261202_233822/` lưu toàn bộ src/main, src/test, pom.xml, thư mục tài liệu WP-01 và ba artifact trên. Manifest `sha256.csv` dùng đường dẫn tương đối. Từng file đã được đọc lại và so hash với nguồn.

Cổng còn lại duy nhất là **WP01-S5/S6**, chờ Owner duyệt build JAR, deploy vào môi trường thử và kiểm tra Paper 1.21.4 trên `test_runtime_server`. Cổng này bao gồm phần runtime của `WP02-QA-03` và `WP02-QA-08`. Lượt S4 kết thúc ở Maven test.
