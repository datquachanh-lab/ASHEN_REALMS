# MILESTONE 2.1 – D1/C1 FINAL HARDENING REPORT

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.1 – Stat Foundation + Resource Foundation (SQLite Schema v2, Option A)  
**Ngày:** 2026-12-02  
**Môi trường build:** JDK 21.0.13 (Eclipse Adoptium Temurin), Apache Maven 3.10.2  

---

## A. Root Cause từng Finding

1. **`D1-F1` – Initialize Throwable Cleanup (`DatabaseManager.initialize()`):**
   - Khối `catch` trước đây chỉ bắt `SQLException`. Nếu `RuntimeException` hoặc `Error` phát sinh sau `acquireOwnershipLocked()` (ví dụ lỗi runtime trong `MigrationRunner` hoặc nạp driver/JNI), `opened` connection (nếu đã mở), OS `.lock` handle và entry trong `System.getProperties()` bị rò rỉ dù `initialized == false`.
   - Đồng thời `initialize()` chưa chặn trường hợp bị gọi lại trên instance đã `shuttingDown`, và bộ đếm `ACTIVE_CONNECTIONS_IN_CLASSLOADER` chưa theo dõi cờ `countedInClassLoader` theo từng instance.

2. **`D1-F2` – Interrupt-safe Shutdown (`DatabaseManager.shutdownWithFlush()`):**
   - Nhánh đóng SQLite chỉ gọi `connectionLock.tryLock(lockMs, MILLISECONDS)` (hàm có thể ném `InterruptedException`). Nếu thread shutdown bị interrupt trước đó hoặc bị interrupt đúng lúc chờ lock khi **không có worker nào giữ `connectionLock`** (idle hoặc worker vừa xong), hàm bỏ qua đóng connection và không còn worker nào chạy deferred close, làm rò rỉ connection và ownership.

3. **`C1-F1` – Recovery Log Rollback Failure (`ResourceRecoveryLog.recordFailure()`):**
   - Nếu `channel.write()` ghi dở dữ liệu (không có `\n`) rồi ném `IOException` **và** `truncate(currentSize)` rollback cũng thất bại, các byte dở vẫn nằm ở cuối file. Lần ghi hợp lệ tiếp theo nối thẳng vào byte rác đó làm hỏng CRC32 của bản ghi mới dù không động tới bản ghi cũ.

4. **`C1-F2` – Multi-instance File Synchronization (`ResourceRecoveryLog`):**
   - Khóa `writeLock` trước đây là `new Object()` theo từng instance. Nếu tồn tại nhiều instance `ResourceRecoveryLog` cùng trỏ về một canonical path, mỗi instance giữ một khóa riêng nên có thể đọc trùng `size`, ghi đè hoặc `truncate` xóa dữ liệu của instance khác.

---

## B. Giải pháp kỹ thuật

1. **`D1-F1` trong `DatabaseManager.java`:**
   - Thêm kiểm tra `if (shuttingDown)` ngay đầu `initialize()` và cờ `countedInClassLoader` để bộ đếm classloader không bao giờ bị trừ nhầm.
   - Bắt `Throwable` quanh `openSqliteConnection()` → `configurePragmas()` → `migrationRunner.runPendingMigrations()`:
     - Đóng `opened` qua `connectionCloseAction.close(opened)`; gắn lỗi cleanup (nếu có) bằng `ex.addSuppressed(...)` để **không che exception/error gốc**.
     - Chỉ giải phóng OS `.lock` và JVM registry khi `opened == null || isConnectionActuallyClosed(opened)`.
     - Nếu connection vẫn thực sự mở → **fail-closed**: giữ nguyên `this.connection`, đặt `closeFailed = true`, giữ OS `.lock` + JVM ownership và log `SEVERE`.
     - Bảo toàn kiểu ném ra gốc (`SQLException`, `RuntimeException`, `Error`).
   - Bổ sung `catch (Throwable)` trong `acquireOwnershipLocked()` để dọn `.lock` + registry trước khi rethrow nếu khóa lỗi giữa chừng.

