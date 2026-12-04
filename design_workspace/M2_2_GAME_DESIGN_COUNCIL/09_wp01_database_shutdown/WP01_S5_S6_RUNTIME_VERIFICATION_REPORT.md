# WP01-S5 & WP01-S6 — Kết quả kiểm chứng release

Ngày 02/12/2026 (UTC+7). Ứng viên AshenRPG 1.0.0-SNAPSHOT, Paper 1.21.4 build 232 (`12d8fe0`), Java 21.0.13.1.

| Cổng | Kết quả | Phạm vi đã kiểm chứng |
|---|---|---|
| WP01-S5 | **PASS** | Clean build, toàn bộ 218 test, đóng gói JAR |
| WP01-S6 | **PASS — headless** | Hai lượt boot và stop trên cùng DB, console offline, mở lại SQLite sau mỗi lượt |
| WP02-QA-03 | **PARTIAL** | Unit PASS. Dispatch qua `BukkitScheduler.runTask` khi join còn `AWAITING LIVE PLAYER JOIN TEST` |
| WP02-QA-08 | **PARTIAL** | Unit worker PASS. Kiểm tra `player.isOnline()` trên main thread khi join còn `AWAITING LIVE PLAYER JOIN TEST` |

## S5 — Đóng gói và hồi quy

`mvn clean package` kết thúc với `BUILD SUCCESS`, exit code 0, trong 42,693 giây. Tổng từ 22 XML Surefire là **218 test, 218 PASS, 0 failures, 0 errors, 0 skipped**, khớp với 218 phần tử `testcase`. Trong đó có 121 baseline (110 M2.1 + 11 WP-02) và 97 WP-01 (S1 4, S2 14, S3 63, S4 16). Maven Shade ghi cảnh báo trùng `META-INF/MANIFEST.MF` khi đóng gói SQLite JDBC. [Log Maven](../../../.backups/pre_wp01_s6_runtime_20261202_234530/evidence/s5-maven.log) · [XML Surefire](../../../target/surefire-reports/)

| Artifact | SHA-256 trước S5 | SHA-256 sau S6 |
|---|---|---|
| `target/AshenRPG.jar` | `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` (M2.1) | `DC73C86CC72ADAF2062AB3F740991599A9EE33C654D80A9B5C639FA88C814BFB` (ứng viên mới) |
| `test_runtime_server/plugins/AshenRPG.jar` | `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` | `DC73C86CC72ADAF2062AB3F740991599A9EE33C654D80A9B5C639FA88C814BFB` |
| `server/plugins/AshenRPG.jar` (live) | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `796D227612C2B52CD464F25B75A98EAD2F4318838DDE86973D9050C78C317F0C` | `796D227612C2B52CD464F25B75A98EAD2F4318838DDE86973D9050C78C317F0C` |

Trước khi copy JAR và khởi động Paper, đã sao lưu đủ 7 file trong thư mục dữ liệu AshenRPG, gồm DB, WAL, SHM và 4 file cấu hình. SHA-256 từng bản sao khớp nguồn. Sau S6, tập đường dẫn và hash của 88 file trong `src/` cùng `pom.xml` khớp manifest sau S4. Cả 14 đối tượng schema SQLite khớp bản sao trước S6. [Manifest backup](../../../.backups/pre_wp01_s6_runtime_20261202_234530/sha256.csv)

## S6 — Bằng chứng trên Paper

Hai JVM chạy nối tiếp trong `test_runtime_server/` với tham số `--port 25567` trên loopback. Cổng 25566 đang được phiên playtest khác sử dụng. Dưới đây là các dòng trích từ `test_runtime_server/logs/latest.log` của từng lượt, đã lưu riêng trước khi log xoay vòng.

### Lượt 1 — Khởi động, tra cứu offline và stop

Console nhận lần lượt `ashen admin info 40c73079-eb42-3445-9f3c-c31a5964a44a`, `ashen admin info Admin` và `stop`. Resolver của lệnh tra theo tên online hoặc tên đã cache. UUID thô trả thông báo không tìm thấy. Tên cache của cùng UUID trả đầy đủ hồ sơ, tài nguyên và chỉ số trên server thread. [Log lượt 1](../../../.backups/pre_wp01_s6_runtime_20261202_234530/evidence/boot1-latest.log)

