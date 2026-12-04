# WP02_05 – TEST & QA PLAN (`WP02_05_TEST_AND_QA_PLAN.md`)

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.2 – Combat & Skill Foundation (Pre-M2.2 Hardening)  
**Work Package:** WP-02 – Pre-M2.2 Thread-Safety, Cache & Listener Hardening  
**Revision:** `1.4`  
**Mode:** `IMPLEMENTATION QA RESULTS RECORDED`  
**Date:** 2026-12-03  

---

## 1. Test Strategy Overview

- **Unit Test Strategy:** Kiểm thử độc lập từng class (`StatManager`, `CharacterManager`, `PlayerConnectionListener`, `DatabaseManager`) bằng JUnit 5 thuần Java / Mockito không cần server Paper live.
- **Integration Test Strategy:** Kiểm thử luồng nối giữa `PlayerConnectionListener` + `CharacterManager` + `StatManager` + `ResourceManager` (kèm kịch bản quit + rapid reconnect), và luồng `AshenCommand.handleAdminInfo()` với SQLite test DB.
- **Regression Test Strategy:** Bắt buộc chạy lại **100% (`110/110`)** bộ test baseline M2.1 không có ngoại lệ hoặc nới lỏng assertion (`WP02-QA-10`).
- **Failure Injection Strategy:** Tiêm listener ném `RuntimeException` (và xác nhận `Error` không bị nuốt), tiêm lỗi tính toán trong `handleAdminInfo`, và kích hoạt quit + reconnect race giữa lúc `completeJoinAsync` đang chạy.
- **Performance & Security Test Strategy:** `NOT EXECUTED` cho cả hai bài stress dự kiến (1.000 lần `/ashen admin info <offline_uuid>` và 100 chu kỳ join/quit/reconnect). Mục 2 ghi nhận các ca đơn lẻ dùng SQLite tạm và latch để kiểm tra cache.

---

## 2. Test Cases and Execution Results (`WP02-QA-01` – `WP02-QA-10`)

| Test ID | Category | Scenario & Procedure | Expected Result & Acceptance Criteria | Status |
|---|---|---|---|---|
| **`WP02-QA-01`** | Unit (`STAT-01`, `F-04`) | Đăng ký 2 `StatChangeListener`: L1 ném `IllegalStateException` (`RuntimeException`), L2 ghi nhận callback; gọi `recalculate(data)`. Trường hợp phụ: L1 ném `AssertionError`/`Error`. | `RuntimeException` ở L1 được log `WARNING` và cô lập, **L2 vẫn nhận đủ `onStatsRecalculated`**; JVM `Error` **không** bị nuốt và lan truyền ra ngoài. | `PASS` — `StatManagerHardeningTest.runtimeExceptionFromListenerDoesNotPreventLaterListenersButErrorPropagates` |
| **`WP02-QA-02`** | Unit (`STAT-03`) | Đăng ký cùng 1 listener 2 lần -> gọi `recalculate()` -> gọi `unregisterListener()` -> `recalculate()` | Lần 1 listener chỉ chạy **1 lần** (dedup); sau `unregisterListener()` chạy **0 lần**. | `PASS` — `StatManagerHardeningTest.listenerRegistrationIsDeduplicatedAndCanBeRemoved` |
| **`WP02-QA-03`** | Unit / Thread (`STAT-02`, `F-01`, `F-06`) | Gọi `recalculate()` từ luồng thử nghiệm `ashen-db-worker-test` và xác minh callback chạy trên chính luồng đó. Kiểm tra source để xác nhận listener Bukkit của join dispatch qua `runTask`, rồi mới gọi `player.isOnline()`. | Caller thread được giữ nguyên; code join chỉ truy cập Player trong task Main Thread. | `PASS` — `StatManagerHardeningTest.listenersRunOnTheCallingThread` PASS. Paper 1.21.4, Admin join 00:22:39 và quit 00:22:50, 0 lỗi stat/async. [Log, dòng 59–62](../../../.backups/wp02_live_join_20261203_002239/latest.log) |
| **`WP02-QA-04`** | Unit / Security (`ADM-01`) | Gọi `StatManager.calculateSnapshotOnly(data)` cho UUID ngoại tuyến | Không tạo cache hay listener callback; stats khớp với kết quả `recalculate()`. | `PASS` — `StatManagerHardeningTest.snapshotOnlyDoesNotCacheOrNotifyAndMatchesRecalculation` |
| **`WP02-QA-05`** | Integration (`ADM-01/02`) | Chạy `/ashen admin info` với offline UUID (cache miss) và trường hợp lỗi tính toán | Không thêm entry vào `statsCache`; lỗi tính toán được bắt và gửi thông báo sạch về `sender`. | `PASS` — `AshenCommandTest.adminInfoForOfflinePlayerDoesNotPopulateStatCache`, `AshenCommandTest.adminInfoReportsStatsCalculationFailureCleanly` |
| **`WP02-QA-06`** | Unit / Concurrency (`CM-01`, `F-02`) | Lưu snapshot trước, gọi `setTutorialCompleted(uuid, true)`, rồi đọc cache lại | Snapshot cũ không bị mutate; snapshot mới có giá trị và `updatedAt` mới. | `PASS` — `CharacterManagerProgressionTest.tutorialCompletionReplacesCachedSnapshotWithoutMutatingReaders` |
| **`WP02-QA-07`** | Integration / Race (`CM-03`, `F-03`) | Điều khiển J1, quit và rapid reconnect bằng latch; tạo stats cho S2 trước khi hoàn tất J1. | J1 thành `SESSION_INVALIDATED`; epoch 1 không xóa stats thuộc epoch 3; stale recalculation không ghi đè cache mới. | `PASS` — `PlayerConnectionListenerHardeningTest.staleJoinInvalidationPreservesStatsForRapidReconnect` + `StatManagerHardeningTest.staleSessionRecalculationCannotReplaceNewerSessionStats` |
| **`WP02-QA-08`** | Unit (`C3`, `F-01`) | Chạy `completeJoinAsync` khi DB worker được giữ bằng latch, với session check thuần Java | Session check chạy trên DB worker; source giữ `player.isOnline()` trong Main Thread task. | `PASS` — `PlayerConnectionListenerHardeningTest.joinSessionCheckRunsOnDatabaseWorker` PASS. Cùng phiên join/quit, 0 lỗi session/async. Stop sạch lúc 00:23:27. [Log, dòng 59–67](../../../.backups/wp02_live_join_20261203_002239/latest.log) |
| **`WP02-QA-09`** | Unit (`SYNC-01`) | Kiểm tra chữ ký visibility của `DatabaseManager.executeSync()` | `executeSync()` có visibility **package-private** (`!Modifier.isPublic(m) && !Modifier.isProtected(m) && !Modifier.isPrivate(m)` với `m = method.getModifiers()`). | `PASS` — `DatabaseManagerVisibilityTest.executeSyncIsNotPublicApi` |
| **`WP02-QA-10`** | Full Regression (`F-05`) | Chạy toàn bộ bộ test sau WP-02 (`mvn test`) | **121/121 tests PASS**, gồm 110 tests M2.1 hiện có và 11 tests WP-02; 0 skipped. | `PASS` — `mvn test`, JDK 21, Maven 3.10.2 |