2. **`D1-F2` trong `DatabaseManager.java`:**
   - Ghi nhận interrupt sẵn có trước pha đóng (`if (Thread.currentThread().isInterrupted()) interrupted = true;`).
   - Đặt `closeRequested = true` và `initialized = false` trước khi lấy khóa.
   - Dùng `connectionLock.tryLock()` **không phụ thuộc interrupt** trước; chỉ dùng `tryLock(lockMs, MILLISECONDS)` khi lock thực sự đang bận; và trong `catch (InterruptedException)` thực hiện fallback `connectionLock.tryLock()` một lần nữa:
     - **Idle / worker đã xong (dù bị double-interrupt):** đóng connection và nhả ownership sạch sẽ ngay lập tức.
     - **Worker vẫn đang giữ lock:** trả bounded không chặn Main Thread, giữ `closeRequested = true` cho deferred close của worker và giữ nguyên ownership guard.
   - Khôi phục cờ interrupt của thread gọi (`Thread.currentThread().interrupt()`) ở cuối `shutdownWithFlush()` trước khi trả về.

3. **`C1-F1` trong `ResourceRecoveryLog.java`:**
   - Phân biệt rạch ròi lỗi append (`writeEx`) và lỗi rollback (`truncateActionForTest`, mặc định `channel.truncate(currentSize); channel.force(true);`).
   - Nếu rollback **thành công**: log `SEVERE`, không poison file, giữ nguyên dung lượng `currentSize`, trả `false`.
   - Nếu rollback **thất bại**: gắn `rollbackEx` vào `writeEx.addSuppressed(rollbackEx)`, đánh dấu canonical path sang trạng thái **POISONED** trong JVM registry (`"com.ashenrealms.rpg.recovery.poisonedPaths"` chỉ chứa `ConcurrentHashMap<String, String>`), log `SEVERE` đủ cả 2 lỗi, **tuyệt đối không xóa hay truncate dữ liệu hợp lệ cũ**, và trả `false`.
   - Mọi lệnh `recordFailure()` sau đó (trên cùng instance hoặc instance mới cùng canonical path) thấy `isPoisoned() == true` đều từ chối ghi ngay và trả `false` → `ResourceManager` giữ nguyên snapshot trong `pendingRetrySaves`.
   - Cung cấp `verifyAndClearPoisonIfFileIntact()` (chỉ dùng thủ công/có kiểm chứng): kiểm tra không phá hủy rằng file rỗng hoặc mọi dòng kết thúc bằng `\n` và đạt `verifyRecordLine()`, hoàn toàn không xóa dữ liệu.