```text
[23:46:38] [Server thread/INFO]: [AshenRPG]   Server  : 1.21.4-232-12d8fe0 (MC: 1.21.4)
[23:46:38] [Server thread/INFO]: [AshenRPG] SQLite database ready at C:\Users\Admin\Desktop\ASHEN_REALMS\test_runtime_server\plugins\AshenRPG\ashen_realms.db (schema v2).
[23:46:38] [Server thread/INFO]: [AshenRPG] AshenRPG v1.0.0-SNAPSHOT enabled successfully.
[23:46:38] [Server thread/INFO]: Done (10.207s)! For help, type "help"
[23:46:38] [Server thread/INFO]: [AshenRPG] Không tìm thấy người chơi: 40c73079-eb42-3445-9f3c-c31a5964a44a
[23:46:38] [Server thread/INFO]: === HỒ SƠ NHÂN VẬT: Admin ===
[23:46:38] [Server thread/INFO]: UUID: 40c73079-eb42-3445-9f3c-c31a5964a44a
[23:46:38] [Server thread/INFO]: Tài nguyên: HP 65/100 | MP 35/50 | STA 80/100 | Poise 35/50
[23:46:38] [Server thread/INFO]: Chỉ số cơ bản: STR 10 | INT 10 | VIT 10 | AGI 10 | DEX 10
[23:46:38] [Server thread/INFO]: Stopping server
[23:46:38] [Server thread/INFO]: [AshenRPG] AshenRPG v1.0.0-SNAPSHOT disabled cleanly. Resources released.
[23:46:39] [Server thread/INFO]: All I/O tasks to complete
```

### Lượt 2 — Restart cùng DB và stop

Lượt 2 mở lại DB schema v2, đạt `Done`, rồi nhận `stop`. Cả hai JVM thoát với exit code 0. [Log lượt 2](../../../.backups/pre_wp01_s6_runtime_20261202_234530/evidence/boot2-latest.log)

```text
[23:47:10] [Server thread/INFO]: [AshenRPG]   Server  : 1.21.4-232-12d8fe0 (MC: 1.21.4)
[23:47:10] [Server thread/INFO]: [AshenRPG] SQLite database ready at C:\Users\Admin\Desktop\ASHEN_REALMS\test_runtime_server\plugins\AshenRPG\ashen_realms.db (schema v2).
[23:47:10] [Server thread/INFO]: [AshenRPG] AshenRPG v1.0.0-SNAPSHOT enabled successfully.
[23:47:10] [Server thread/INFO]: Done (8.211s)! For help, type "help"
[23:47:11] [Server thread/INFO]: Stopping server
[23:47:11] [Server thread/INFO]: [AshenRPG] AshenRPG v1.0.0-SNAPSHOT disabled cleanly. Resources released.
[23:47:11] [Server thread/INFO]: All I/O tasks to complete
```

### Recovery, shutdown và ownership

- **Startup recovery.** Hai lượt đều đi từ SQLite ready đến enabled successfully. Theo thứ tự gọi trong `AshenRPG.onEnable()`, `CharacterManager.open` và `restoreShutdownSnapshots` phải hoàn tất trước khi đăng ký listener, command và timer. Log INFO xác nhận enable hoàn tất. Thứ tự từng lời gọi được đối chiếu từ mã. [AshenRPG.java](../../../src/main/java/com/ashenrealms/rpg/AshenRPG.java)
- **Compaction.** Sau lượt 1 có hai MAIN chỉ chứa header 41 B (ARCR/ARCL v2, generation 1) và sidecar ARSQ 19 B, sequence 0. Cả ba file giữ cùng SHA-256 qua lượt 2. Hai lần kiểm kê khi boot và sau stop đều không có file compaction hoặc quarantine. [Hash recovery sau lượt 1](../../../.backups/pre_wp01_s6_runtime_20261202_234530/evidence/after-stop1-recovery.csv)
- **Shutdown.** Cả hai log ghi `disabled cleanly. Resources released.` Điều kiện phát dòng này xác nhận worker đã dừng sạch, flush thành công và connection đã đóng. Đối chiếu đường gọi cho thấy `PluginShutdown.stop` hủy scheduler, drain worker, vào `FINAL_PERSISTENCE`, đóng SQLite rồi chuyển `TERMINATED`. Các transition dùng mức FINE nên không có dòng INFO riêng cho từng bước. [PluginShutdown.java](../../../src/main/java/com/ashenrealms/rpg/PluginShutdown.java) · [DatabaseManager.java](../../../src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java) · [ShutdownResult.java](../../../src/main/java/com/ashenrealms/rpg/database/ShutdownResult.java)
- **OS lock.** `ashen_realms.db.lock` hiện diện ở cả hai lần đạt `Done` và biến mất sau mỗi lần JVM thoát. Mở trực tiếp DB ở chế độ read-only sau từng lượt đều thành công và `PRAGMA quick_check` đều trả `ok`. Lượt 2 lấy lại ownership trên cùng đường dẫn.
- **Lỗi và player join.** Quét cả hai log (106 và 93 dòng) ghi nhận 0 ERROR/FATAL/SEVERE, 0 exception/stack trace, 0 `[DATA_RECOVERY_UNSAFE]` và 0 player join. Mỗi lượt có 4 dòng WARN của Paper về cấu hình offline mode. Việc xác nhận nhánh scheduler của QA-03 và QA-08 vẫn cần một Minecraft client join thật.