---

## 3. Acceptance Criteria (`WP-02` — `F-05` Reconciled)

1. `121/121` automated tests PASS (`110` tests hiện có + `11` tests WP-02); không có test bị skip.
2. `WP02-QA-03` và `WP02-QA-08` đều `PASS`. Ngày 03/12/2026, client Admin join/quit trên Paper 1.21.4 với JAR ứng viên S5. Cả hai kiểm chứng live đã thực hiện, 0 lỗi liên quan, 0 skipped. [Log phiên live](../../../.backups/wp02_live_join_20261203_002239/latest.log)
3. Không có thay đổi đối với `SQLite Schema v2` hoặc WP-01 Revision 13 persistence contracts.

**Bằng chứng runtime (UTC+7).** Dòng 59–62 ghi Admin join lúc 00:22:39 và quit lúc 00:22:50. Dòng 64–67 ghi stop và plugin đóng sạch lúc 00:23:27. JVM thoát 0. Bản ghi SQLite của Admin có `updated_at` lúc 00:22:50.419, trùng giây quit. Sau stop, `PRAGMA quick_check` trả `ok`, khóa DB đã nhả và không có file quarantine. SHA-256 DB sau phiên là `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C`. [Log đã lưu](../../../.backups/wp02_live_join_20261203_002239/latest.log)

**Đối chiếu luồng.** Log INFO ghi vòng đời của player. Thứ tự callback được xác nhận từ mã và hai unit test đã PASS ở S5. Phép tính stat thuần Java có thể chạy trên DB worker. Callback sau khi nạp dữ liệu dùng `runTask` trước khi gọi `player.isOnline()` hoặc gửi thông báo. Khi quit, listener tăng session epoch, dọn trạng thái GUI/stat và yêu cầu lưu, giải phóng tài nguyên và nhân vật. [PlayerConnectionListener.java](../../../src/main/java/com/ashenrealms/rpg/listeners/PlayerConnectionListener.java)

---

## 4. Revision History

| Revision | Date | Reason | Author |
|---|---|---|---|
| `1.0` | `2026-12-02` | Khởi tạo Test & QA Plan cho `WP-02` (`PROPOSED – NOT EXECUTED`). | Senior QA Planning Reviewer |
| `1.1` | `2026-12-02` | Xử lý `F-01`–`F-06`: bổ sung 2-giai đoạn dispatch check (`QA-03`), `Error` vs `RuntimeException` (`QA-01`), Quit+Reconnect (`QA-07`), safe publication (`QA-06`), và đồng bộ công thức `10/10` (`9/9` WP-02 + `110/110` M2.1 ở `QA-10`) (`F-05`). | Senior QA Planning Reviewer |
| `1.2` | `2026-12-02` | Ghi nhận kết quả thực thi 121 tests; đánh dấu Paper scheduler runtime NOT TESTED thay vì báo PASS chưa có bằng chứng; thêm mapping tới test classes. | Senior QA / Tech Lead |
| `1.3` | `2026-12-02` | Đồng bộ kết quả S6 headless và trạng thái chờ player join của QA-03 và QA-08. | Runtime Verification |
| `1.4` | `2026-12-03` | Đóng QA-03 và QA-08 sau lượt client Admin join/quit trên JAR ứng viên S5 và kiểm tra SQLite sau stop. | Runtime Verification |
