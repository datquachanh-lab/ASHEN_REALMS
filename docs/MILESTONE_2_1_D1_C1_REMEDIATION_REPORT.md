# MILESTONE 2.1 – D1 + C1 DATA SAFETY REMEDIATION REPORT

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.1 – Stat Foundation + Resource Foundation (SQLite Schema v2, Option A)  
**Ngày:** 2026-12-02  
**Môi trường build:** JDK 21.0.13 (Eclipse Adoptium Temurin), Apache Maven 3.10.2  

---

## 1. Root Cause từng lỗi được khắc phục

### D1 – Database lifecycle safety (khi Paper JVM tiếp tục chạy hoặc worker timeout)
1. **D1.1 – Rò rỉ `Connection` khi worker thoát muộn sau shutdown timeout:**
   - Trước remediation, khi `ashen-db-worker` timeout lúc `shutdownWithFlush()`, Main Thread bỏ qua `connection.close()` và giữ `connection != null`, còn `executeWithConnection()` chỉ `unlock()` trong `finally`. Khi worker kết thúc muộn, không có cơ chế deferred close nên `Connection`, native `sqlite3*` handle, WAL lock và `PluginClassLoader` tiếp tục rò rỉ.
2. **D1.2 – Cho phép 2 `DatabaseManager` cùng sở hữu một DB file khi reload:**
   - `DatabaseManager.initialize()` gọi mở SQLite mà không có ownership guard theo canonical path ở cấp JVM hay OS. Khi plugin reload trong lúc worker cũ còn giữ `Connection`, instance mới vẫn mở kết nối thứ hai tới cùng `ashen_realms.db` → nguy cơ ghi đè dữ liệu cũ hoặc `SQLITE_BUSY`.
3. **D1.3 – Cleanup phụ & JDBC driver lifecycle:**
   - `CharacterManager.saveAllBlocking()` hardcode `DatabaseManager.DEFAULT_LOCK_TIMEOUT_MS` thay vì `databaseManager.getShutdownLockTimeoutMillis()`.
   - `org.sqlite.JDBC` được đăng ký vào `java.sql.DriverManager` nhưng chưa có cơ chế gỡ đăng ký khi không còn connection active trong classloader.

### C1 – Resource recovery durability
1. **C1.1 – Eviction trước/bất chấp bền vững (`recordFailureForSave` & `unloadAndSaveAsync`):**
   - `ResourceManager` xóa snapshot khỏi `pendingRetrySaves` trước hoặc bỏ qua giá trị `boolean` trả về của `ResourceRecoveryLog.recordFailure(...)` (cũng xóa âm thầm khi `recoveryLog == null`). Khi `recordFailure()` thất bại (chạm trần 5 MB, `IOException`, hết đĩa), snapshot biến mất khỏi RAM và khiến người chơi kết nối lại bị rollback về bản SQLite cũ.
2. **C1.2 – Kiểm tra trần 5 MB, toàn vẹn bản ghi & độ bền ghi đĩa:**
   - `ResourceRecoveryLog` chỉ kiểm tra `Files.size >= maxFileBytes` trước khi append (không cộng độ dài `encoded` của bản ghi mới nên có thể vượt trần), không cắt ngắn `reason`, không dùng `FileChannel.force(true)`, không dọn partial write khi `IOException`, không có checksum phát hiện dòng cắt cụt, và `sizeCapWarned` không reset khi file được dọn.
3. **C1.3 – Vòng lặp dead-letter vô hạn (online) & file I/O trong lock map (`logout`):**
   - Với player đang online còn `isDirty()`, sau khi bị xóa khỏi `pendingRetrySaves` ở lần retry cuối, `collectDirtySaves()` lập tức đưa lại vào batch với `attemptCount = 1`, gây vòng lặp vô hạn.
   - `unloadAndSaveAsync()` gọi `recoveryLog.recordFailure(...)` bên trong `pendingRetrySaves.compute(...)`, giữ bin lock của `ConcurrentHashMap` trong lúc disk I/O.

---

## 2. File và Method đã thay đổi

