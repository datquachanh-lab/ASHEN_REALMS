# MILESTONE 2.1 – POST-HARDENING VERIFICATION REPORT
## D1/C1 Deep Code Audit (READ-ONLY)

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.1 – Stat Foundation + Resource Foundation (SQLite Schema v2, Option A)  
**Ngày kiểm định:** 2026-12-02  
**Phạm vi:** Read-only deep audit sau gói `MILESTONE 2.1 – D1/C1 FINAL HARDENING`  

---

## A. Executive Summary

- **Tổng quan D1 (Database Lifecycle & Ownership):** `DatabaseManager.java` đã khắc phục triệt để cả `D1-F1` (`Throwable` cleanup trong `initialize()`) và `D1-F2` (interrupt-safe `shutdownWithFlush()` + deferred close handoff). Không phát hiện race condition nghiêm trọng nào cho phép hai `DatabaseManager` cùng sở hữu/truy cập `ashen_realms.db` trong cùng JVM, không còn rò rỉ `Connection` khi worker thoát muộn hoặc khi shutdown bị double-interrupt, và không còn giữ `PluginClassLoader` qua JVM registry hay `DriverManager`.
- **Tổng quan C1 (Recovery Log Integrity & Durability):** `ResourceRecoveryLog.java` và `ResourceManager.java` đã khắc phục triệt để `C1-F1` (poisoned fail-closed khi append + rollback cùng thất bại) và `C1-F2` (canonical path `ReentrantLock` toàn JVM qua `WeakReference` + OS `FileChannel.tryLock()`). Concurrent append trên cùng instance và nhiều instance cùng canonical path đều tuần tự hóa an toàn; snapshot không bao giờ bị evict khỏi `pendingRetrySaves` khi durability chưa được xác nhận.
- **Chất lượng Regression Tests:** 29/29 test trong `ResourcePostPatchSafetyTest` (106/106 toàn suite) đều deterministic (`0` `Thread.sleep`, dùng `CountDownLatch`, `MutableClock`, `Thread.onSpinWait()`), kiểm tra đúng hành vi lõi; phát hiện **1 coverage gap nhỏ** ở mức test (chưa có test cô lập giả lập `OverlappingFileLockException` / `tryLock() == null` ở tầng OS `FileLock` cho `ResourceRecoveryLog`).
- **Final Verdict:** **`PASS WITH CONDITIONS`**
- **Runtime Test Recommendation:** **`READY FOR CONTROLLED PAPER RUNTIME TEST`**

---

## B. D1-F1 Audit (`DatabaseManager.initialize()` & `acquireOwnershipLocked()`)

### 1. Chuyển trạng thái thực tế (State Transition Analysis)