4. **`C1-F2` trong `ResourceRecoveryLog.java`:**
   - Chuẩn hóa đường dẫn qua `resolveCanonicalKey(path)`: khử `.`/`..`, phân giải symlink ở ancestor sâu nhất tồn tại (`toRealPath()`), và chuẩn hóa chữ thường trên Windows.
   - Duy trì JVM registry `"com.ashenrealms.rpg.recovery.pathLocks"` (`ConcurrentHashMap<String, WeakReference<ReentrantLock>>` — **chỉ dùng kiểu JDK bootstrap**, tự tỉa entry GC'd, không giữ `PluginClassLoader`), kết hợp giữ strong reference `pathLock` trên từng instance còn sống → mọi instance cùng canonical path dùng chung đúng 1 `ReentrantLock`; path khác nhau dùng khóa độc lập.
   - Bên trong `pathLock`, mở `FileChannel` và xin OS exclusive `FileLock` (`channel.tryLock()`, từ chối fail-closed nếu `null` hoặc `OverlappingFileLockException` do tiến trình ngoài giữ khóa) → nhả trước khi đóng channel. Khóa chỉ có thứ tự `deadLetterExportLock -> pathLock` (không đụng `DatabaseManager.connectionLock` bên trong `ResourceRecoveryLog` nên không có lock inversion).
   - Đồng thời bổ sung `Locale.ROOT` cho `String.format(...)`.

---

## C. File thay đổi

| File | Loại | Nội dung |
|---|---|---|
| `src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java` | Sửa | Hardening `D1-F1` (`initialize()` Throwable cleanup, `shuttingDown` guard, `countedInClassLoader`, `acquireOwnershipLocked()` `Throwable` cleanup) & `D1-F2` (uninterruptible `tryLock()` pre-check & interrupt-fallback trong `shutdownWithFlush()`). |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceRecoveryLog.java` | Sửa | Hardening `C1-F1` (poisoned fail-closed khi rollback thất bại, `verifyAndClearPoisonIfFileIntact`) & `C1-F2` (JVM `WeakReference<ReentrantLock>` theo canonical path + OS `FileLock` `tryLock()` + `Locale.ROOT` + test hooks `WriteActionForTest`/`TruncateActionForTest`). |
| `src/test/java/com/ashenrealms/rpg/ResourcePostPatchSafetyTest.java` | Sửa | Thêm **16** test deterministic (không `Thread.sleep`), nâng tổng suite này từ 13 lên **29** tests. |
| `docs/MILESTONE_2_1_D1_C1_FINAL_HARDENING_REPORT.md` | Mới | Báo cáo kết quả Final Hardening. |

*(Không chỉnh sửa `CharacterManager.java`, `ResourceManager.java`, `AshenRPG.java`, `pom.xml`, `MASTER_BLUEPRINT.md`, YAML config, schema v2, migrations, hay bất kỳ file nào trong `server/`.)*

---

## D. Test mới và kết quả (16/16 PASS, 0 `Thread.sleep`)

| # | Nhóm | Test method | Kết quả |
|---|---|---|---|
| 1 | D1-F1 | `d1InitializeRuntimeExceptionReleasesOwnership` | **PASS** |
| 2 | D1-F1 | `d1InitializeFailureDoesNotLeakConnectionOrFileLock` | **PASS** |
| 3 | D1-F1 | `d1InitializeCleanupFailureRemainsFailClosed` | **PASS** |
| 4 | D1-F2 | `d1DoubleInterruptedShutdownWhenIdleStillClosesConnection` | **PASS** |
| 5 | D1-F2 | `d1InterruptedShutdownWithActiveWorkerUsesDeferredClose` | **PASS** |
| 6 | D1-F2 | `d1InterruptedShutdownNeverReleasesOwnershipEarly` | **PASS** |
| 7 | C1-F1 | `c1RollbackFailurePoisonsRecoveryLog` | **PASS** |
| 8 | C1-F1 | `c1PoisonedRecoveryLogRejectsSubsequentAppend` | **PASS** |
| 9 | C1-F1 | `c1PoisonedLogNeverEvictsPendingSnapshot` | **PASS** |
| 10 | C1-F1 | `c1RecoveryLogRemainsUsableAfterSuccessfulRollback` | **PASS** |
| 11 | C1-F2 | `c1TwoInstancesSameCanonicalPathSerializeWrites` | **PASS** |
| 12 | C1-F2 | `c1TwoInstancesConcurrentAppendMaintainsValidRecords` | **PASS** |
| 13 | C1-F2 | `c1TwoInstancesNeverRollbackEachOthersRecords` | **PASS** |
| 14 | C1-F2 | `c1DifferentPathsDoNotShareUnnecessaryLock` | **PASS** |
| 15 | C1 Reg | `c1ConcurrentAppendMultipleThreadsMaintainsExactCapAndValidCrc` | **PASS** |
| 16 | C1 Reg | `c1NullRecoveryLogRetainsExhaustedSnapshot` | **PASS** |

*Ghi chú về năng lực phát hiện lỗi của test #11–#13 & #15:* Test `c1TwoInstancesSameCanonicalPathSerializeWrites` và `c1TwoInstancesNeverRollbackEachOthersRecords` giữ `thread 1` dừng giữa lúc ghi và xác nhận trực tiếp `pathLock.hasQueuedThread(t2) == true`; nếu bỏ `pathLock`, `t2` sẽ không bị xếp hàng mà ghi/truncate đè ngay vào cùng file (`verifyRecordLine` và số dòng sẽ hỏng).

---

## E. Full Regression Test Result & Build Artifact

- **`mvn clean test` (JDK 21):** `Tests run: 106, Failures: 0, Errors: 0, Skipped: 0`, **`BUILD SUCCESS`** (`10.192 s`) — gồm **90** test cũ + **16** test mới.
- **Kiểm tra lặp chống flaky (3 lần liên tiếp):** `-Dtest=ResourcePostPatchSafetyTest,ResourcePersistenceStabilityTest test` → **3/3 PASS** (`exit code = 0`).
- **`mvn clean package` (JDK 21):** `Tests run: 106, Failures: 0, Errors: 0, Skipped: 0`, **`BUILD SUCCESS`** (`13.211 s`).

| Test Suite | Tests | Pass | Fail | Error | Skipped |
|---|---:|---:|---:|---:|---:|
| `AshenCommandTest` | 5 | 5 | 0 | 0 | 0 |
| `AshenRPGTest` | 3 | 3 | 0 | 0 | 0 |
| `CharacterManagerProgressionTest` | 5 | 5 | 0 | 0 | 0 |
| `DatabaseAndRepositoryTest` | 5 | 5 | 0 | 0 | 0 |
| `GuiSecurityTest` | 3 | 3 | 0 | 0 | 0 |
| `Milestone21IntegrationTest` | 1 | 1 | 0 | 0 | 0 |
| `RaceAndClassModifierTest` | 3 | 3 | 0 | 0 | 0 |
| `RaceAndClassTest` | 4 | 4 | 0 | 0 | 0 |
| `ResourceFoundationTest` | 4 | 4 | 0 | 0 | 0 |
| `ResourcePersistenceStabilityTest` | 26 | 26 | 0 | 0 | 0 |
| `ResourcePersistenceTest` | 12 | 12 | 0 | 0 | 0 |
| **`ResourcePostPatchSafetyTest`** | **29** | **29** | **0** | **0** | **0** |
| `StatFoundationTest` | 6 | 6 | 0 | 0 | 0 |
| **Tổng cộng** | **106** | **106** | **0** | **0** | **0** |

### Built JAR vs Live JAR
- **Built JAR (`target/AshenRPG.jar`):** `14,508,706 bytes`, SHA-256 `0BD61DEA7119F7CF200C36937F2DBEDC99519225850BFD53753AD7ABC137CBB4` (`69` plugin classes, có `org/sqlite/JDBC.class`, `0` Paper/Bukkit/Kyori shaded).
- **Live JAR (`server/plugins/AshenRPG.jar`):** `14,473,968 bytes`, SHA-256 `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` *(không thay đổi)*.

---

## F. Static Safety Audit

- Import `org.bukkit` / `io.papermc` trong `database/` và `resources/`: **0**.
- `Thread.sleep` trong `ResourcePostPatchSafetyTest.java`: **0**.
- `@Disabled` / `assumeTrue` / `assumeFalse` trong toàn `src/test/`: **0**.
- Registry toàn JVM (`activeOwners`, `pathLocks`, `poisonedPaths` trong `System.getProperties()`): **0** tham chiếu tới class hoặc instance của plugin (chỉ dùng `ConcurrentHashMap`, `String`, `WeakReference<ReentrantLock>`).
- Database live & cấu hình: `server/plugins/AshenRPG/ashen_realms.db` (`61,440 bytes`, `LastWriteTime = 12/01/2026 23:04:05`), `resource_recovery.log` (`False`), `server.properties` (`16A916B7...9413A9`), `MASTER_BLUEPRINT.md` (`34DE40C1...1E9AE1`), schema v2 và YAML configs đều không thay đổi.

---

## G. Remaining Limitations

1. **Chưa kiểm thử runtime thực tế trên Paper 1.21.4:** Toàn bộ kết quả hiện tại dựa trên source audit + 106 automated JUnit tests với SQLite tạm; chưa deploy và chưa chạy test trực tiếp trên Paper server (bao gồm `/reload` hoặc tắt server thật và Client **TEST D**, **TEST E**).
2. **Chưa có auto-replay `resource_recovery.log` lúc startup:** File recovery vẫn dùng cho khôi phục thủ công hoặc kiểm tra bằng `verifyRecordLine` / `verifyAndClearPoisonIfFileIntact`.
3. **Đồng bộ giữa nhiều OS process trên `resource_recovery.log`:** Được bảo vệ fail-closed qua `FileChannel.tryLock()` (từ chối ghi nếu tiến trình ngoài đang khóa file thay vì ghi đè), không hỗ trợ nhiều OS process tự động chờ/xếp hàng vô hạn để ghi chung 1 file.
4. **Ngoài phạm vi D1/C1:** Các finding mức thấp/cải tiến khác (`B2`, `E1`, `E2`, `A3`, `G1`, `G2`) chưa được xử lý trong gói này.

---

## H. Final Verdict

### **`PASS`** *(cho phạm vi Code, Hardening D1-F1/D1-F2/C1-F1/C1-F2 và Automated Tests 106/106)*

---

## I. Deployment Recommendation

### **`RUNTIME TEST CANDIDATE`**

- Bản `target/AshenRPG.jar` (`0BD61DEA7119F7CF200C36937F2DBEDC99519225850BFD53753AD7ABC137CBB4`) sẵn sàng cho bước tiếp theo: **chờ chủ dự án phê duyệt triển khai lên môi trường test Paper 1.21.4 để thực hiện kiểm thử runtime và Client TEST D / TEST E**. **Milestone 2.1 chưa được đóng và chưa deploy lên server live.**