| File | Loại | Các method / thành phần thay đổi |
|---|---|---|
| `src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java` | Sửa | `initialize()`, `executeSyncWithTimeout()`, `shutdownWithFlush()`, `executeWithConnection()`, `openSqliteConnection()`, `performDeferredCloseLocked()`, `closeConnectionAndReleaseOwnershipLocked()`, `acquireOwnershipLocked()`, `releaseFileLockOnlyLocked()`, `releaseJvmOwnershipOnlyLocked()`, `onClassLoaderConnectionClosed()`, `deregisterOwnedSqliteDrivers()`, `getJvmOwnerRegistry()`, `resolveOwnershipKey()`, accessors/hooks (`isConnectionClosed()`, `isOwnershipHeld()`, `isCloseRequested()`, `getLastSyncTimeoutMillisForTest()`, `setAfterDeferredCloseHookForTest()`) |
| `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java` | Sửa | `saveAllBlocking()` |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceRecoveryLog.java` | Sửa | `recordFailure()`, `verifyRecordLine()`, `warnCapReached()`, `computeCrc32Hex()`, `sanitizeField()`, accessors/hook (`getMaxFileBytes()`, `isSizeCapWarned()`, `setBeforeWriteHookForTest()`) |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceManager.java` | Sửa | `loadOrInitializeAsync()`, `unloadAndSaveAsync()`, `collectDirtySaves()`, `recordFailureForSave()`, `attemptDeadLetterExportAndEvict()`, `checkPendingRetryMemoryAlerts()`, `sanitizeErrorMessage()`, `clearAll()`, accessors (`getPendingRetryCount()`, `isPendingRetryExhausted()`, `getLastDeadLetteredVersion()`) |
| `src/test/java/com/ashenrealms/rpg/ResourcePostPatchSafetyTest.java` | Mới | 13 deterministic unit/integration tests cho D1 (5) + C1 (8) |

**Không chỉnh sửa:** `AshenRPG.java`, `PendingRetryRecord.java`, `RetryPolicy.java`, `pom.xml`, `MASTER_BLUEPRINT.md`, migrations/schema v2, YAML configs, hoặc bất kỳ file nào trong `server/`.

---

## 3. Thiết kế Database Lifecycle & Ownership mới (D1)

1. **Deferred `Connection` close không chặn Main Thread:**
   - Khi `shutdownWithFlush()` hết hạn chờ `ashen-db-worker`, nó đặt `closeRequested = true` và `initialized = false` **trước** khi thử `tryLock()` non-blocking.
   - Nếu không lấy được `connectionLock`, Main Thread trả ngay `ShutdownResult` với `connectionClosedCleanly = false` và giữ nguyên ownership.
   - Trong `executeWithConnection()`, khối `finally` kiểm tra `closeRequested && !connectionClosed && !closeFailed` cả **trước khi `unlock()`** lẫn trong bước re-check `tryLock()` ngay sau `unlock()` để loại bỏ cửa sổ race, gọi `performDeferredCloseLocked()` đóng SQLite `Connection` ngay khi worker thoát tác vụ JDBC (dù thành công, exception hay interrupt).
2. **Ownership Guard 2 tầng (JVM Registry + OS `FileLock`):**
   - Canonical path (`resolveOwnershipKey()`, chuẩn hóa chữ thường trên Windows) làm khóa trong:
     - **JVM Registry** đặt tại `System.getProperties()` dưới key `"com.ashenrealms.rpg.sqlite.activeOwners"` sử dụng **duy nhất kiểu JDK bootstrap** (`ConcurrentHashMap<String, String>`) — **tuyệt đối không giữ tham chiếu tới class hoặc plugin object**, bảo đảm không giữ `PluginClassLoader`.
     - **OS Lock File** `<db>.lock` qua `FileChannel.tryLock()`.
   - `initialize()` của `DatabaseManager` thứ 2 lập tức fail-fast bằng `SQLException` nếu DB đang bị sở hữu.
   - Ownership **chỉ** được giải phóng khi `connection.close()` thực sự thành công (`isConnectionActuallyClosed(conn) == true`); nếu close thất bại, JVM ownership được giữ nguyên để ngăn instance thứ 2 mở đè lên connection chưa đóng.
3. **Driver & Timeout Cleanup:**
   - `openSqliteConnection()` khởi tạo driver SQLite trực tiếp theo classloader hiện tại để không phụ thuộc trạng thái toàn cục của `DriverManager`.
   - `onClassLoaderConnectionClosed()` theo dõi `ACTIVE_CONNECTIONS_IN_CLASSLOADER`; khi về `0`, tự động gọi `DriverManager.deregisterDriver(...)` cho mọi driver `org.sqlite.JDBC` thuộc classloader của plugin.
   - `CharacterManager.saveAllBlocking()` dùng `databaseManager.getShutdownLockTimeoutMillis()`.

---

## 4. Thiết kế Snapshot Recovery & Durability mới (C1)

1. **Strict Byte-Cap, Truncation Safety & `CRC32` + `FileChannel.force(true)`:**
   - Giới hạn độ dài `source <= 64`, `reason <= 512` ký tự trên một dòng; mỗi dòng kèm `" crc32=<8-hex>"` và helper tĩnh `ResourceRecoveryLog.verifyRecordLine(line)` để kiểm tra cắt cụt/hỏng dữ liệu.
   - Mở `FileChannel` (`CREATE`, `WRITE`), kiểm tra `currentSize + encoded.length <= maxFileBytes` trước khi ghi. Không bao giờ ghi quá `maxFileBytes` và không ghi đè/xóa record cũ.
   - Gọi `channel.force(true)` trước khi trả về `true`. Nếu `IOException` xảy ra giữa chừng, rollback phần byte dở về `currentSize` (`channel.truncate(currentSize)`) và trả `false`.
   - Tự động reset `sizeCapWarned = false` khi dung lượng file giảm xuống đủ chỗ cho bản ghi mới.