| Trạng thái / Điểm thất bại | Line nguồn | Hành vi thực tế đã xác minh | An toàn Ownership & Connection? |
|---|---|---|---|
| `shuttingDown == true` trước khi init | [DatabaseManager.java#L165-L167](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java#L165-L167) | Ném `SQLException("DatabaseManager has already been shut down")` trước khi chạm ownership/driver. | **An toàn** |
| `databaseFile.isDirectory()` hoặc `mkdirs()` fail | [DatabaseManager.java#L172-L178](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java#L172-L178) | Ném `SQLException` trước `acquireOwnershipLocked()`. | **An toàn** |
| Ownership acquired, mở `FileChannel.tryLock()` lỗi (`OverlappingFileLockException`/`IOException`/`Throwable`) | [DatabaseManager.java#L664-L700](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java#L664-L700) | `quietCloseLock(lock, channel)` + `registry.remove(ownershipKey, ownerToken)` rồi rethrow nguyên trạng. | **An toàn** |
| Ownership acquired, `openSqliteConnection()` / `configurePragmas()` / `migrationRunner` ném `SQLException`, `RuntimeException` hoặc `Error` | [DatabaseManager.java#L182-L239](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java#L182-L239) | `catch (Throwable ex)` đóng `opened` (nếu `!= null && !opened.isClosed()`). Nếu `opened == null || isConnectionActuallyClosed(opened)`: xóa `connection = null`, nhả OS `.lock` rồi nhả JVM registry, gắn lỗi phụ vào `ex.addSuppressed(...)` và rethrow **nguyên gốc** (`SQLException`, `RuntimeException`, `Error`). | **An toàn** |
| Connection mở, `connectionCloseAction.close(opened)` thất bại (`!isConnectionActuallyClosed(opened)`) | [DatabaseManager.java#L220-L227](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java#L220-L227) | **Fail-closed:** giữ `connection = opened`, đặt `closeFailed = true`, giữ nguyên cả OS `.lock` lẫn JVM ownership registry, log `SEVERE`, gắn lỗi close vào `ex.addSuppressed(...)` rồi rethrow lỗi gốc. | **An toàn** |
| Retry `initialize()` sau failure | [DatabaseManager.java#L168-L194](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java#L168-L194) | Nếu lần trước cleanup sạch (`ownershipHeld == false`), instance mới hoặc retry khởi tạo bình thường. Nếu connection vẫn mở (`closeFailed == true`), instance thứ 2 bị từ chối fail-fast (`already owned`). | **An toàn** |

### 2. Xác minh 10 câu hỏi D1-F1
- Ownership acquire tại `L179` (`connectionLock` đang giữ); connection mở tại `L184`; chỉ khi toàn bộ `L184-L186` thành công mới gán `initialized = true`, `countedInClassLoader = true` (`L188-L193`).
- Không có đường execution nào giải phóng JVM registry hoặc OS `.lock` trong khi `opened` vẫn mở (`L208-L227`), cũng không có đường nào release JVM registry trước OS lock (`L212` luôn chạy trước `L219`).

---

## C. D1-F2 Audit (`DatabaseManager.shutdownWithFlush()` & Deferred Close)

### 1. 3 Timeline Interleaving nguy hiểm nhất

#### Timeline 1: Worker thoát đúng lúc Main Thread chuyển sang Deferred Close
```text
Main Thread (shutdownWithFlush)                  ashen-db-worker (executeWithConnection)
--------------------------------                 ---------------------------------------
L351-354: shutdownNow() + awaitTermination -> timeout (workerTimedOutDuringShutdown = true)
                                                 L543: work.apply(connection) vừa xong
                                                 L546: đọc closeRequested == false
L439-440: closeRequested = true; initialized = false
L446: connectionLock.tryLock() -> FALSE          L551: connectionLock.unlock()
  (worker vẫn đang giữ lock lúc L446)
L466: trả ShutdownResult(clean=false)            L554: re-check (closeRequested && !connectionClosed && !closeFailed && tryLock()) -> TRUE!
                                                 L557: performDeferredCloseLocked() -> đóng Connection & nhả ownership
```
**Kết luận:** Không thể xảy ra trường hợp cả hai cùng bỏ qua việc đóng `Connection` (vì theo JMM `unlock()` happens-before `tryLock()`, và nếu Main Thread `tryLock()` ở `L446` thất bại thì `this.closeRequested = true` ở `L439` đã xảy ra trước khi Main Thread thấy lock bận).

#### Timeline 2: Shutdown thread bị Double Interrupt khi Idle / Worker đã kết thúc
```text
Main Thread (shutdownWithFlush)
--------------------------------
1. Interrupt #1 trước khi gọi shutdownWithFlush()
2. L434: Thread.currentThread().isInterrupted() == true -> interrupted = true
3. L420: preCloseFlush chạy -> Interrupt #2 xảy ra trong preCloseFlush
4. L439-440: closeRequested = true; initialized = false
5. L449: connectionLock.tryLock() [UNINTERRUPTIBLE] -> TRUE ngay lập tức (không bị clear hay ném InterruptedException!)
6. L474: closeConnectionAndReleaseOwnershipLocked() -> đóng SQLite, nhả OS .lock & JVM ownership
7. L480-482: Thread.currentThread().interrupt() -> khôi phục interrupt status
```

#### Timeline 3: Shutdown thread bị Interrupt khi Worker đang giữ `connectionLock`
```text
Main Thread (shutdownWithFlush)                  ashen-db-worker
--------------------------------                 -----------------
L449: tryLock() -> FALSE (worker đang giữ lock)  Đang chạy JDBC trong L543
L452: tryLock(lockMs, ms) -> bị interrupt!
L453-460: interrupted = true; tryLock() fallback -> FALSE
L466-471: trả ShutdownResult(interrupted=true, clean=false)
  (ownership vẫn GIỮ, không block Main Thread)
L480-482: khôi phục interrupt flag trên Main Thread
                                                 Sau đó worker thoát L543 -> L547 finally chạy performDeferredCloseLocked()
                                                 -> đóng Connection, nhả OS .lock & JVM ownership
```

### 2. Xác minh các bất biến D1-F2 & D1.3
- **Không double-close:** `closeConnectionAndReleaseOwnershipLocked()` ([DatabaseManager.java#L581-L638](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java#L581-L638)) luôn chạy dưới `connectionLock`, gán `this.connection = null` khi đóng thành công (`L613`) và kiểm tra `connection == null` ở lần gọi tiếp theo (`L583-L592`).
- **Không deregister nhầm driver của plugin khác:** `deregisterOwnedSqliteDrivers()` ([DatabaseManager.java#L697-L713](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java#L701-L711)) chỉ gỡ khi `countedInClassLoader` đưa `ACTIVE_CONNECTIONS_IN_CLASSLOADER` về `0` và chỉ gỡ driver có `driver.getClass().getClassLoader() == DatabaseManager.class.getClassLoader()`. `openSqliteConnection()` (`L650`) mở qua driver class của plugin nên không phụ thuộc `DriverManager` sau reload.
- **Timeout thống nhất:** `CharacterManager.saveAllBlocking()` ([CharacterManager.java#L378-L387](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/character/CharacterManager.java#L378-L387)) dùng đúng `databaseManager.getShutdownLockTimeoutMillis()`.

---

## D. C1-F1 Audit (`ResourceRecoveryLog` Rollback & Poisoned State)

1. **Phân tách append failure vs rollback failure (`L182-L209`):**
   - `writeActionForTest.writeAndForce(...)` (`L183`) ghi đủ bytes và gọi `channel.force(true)` (`L249`). Nếu `force(true)` ném `IOException`, code vẫn rơi vào `catch (IOException | RuntimeException writeEx)` (`L185`) và thực hiện `truncateActionForTest.truncate(channel, currentSize)` (`L187`, mặc định gồm `channel.truncate(targetSize); channel.force(true);` tại `L66-L69`).
   - Nếu `truncate` + `force(true)` thành công: log `SEVERE`, file trở về đúng `currentSize`, **không poison**, trả `false`.
   - Nếu `truncate` hoặc `force(true)` thất bại (`L193-L207`): gắn `rollbackEx` vào `writeEx.addSuppressed(rollbackEx)`, ghi nhận cả 2 lỗi vào `markPoisoned(details)` trong `JVM_POISONED_PATHS_PROP` (`System.getProperties()`, `ConcurrentHashMap<String, String>`), **không xóa hay truncate dữ liệu hợp lệ `0..currentSize`**, trả `false`.
2. **Chia sẻ & tồn tại Poisoned State across instances & GC (`L135-L142, L329-L335, L356-L360`):**
   - Lưu theo `canonicalPathKey` trong `System.getProperties()`, nên **chia sẻ tức thì giữa mọi instance cùng canonical path** và **không bị mất khi instance `ResourceRecoveryLog` bị GC**.
   - Kiểm tra `isPoisoned()` (`L135`) nằm **bên trong `pathLock.lock()`**, nên không có race giữa check poison và append.
3. **Đánh giá `verifyAndClearPoisonIfFileIntact()` (`L257-L293`):**
   - Thực thi dưới `pathLock.lock()`; không xóa/truncate dữ liệu; chỉ gỡ poison nếu file không tồn tại, rỗng `0` bytes, hoặc byte cuối cùng là `'\n'` và **mọi dòng** đều đạt `verifyRecordLine(line)` (`CRC32` khớp).
   - **Lưu ý bảo toàn thủ công:** `recordFailure()` không bao giờ tự gọi hàm này — nếu file đã poisoned và chứa dòng dở, hệ thống giữ nguyên trạng thái fail-closed yêu cầu can thiệp thủ công của admin.
4. **Durability-before-eviction trong `ResourceManager` (`L560-L603, L940-L1012`):**
   - Khi `recordFailure()` trả `false` (do cap, `IOException`, `recoveryLog == null`, hoặc **poisoned**), `attemptDeadLetterExportAndEvict()` (`L977-L1012`) **không** cập nhật `lastDeadLetteredVersionByUuid` và **không** xóa `pendingRetrySaves`.
   - Khi player reconnect (`loadOrInitializeAsync`, `L220-L231`), `pendingRetrySaves.get(uuid)` được đọc **trước** `repository.findByUuid()`, khôi phục snapshot mới nhất với `persistedVer = 0L` (không bị SQLite cũ ghi đè).

---

## E. C1-F2 Audit (Canonical Path, JVM Lock Registry & OS `FileLock`)

### A. JVM Synchronization
- `resolveCanonicalKey(path)` ([ResourceRecoveryLog.java#L429-L453](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/resources/ResourceRecoveryLog.java#L429-L453)): chuẩn hóa `.`/`..` (`normalize()`), tìm ancestor sâu nhất tồn tại và gọi `toRealPath()` (giải quyết symlink/Windows 8.3 path dù file chưa tồn tại), chuẩn hóa chữ thường trên Windows.
- `acquirePathLock(canonicalKey)` (`L374-L399`): lưu `ConcurrentHashMap<String, WeakReference<ReentrantLock>>` trong `System.getProperties()`, dọn entry GC'd (`L380`), dùng vòng lặp `putIfAbsent`/`replace` CAS → **bảo đảm không bao giờ tạo 2 `ReentrantLock` sống song song cho cùng `canonicalKey`**, không leak bộ nhớ và không giữ tham chiếu `PluginClassLoader` (mỗi instance sống giữ strong ref `this.pathLock`).

### B. OS-level Locking
- Bên trong `pathLock`, `recordFailure()` mở `FileChannel` (`CREATE, WRITE`) và gọi `channel.tryLock()` (`L158`).
- `OverlappingFileLockException` (`L159-L165`) và `osLock == null` (`L166-L172`) đều bị từ chối fail-closed (trả `false`, giữ snapshot trong RAM). `osLock.release()` nằm trong `finally` (`L210-L217`) và `channel` đóng bằng `try-with-resources` (`L153`). Khi process crash, OS tự thu hồi `FileLock`.
- **Giới hạn ghi nhận (Multi-process):** Nếu một OS process khác giữ lock trên `resource_recovery.log`, instance hiện tại **fail-closed** (`return false`) thay vì block chờ — giữ snapshot an toàn trong `pendingRetrySaves` nhưng cần biết giới hạn này nếu có script ngoài mở khóa ghi file đồng thời.

---

## F. Lock Ordering Analysis

Đồ thị thứ tự khóa thực tế (đã kiểm chứng trên toàn bộ `DatabaseManager`, `ResourceManager`, `ResourceRecoveryLog`):

```text
1. DatabaseManager.connectionLock
     └── ResourceManager.attemptDeadLetterExportAndEvict() [từ recordFailureForSave trong supplyAsync]
           └── ResourceManager.deadLetterExportLock
                 ├── ResourceRecoveryLog.pathLock
                 │     └── FileChannel OS FileLock (recoveryFile)
                 └── pendingRetrySaves (ConcurrentHashMap bin lock, SAU khi nhả pathLock)

2. activeSessionEpochs (CHM bin lock) ──► activeEntries (CHM bin lock)

3. synchronized (ManagedEntry) ──► CharacterResources monitor
   (ResourceChangeListener gọi SAU khi thoát synchronized (ManagedEntry))

4. pendingRetrySaves.compute(...) ──► CHỈ tính toán trong RAM (0 disk I/O, 0 khóa ngoài)
```

**Kết luận Lock Ordering:** Đồ thị là **DAG có hướng không chu trình**. `ResourceRecoveryLog` không bao giờ gọi ngược vào `DatabaseManager` hay `ResourceManager`, và `pendingRetrySaves.compute()` không gọi `ResourceRecoveryLog`. **Không có lock inversion hoặc deadlock.**

---

## G. Regression Test Quality ([ResourcePostPatchSafetyTest.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/test/java/com/ashenrealms/rpg/ResourcePostPatchSafetyTest.java))

| Test | Finding | Failure được mô phỏng | Assertion chính | Phát hiện regression thật? |
|---|---|---|---|---|
| `d1InitializeRuntimeExceptionReleasesOwnership` (`L704`) | D1-F1 | `IllegalStateException` trong migration | Rethrow đúng `IllegalStateException`; `isOwnershipHeld()==false`; `.lock` không tồn tại; `dm2.initialize()` thành công | **Có** |
| `d1InitializeFailureDoesNotLeakConnectionOrFileLock` (`L745`) | D1-F1 | `AssertionError` trong migration | `closeCalled==true`; `isOwnershipHeld()==false`; `.lock` bị xóa; `dm2` insert được | **Có** |
| `d1InitializeCleanupFailureRemainsFailClosed` (`L792`) | D1-F1 | `IllegalStateException` + `close()` ném `SQLException` | `getSuppressed()` chứa lỗi close; `isOwnershipHeld()==true`; `dm2.initialize()` ném `SQLException` | **Có** |
| `d1DoubleInterruptedShutdownWhenIdleStillClosesConnection` (`L838`) | D1-F2 | Interrupt trước & trong `preCloseFlush` lúc idle | `res.interrupted()==true`; `res.connectionClosedCleanly()==true`; `isConnectionClosed()==true`; interrupt flag giữ nguyên; `dm2` mở được | **Có** |
| `d1InterruptedShutdownWithActiveWorkerUsesDeferredClose` (`L866`) | D1-F2 | Worker giữ lock + interrupt lúc shutdown | `res.interrupted()==true`; `connectionClosedCleanly()==false`; nhả worker → latch deferred close nổ → `isConnectionClosed()==true` | **Có** |
| `d1InterruptedShutdownNeverReleasesOwnershipEarly` (`L923`) | D1-F2 | Worker giữ lock + interrupt lúc shutdown | Trước nhả worker `dm2` bị reject (`SQLException`); sau deferred close `dm2` thành công | **Có** |
| `c1RollbackFailurePoisonsRecoveryLog` (`L974`) | C1-F1 | Append ghi rác rồi ném `IOException` + `truncate` ném `IOException` | Trả `false`; `isPoisoned()==true`; `poisonReason` chứa cả 2 lỗi; dòng 0 nguyên vẹn & valid CRC | **Có** |
| `c1PoisonedRecoveryLogRejectsSubsequentAppend` (`L1006`) | C1-F1 | Ghi sau khi poisoned (cùng & khác instance) | Cả `log` và `secondInstance` trả `false`; file size không đổi; `verifyAndClearPoisonIfFileIntact()==false` | **Có** |
| `c1PoisonedLogNeverEvictsPendingSnapshot` (`L1039`) | C1-F1 | DB fail + recovery log poisoned | `hasPendingRetry==true`; `isPendingRetryExhausted==true`; `lastDeadLetteredVersion==0`; reconnect nhận `38.0` HP | **Có** |
| `c1RecoveryLogRemainsUsableAfterSuccessfulRollback` (`L1086`) | C1-F1 | Ghi dở + `IOException`, rollback thật thành công | `isPoisoned()==false`; size quay về đúng `sizeAfterFirst`; ghi tiếp #3 thành công, 2 dòng valid CRC | **Có** |
| `c1TwoInstancesSameCanonicalPathSerializeWrites` (`L1122`) | C1-F2 | 2 instance (`shared.log` vs `sub/../shared.log`) | `assertSame(pathLock)`; `t2` bị xếp hàng `hasQueuedThread(t2)==true`; cả 2 dòng valid CRC | **Có** |
| `c1TwoInstancesConcurrentAppendMaintainsValidRecords` (`L1187`) | C1-F2 | 8 threads trên 2 instance cùng path × 10 appends | Đúng `80` dòng, không mất/ghi đè, 80/80 valid CRC & đủ UUID | **Có** |
| `c1TwoInstancesNeverRollbackEachOthersRecords` (`L1242`) | C1-F2 | `log1` ghi dở giữa chừng, `log2` chạy song song, `log1` rollback | `log2` xếp hàng chờ `log1` rollback xong rồi ghi; 2 dòng valid CRC | **Có** |
| `c1DifferentPathsDoNotShareUnnecessaryLock` (`L1302`) | C1-F2 | `logA` giữ lock trên `a.log`, `logB` ghi `b.log` | `assertNotSame(pathLock)`; `logB` xong ngay khi `logA` còn dừng | **Có** |
| `c1ConcurrentAppendMultipleThreadsMaintainsExactCapAndValidCrc` (`L1345`) | C1 Reg | 12 threads × 10 appends vào cùng 1 instance có cap ~40 dòng | `actualSize <= capBytes`; `lines.size() == acceptedCount`; không trùng UUID; 100% valid CRC *(lưu ý: phạm vi 1 instance; multi-instance phủ ở `L1187`)* | **Có** (cho same-instance) |
| `c1NullRecoveryLogRetainsExhaustedSnapshot` (`L1422`) | C1 | `recoveryLog == null`, DB fail đến `maxAttempts` | `hasPendingRetry==true`; reconnect nhận `63.0` HP | **Có** |

---

## H. Mutation-oriented Coverage

| Giả định loại bỏ cơ chế | Test sẽ FAIL ngay lập tức | Ghi chú Coverage Gap |
|---|---|---|
| **1. Bỏ `Throwable` cleanup (`initialize`)** | `d1InitializeRuntimeExceptionReleasesOwnership`, `d1InitializeFailureDoesNotLeakConnectionOrFileLock` | Phủ đầy đủ. |
| **2. Bỏ interrupt fallback (`tryLock()` trong `shutdownWithFlush`)** | `d1DoubleInterruptedShutdownWhenIdleStillClosesConnection` | Phủ đầy đủ. |
| **3. Bỏ poisoned state (`ResourceRecoveryLog`)** | `c1RollbackFailurePoisonsRecoveryLog`, `c1PoisonedRecoveryLogRejectsSubsequentAppend`, `c1PoisonedLogNeverEvictsPendingSnapshot` | Phủ đầy đủ. |
| **4. Bỏ canonical path lock (`acquirePathLock`)** | `c1TwoInstancesSameCanonicalPathSerializeWrites`, `c1TwoInstancesNeverRollbackEachOthersRecords`, `c1TwoInstancesConcurrentAppendMaintainsValidRecords` | Phủ đầy đủ. |
| **5. Bỏ OS `FileLock` (`channel.tryLock()`)** | **Không có test nào FAIL** | **Coverage Gap:** Các test chạy trong cùng 1 JVM nên `ReentrantLock pathLock` chặn trước khi mở `FileChannel`; chưa có test giữ OS `FileLock` ngoài để kích hoạt `OverlappingFileLockException` / `tryLock()==null`. |
| **6. Bỏ snapshot retention (`pendingRetrySaves`)** | `c1RecoveryLogExactCapDoesNotEvictPendingRetryRecord`, `c1PoisonedLogNeverEvictsPendingSnapshot`, `c1PlayerReconnectReceivesLatestPendingSnapshotWhenRecoveryLogFails`, `c1NullRecoveryLogRetainsExhaustedSnapshot` | Phủ đầy đủ. |
| **7. Bỏ CRC validation (`verifyRecordLine`)** | `c1RecoveryLogRejectsRecordThatWouldExceedMaxBytes` (`L346`), `c1RollbackFailurePoisonsRecoveryLog` (`L1002`), `c1PoisonedRecoveryLogRejectsSubsequentAppend` (`L1034`) | Phủ đầy đủ. |

---

## I. Static Safety Audit

Đã xác minh trực tiếp bằng đọc mã nguồn và công cụ tìm kiếm chỉ đọc:
1. Import `org.bukkit` / `io.papermc` trong `database/` và `resources/`: **0**.
2. I/O đồng bộ trên Main Thread: `executeSyncWithTimeout` chỉ gọi tại `CharacterManager.saveAllBlocking()` (`L379`) và `ResourceManager.saveAllBlocking()` (`L632`) trong `onDisable()`. Không phát sinh I/O đồng bộ mới trên Main Thread.
3. `Thread.sleep` trong `ResourcePostPatchSafetyTest.java`: **0**.
4. `@Disabled` / `assumeTrue` / `assumeFalse` trong toàn `src/test/`: **0**.
5. Gameplay, schema v2, migrations, Option A persistence, `CLAMP_CURRENT`, session epoch, version stale-save protection, durability-before-eviction: **không thay đổi ngoài mục tiêu hardening D1/C1**.
6. Live server & files: `server/plugins/AshenRPG.jar` (`SHA-256 = 00762C3F...24EDF2`), `server/plugins/AshenRPG/ashen_realms.db` (`61,440 bytes`, `LastWriteTime = 12/01/2026 23:04:05`), `resource_recovery.log` không tồn tại (`False`), `target/AshenRPG.jar` (`0BD61DEA...CBB4`) chưa deploy.

---

## J. Remaining Risks

1. **Chưa có kiểm thử runtime trên Paper 1.21.4 thực tế:** Các cơ chế `PaperPluginClassLoader`, `/reload`, Paper watchdog, shutdown thật khi có nhiều player online và Client **TEST D** / **TEST E** chưa được kiểm chứng trực tiếp trên server.
2. **OS `FileLock` trên `ResourceRecoveryLog` chưa có test đơn vị trực tiếp** (xem Mục H #5).
3. **Không có auto-replay `resource_recovery.log` khi startup:** Bản ghi dead-letter nằm an toàn trên đĩa với CRC32, nhưng việc khôi phục lại vào SQLite sau restart vẫn là thao tác thủ công.
4. **Giới hạn multi-process trên `resource_recovery.log`:** Nếu có process ngoài giữ lock file, plugin từ chối ghi (`fail-closed`) và giữ snapshot trong RAM.
5. **Process crash (`SIGKILL`) / Mất điện trước `force(true)` hoặc trước chu kỳ flush:** Giới hạn cố hữu của mô hình async write-behind `Option A`.

---

## K. Final Verdict

**`PASS WITH CONDITIONS`**

*(Không phát hiện lỗi `CRITICAL` hoặc `HIGH` trong D1/C1; toàn bộ bất biến ownership, deferred close, interrupt-safe shutdown, durability-before-eviction, poisoned fail-closed và canonical-path concurrency đều được chứng minh từ mã nguồn. Kết luận `PASS WITH CONDITIONS` do 2 điều kiện: chưa có kiểm thử runtime Paper 1.21.4 thực tế và thiếu test đơn vị cô lập cho OS `FileLock` nhánh `OverlappingFileLockException`/`tryLock()==null`.)*

---

## L. Runtime Test Recommendation

**`READY FOR CONTROLLED PAPER RUNTIME TEST`**

*(Đề xuất: cho phép deploy có kiểm soát bản `target/AshenRPG.jar` SHA-256 `0BD61DEA7119F7CF200C36937F2DBEDC99519225850BFD53753AD7ABC137CBB4` lên môi trường test Paper 1.21.4 để xác minh runtime + Client TEST D & TEST E trước khi đóng Milestone 2.1.)*
