# WP06_S3 · Báo cáo kiểm chứng Paper 1.21.4 Sandbox Cô Lập & Telemetry

**ASHEN REALMS: THE ETERNAL TOWER · Milestone 2.2c · WP06-S3 · 04/12/2026**

## 1. Provenance Staging JAR & Cấu trúc Sandbox Cô lập (`Q18 A`)

- **Staging JAR:** `.runtime_sandbox/staging_20261204_124439/AshenRPG-wp06-s3-staging.jar`
  - **SHA-256:** `0EEE735949AEF8D267C420B7FB749A60178787AF3187DC6011F6139DF4B286B1`
  - **Dung lượng:** `14,968,857` bytes
  - **Kiểm tra `WP05-S5-EX-01`:** `0` class trùng lặp ngoài 3 ngoại lệ đích danh `ResourceRecoveryLog$*ForTest.class`.
  - **`target/AshenRPG.jar`:** Khôi phục và xác minh khớp SHA-256 S5 (`567E3CEA231613D5E99B0D3E68A4D7DAFBDF60342A7782AE5B641FADDB1A6E2D`).
- **Sandbox vật lý:** `.runtime_sandbox/wp06_20261204_124541`
  - **Cổng mạng:** `127.0.0.1:25568` (`query.port=25569`, `enable-query=false`, `enable-rcon=false`, `online-mode=false`, `level-name=world_eternal_nexus`, `pvp=true`).
  - **Preflight chống alias (`WP06-R05`):** `0` reparse point (symlink/junction), `0` tệp DB/WAL/SHM/lock/remapped sao chép từ `test_runtime_server/`, đường dẫn chuẩn tách biệt hoàn toàn.
  - **Sandbox DB:** `plugins/AshenRPG/ashen_realms.db` (`SHA-256: 9C6FDAB087C3E73694EE16816A99167613886536B89255B25C9CDEB90BF0CBB8`).

## 2. Kết quả 2 vòng đời Headless Paper 1.21.4 (`Q20 A`, `WP06-QA-11`)

| Vòng | Kịch bản | Kết quả quan sát thực tế | Exit Code |
|---|---|---|---|
| Vòng 1 (`cycle1_boot_stop.log`, `284` dòng) | Cold boot → remapping `AshenRPG-wp06-s3-staging.jar` → SQLite Schema v1/v2 → `plugins` → `ashen admin info TestOfflineProbe` → `stop` | `AshenRPG v1.0.0-SNAPSHOT enabled successfully.` · `Không tìm thấy người chơi: TestOfflineProbe` · `disabled cleanly. Resources released.` (`0` exception) | **`0`** |
| Vòng 2 (`cycle2_restart_stop.log`, `256` dòng) | Clean restart trên cùng sandbox DB (`schema v2`) → `plugins` → `ashen admin info TestOfflineProbe` → `stop` | Mở lại `ashen_realms.db (schema v2)` không cảnh báo lock/recovery · `enabled successfully` · `disabled cleanly` · `JAVA_PROCS=0` | **`0`** |

## 3. Telemetry `Q21 A` (`SIMULATED`) & Đối chiếu 10 nhóm Final 10 §3 (`WP06-QA-12`)

- **Phạm vi đo (`SIMULATED` trên `PaperHudBridge` + `ActionBarPublisher` + `VanillaHealthBridge` với 2 player giả lập):**
  - **Pha Idle (`10 s`, `200` ticks):** `0.60 send/player/s` (`12` sends, `12` `Component` allocations — `0` allocation thừa khi key không đổi; ngưỡng `Q21 A`: `<= 1.0 send/player/s`).
  - **Pha Burst (`5 s`, `100` ticks, biến động mỗi tick):** `5.00 send/player/s` (`50` sends; ngưỡng `Q21 A`: `<= 5.0 send/player/s`), **p95 dirty-to-send latency = `0 ms`** (ngưỡng `<= 50 ms`).
  - Phần đo gói tin mạng thật qua Netty/TCP khi 2 client kết nối thực tế được bàn giao cho **`WP06-S4`** (`WP06-QA-12 = PARTIAL`).
- **10 nhóm unit Final 10 §3:** Đã xác nhận hiện diện đầy đủ qua `SandboxIsolationAndTelemetryTest.tenFinal10UnitGroupsArePresentOnTestClasspath`.

## 4. Kết quả Maven & Bất biến

| Hạng mục | Số lượng | Kết quả |
|---|---|---|
| Tests trước S3 (`590` baseline + `39` S1 + `8` S2) | `637` | **637 PASS** |
| Tests mới `WP06-S3` (`SandboxIsolationAndTelemetryTest`) | `3` | **3 PASS** |
| **Tổng Surefire XML (`mvn -q test`, exit code `0`)** | **`640`** | **640 PASS · 0 failures · 0 errors · 0 skipped** |

- **Pure-Java static scan:** `0` vi phạm trên `hud.*`, `skills.*`, `combat.*`, `resources.*`, `database.*`, `character/recovery/*`.
- **DB invariants:** `DatabaseManager.executeSync()` giữ `package-private` (`0` prod callsites), `0` `setQueryTimeout()`, `0` `updateBatch()`.
- **Frozen check vs `post_wp06_s2`:** `208/208` tệp (`src/main/*`, `pom.xml`, `62` tệp test cũ) khớp SHA-256 `0` sai lệch.
- **Protected artifacts (3/3 khớp SHA-256):**
  - `server/plugins/AshenRPG.jar`: `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`
  - `target/AshenRPG.jar`: `567E3CEA231613D5E99B0D3E68A4D7DAFBDF60342A7782AE5B641FADDB1A6E2D`
  - `test_runtime_server/plugins/AshenRPG/ashen_realms.db`: `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C`
- **Tệp test mới S3:** `src/test/java/com/ashenrealms/rpg/listeners/SandboxIsolationAndTelemetryTest.java` (`SHA-256: D80EBB4B7EF74B5C5998B7BDF6D8D507436B180E304FDD4BC9210E0B180668D7`).