2. **Durability-Before-Eviction & Tách I/O khỏi Map Lock:**
   - Cả `recordFailureForSave()` và `unloadAndSaveAsync()` thực hiện theo 2 pha:
     - **Pha 1 (`pendingRetrySaves.compute`):** Thuần trong bộ nhớ — giữ snapshot ở trạng thái exhausted/paused (`attemptCount = maxAttempts`, `nextRetryAt = now + maxDelayMillis`), **không trả `null`** để xóa trước khi ghi đĩa thành công.
     - **Pha 2 (ngoài `compute`, dưới `deadLetterExportLock` riêng):** Gọi `recoveryLog.recordFailure(...)`. Chỉ khi trả về `true` mới cập nhật `lastDeadLetteredVersionByUuid` và evict khỏi `pendingRetrySaves` qua `computeIfPresent` **với điều kiện `cur.version() == exhausted.version()`** (không bao giờ xóa nhầm snapshot mới hơn).
   - Nếu `recoveryLog == null` hoặc `recordFailure()` trả về `false`, snapshot tiếp tục được bảo toàn trong `pendingRetrySaves` với cảnh báo bộ nhớ ở ngưỡng `100` (WARN) và `1,000` (CRITICAL/SEVERE), tuyệt đối không âm thầm drop.
3. **Ưu tiên Pending Snapshot khi Reconnect & Chặn Vòng Lặp Online Vô Hạn:**
   - `loadOrInitializeAsync()` luôn ưu tiên `pendingRetrySaves.get(uuid)` thay vì đọc SQLite cũ và giữ nguyên `version` (chỉ tăng khi `repaired()` hoặc có mutation mới).
   - `collectDirtySaves()` bỏ qua `activeSave` hoặc `retry` khi `version <= lastDeadLetteredVersionByUuid.getOrDefault(uuid, 0L)`, chỉ mở chu kỳ retry mới khi có mutation tạo version mới (`V2 > V1`).

---

## 5. Kết quả kiểm thử (JDK 21, 90/90 PASS)

### Tổng hợp theo suite (`mvn clean package`)

| Test Suite | Số test | Pass | Fail | Error | Skipped |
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
| **`ResourcePostPatchSafetyTest` (Mới)** | **13** | **13** | **0** | **0** | **0** |
| `StatFoundationTest` | 6 | 6 | 0 | 0 | 0 |
| **Tổng cộng** | **90** | **90** | **0** | **0** | **0** |

### Chi tiết 13 test bắt buộc trong `ResourcePostPatchSafetyTest`

| # | Test method | Nhóm | Kết quả |
|---|---|---|---|
| 1 | `d1WorkerUnblockingAfterTimeoutClosesConnectionDeferred` | D1 | **PASS** |
| 2 | `d1SecondDatabaseManagerRejectedWhileOldWorkerStillHoldsDb` | D1 | **PASS** |
| 3 | `d1SecondDatabaseManagerAllowedAfterOldWorkerDeferredCloseCompletes` | D1 | **PASS** |
| 4 | `d1CharacterManagerShutdownHonorsShutdownLockTimeout` | D1 | **PASS** |
| 5 | `d1FailedConnectionCloseRetainsOwnershipGuard` | D1 | **PASS** |
| 6 | `c1RecoveryLogRejectsRecordThatWouldExceedMaxBytes` | C1 | **PASS** |
| 7 | `c1RecoveryLogExactCapDoesNotEvictPendingRetryRecord` | C1 | **PASS** |
| 8 | `c1RecoveryLogIoExceptionPreservesPendingRetryUntilRecovery` | C1 | **PASS** |
| 9 | `c1UnloadRetryExhaustedDoesNotPerformFileIoInsideMapCompute` | C1 | **PASS** |
| 10 | `c1OnlinePlayerExhaustedVersionDoesNotLoopDeadLetterInfinitely` | C1 | **PASS** |
| 11 | `c1RecoveryLogResetsCapWarningAfterFileCleared` | C1 | **PASS** |
| 12 | `c1PlayerReconnectReceivesLatestPendingSnapshotWhenRecoveryLogFails` | C1 | **PASS** |
| 13 | `c1NewerSnapshotNotEvictedByOlderDeadLetterExport` | C1 | **PASS** |

- **Kiểm tra lặp chống flaky (3 lần liên tiếp):** `mvn -Dtest=ResourcePostPatchSafetyTest,ResourcePersistenceStabilityTest test` → **3/3 PASS** (`exit code = 0`).
- **Kiểm tra tĩnh:**
  - `Thread.sleep` trong `ResourcePostPatchSafetyTest.java`: **0**.
  - `@Disabled` / `assumeTrue` / `assumeFalse` trong toàn `src/test/`: **0**.
  - Import `org.bukkit` / `io.papermc` trong `database/` và `resources/`: **0**.
  - Gọi `executeSyncWithTimeout`: chỉ tại `CharacterManager.saveAllBlocking()` và `ResourceManager.saveAllBlocking()` (đường shutdown); mọi thao tác runtime qua `ashen-db-worker`.

---

## 6. Kết quả Build & So sánh SHA-256 JAR

- **Lệnh:** `mvn clean package` → **`BUILD SUCCESS`** (`10.615 s`, `90/90` tests).
- **Cấu trúc JAR mới:** `67` plugin `.class` files, có `org/sqlite/JDBC.class`, `0` class Paper/Bukkit/Kyori bị shade.

| Artifact | Kích thước | SHA-256 |
|---|---:|---|
| **Built JAR (`target/AshenRPG.jar`)** | 14,502,438 bytes | `3778301194A6B6D1E42655FD67E36607D324294BCF10FC41634982025D6339B4` |
| **Live JAR (`server/plugins/AshenRPG.jar`)** | 14,473,968 bytes | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |

*(Hai hash khác nhau như kỳ vọng vì bản build mới **chưa** được deploy lên server live.)*

---

## 7. Hạn chế còn tồn tại & Xác nhận an toàn dữ liệu live

### Hạn chế còn tồn tại
1. **Chưa kiểm thử runtime thực tế trên Paper 1.21.4:** Toàn bộ bằng chứng hiện tại ở mức biên dịch và test tự động JUnit với SQLite tạm; tuyệt đối không tuyên bố Paper runtime PASS khi chưa chạy test thực tế.
2. **Chưa có auto-replay `resource_recovery.log` khi startup:** Bản ghi dead-letter được bảo toàn an toàn (có CRC32) hoặc giữ trong RAM nếu file lỗi, nhưng việc khôi phục từ `resource_recovery.log` sau restart vẫn cần xử lý thủ công (hoặc triển khai ở gói tính năng tiếp theo nếu được phê duyệt).
3. **Nếu `ashen-db-worker` treo vĩnh viễn không bao giờ thoát khỏi lời gọi JNI:** Ownership guard chặn đúng việc `DatabaseManager` thứ 2 mở đè vào DB trong cùng JVM — nghĩa là `/reload` plugin sẽ fail-fast thay vì gây hỏng dữ liệu; cách phục hồi khi đó là khởi động lại tiến trình JVM Paper.
4. **Ngoài phạm vi gói này:** `AshenRPG.java` không được sửa (theo giới hạn file), chưa xử lý các finding mức thấp/cải tiến khác (`B2`, `E1`, `E2`, `A3`, `G1`, `G2`), và Client **TEST D** & **TEST E** chưa thực hiện.

### Xác nhận dữ liệu & server live KHÔNG bị thay đổi
- `server/plugins/AshenRPG.jar`: SHA-256 giữ nguyên `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`.
- `server/plugins/AshenRPG/ashen_realms.db`: không đụng tới (`61,440 bytes`, `LastWriteTime = 12/01/2026 23:04:05` giữ nguyên trước phiên làm việc).
- `server/plugins/AshenRPG/resource_recovery.log`: không tồn tại (`False`).
- `server/server.properties`: SHA-256 giữ nguyên `16A916B75467FAAFF552ECCBC3253B88F4BBA32167DCDF96448FD039599413A9`.
- `MASTER_BLUEPRINT.md`: SHA-256 giữ nguyên `34DE40C1DD923F154863854E2E143FFF7B7A4DA93CC143FD54E246029C1E9AE1`.
- Schema v2 (`V1InitialSchemaMigration.java`, `V2CharacterResourcesMigration.java`), `pom.xml`, YAML configs: không thay đổi.

---

## 8. Kết luận cuối cùng (Code & Test)

### **PASS** *(cho phạm vi Code & Automated Tests của Remediation D1 + C1)*

- **90/90** tests PASS (`mvn clean test`, `mvn clean package`), **3/3** lần chạy lặp chống flaky PASS, build JAR sạch trên JDK 21.
- Kết luận này **chỉ áp dụng cho mã nguồn và kiểm thử tự động**; **Milestone 2.1 chưa được đóng** và đang chờ chủ dự án review kết quả trước khi cho phép deploy/kiểm thử runtime trên Paper 1.21.4 và thực hiện Client **TEST D** / **TEST E**.
