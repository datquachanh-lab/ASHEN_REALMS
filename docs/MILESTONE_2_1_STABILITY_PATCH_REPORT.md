# MILESTONE 2.1 – STABILITY PATCH REPORT
## Gói vá D1 + A1 + A2 + B1 + C1

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.1 – Stat Foundation + Resource Foundation (SQLite Schema v2, Option A)  
**Ngày:** 2026-12-01  
**Môi trường build:** JDK 21.0.13 (Temurin), Apache Maven 3.10.2  

---

## A. Tổng quan

| Finding | Mức độ | Trạng thái |
|---|---|---|
| D1 – Shutdown & Database Worker | HIGH | **Đã sửa, đã xác minh bằng test** |
| A1 – Session Epoch TOCTOU | MEDIUM | **Đã sửa, đã xác minh bằng test** |
| A2 – Fallback không an toàn khi Join | MEDIUM | **Đã sửa, đã xác minh bằng test** |
| B1 – Mutation/Version không nguyên tử | MEDIUM | **Đã sửa, đã xác minh bằng test** |
| C1 – Retry không backoff/giới hạn | MEDIUM | **Đã sửa, đã xác minh bằng test** |

**Chưa sửa (ngoài phạm vi gói này):** B2, E1, E2, A3, G1, G2 (xem Mục F).

**Rủi ro còn tồn tại:**
1. **Chưa kiểm thử runtime trên Paper:** JAR mới (`target/AshenRPG.jar`, SHA-256 `6B129A67…3660F`) **chưa được deploy**. Toàn bộ bằng chứng hiện tại là unit/integration test trên SQLite tạm.
2. **Khi worker treo quá hạn:** `shutdownWithFlush` **cố ý bỏ qua** `connection.close()` (để không block Main Thread). Connection được giải phóng khi JVM thoát; SQLite WAL sẽ tự checkpoint ở lần mở tiếp theo. Kết quả shutdown được báo là **không sạch** (`connectionClosedCleanly=false`).
3. **`CharacterManager.saveAllBlocking()`** nay trả về `boolean` và giữ cache khi lỗi, nhưng **không** ghi recovery log cho dữ liệu nhân vật (gói vá chỉ bao phủ tài nguyên theo yêu cầu).
4. **Recovery log giới hạn 5 MB.** Khi vượt cap, các bản ghi tiếp theo chỉ còn trong server log (mức SEVERE) — có cảnh báo một lần.

---

## B. Danh sách file thay đổi

| Đường dẫn | Loại | Lý do & nội dung |
|---|---|---|
| `src/main/java/com/ashenrealms/rpg/database/ShutdownResult.java` | Mới | (D1) Record kết quả shutdown: `workerTerminatedCleanly`, `interrupted`, `flushSucceeded`, `connectionClosedCleanly`, `failureSummary`; `isClean()` chỉ `true` khi cả 4 điều kiện đạt. |
| `src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java` | Sửa | (D1) Đổi `Object connectionLock` → `ReentrantLock`; mọi `lock()/tryLock()` có `unlock()` trong `finally`. Thêm `executeSyncWithTimeout(...)` dùng `tryLock(timeout)`. `shutdownWithFlush` trả `ShutdownResult`, kiểm tra **cả hai** `awaitTermination`, xử lý `InterruptedException` (khôi phục cờ interrupt), fast-fail khi worker treo còn giữ lock, đóng connection bằng `tryLock` có timeout. Thêm hook test `setConnectionCloseActionForTest`. Giữ nguyên overload cũ (`shutdown()` nay trả `ShutdownResult`). |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceRecoveryLog.java` | Mới | (D1, C1) Ghi append-only `resource_recovery.log` (cap 5 MB) với UUID, HP, MP, STA, Poise, version, updatedAt, attempts, firstFailedAt, reason. Không bao giờ ném exception; lỗi I/O phụ không che lỗi DB gốc. |
| `src/main/java/com/ashenrealms/rpg/resources/RetryPolicy.java` | Mới | (C1) Backoff 5s → ×2 → tối đa 15 phút, tối đa 10 lần. |
| `src/main/java/com/ashenrealms/rpg/resources/PendingRetryRecord.java` | Mới | (C1) Metadata retry: `attemptCount`, `firstFailedAt`, `nextRetryAt`, `lastFailureReason`. |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceManager.java` | Sửa | (A1) Cài/xóa session qua `ConcurrentHashMap.compute/computeIfPresent` trên `activeSessionEpochs`. (B1) Mutation + tăng version + snapshot cùng ranh giới `synchronized (entry)`; listener gọi sau khi nhả lock. (C1) Retry metadata, backoff, dead-letter, cô lập lỗi từng UUID trong batch. (D1) `saveAllBlocking()` trả `boolean`, dùng `executeSyncWithTimeout`, **không xóa state khi lỗi**, xuất recovery record. Inject `Clock`. Thêm hook test public. Giữ nguyên các constructor cũ. |
| `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java` | Sửa | (D1) `saveAllBlocking()` trả `boolean`, dùng `executeSyncWithTimeout`, chỉ xóa cache khi flush thành công. |
| `src/main/java/com/ashenrealms/rpg/listeners/PlayerConnectionListener.java` | Sửa | (A2) Xóa fallback `syncStatsAndResources` → `initializeOrSync`. Thêm `completeJoinAsync(...)` trả `JoinLoadResult` (`LOADED`, `NEW_PLAYER_PRE_RACE`, `SESSION_INVALIDATED`, `LOAD_FAILED`). Lỗi load → báo lỗi rõ ràng, không tạo entry. |
| `src/main/java/com/ashenrealms/rpg/AshenRPG.java` | Sửa | (D1) Khởi tạo `ResourceRecoveryLog`; `onDisable()` chỉ log `"disabled cleanly"` khi `ShutdownResult.isClean()`; nếu không, log SEVERE kèm nguyên nhân; chỉ `clearAll()` tài nguyên khi flush thành công. |
| `src/test/java/com/ashenrealms/rpg/ResourcePersistenceStabilityTest.java` | Mới | 26 test cho D1/A1/A2/B1/C1. |
| `src/test/java/com/ashenrealms/rpg/Milestone21IntegrationTest.java` | Sửa | Lambda shutdown nay trả `boolean`; **bổ sung** assert `isClean()` (làm test chặt hơn). |
| `src/test/java/com/ashenrealms/rpg/ResourcePersistenceTest.java` | Sửa | Xem lưu ý minh bạch dưới đây. |

> [!IMPORTANT]
> **Lưu ý minh bạch về test cũ `ResourcePersistenceTest.databaseWriteFailureKeepsDirtyStateAndRetries`:** Sau khi áp dụng C1, retry **không được phép** chạy trước `nextRetryAt` (yêu cầu bắt buộc 9.3). Test cũ gọi `flushDirtyAsync()` ngay lập tức nên thất bại (`expected 1 but was 0`). Đã sửa test bằng cách inject `Clock` giả và tiến đồng hồ đúng 5 giây (backoff đầu tiên) trước lần flush. **Mọi assertion gốc được giữ nguyên** (ghi 1 bản, xóa pending retry, HP lưu đúng 55.0). Không có test nào bị xóa, `@Disabled` hay bỏ assertion. Đề nghị chủ dự án xác nhận thay đổi này.

**Không thay đổi:** `pom.xml`, YAML config, `MASTER_BLUEPRINT.md`, schema, migration, Race/Class, công thức Stat, Option A, `CLAMP_CURRENT`, permission, command.

---

## C. Xác minh từng Finding

### D1 – Shutdown & Database Worker (HIGH)

- **Vấn đề ban đầu:** Bỏ qua kết quả `awaitTermination(2s)`; `synchronized (connectionLock)` không timeout có thể treo Main Thread; `saveAllBlocking()` nuốt `SQLException` rồi `clearAll()`; `onDisable()` luôn log `"disabled cleanly"`.
- **Nguyên nhân gốc:** Không có kênh trả kết quả shutdown; lock nội tại không hỗ trợ timeout; flush coi lỗi như thành công.
- **Phương án sửa:** `ReentrantLock` + `tryLock(timeout)`; `ShutdownResult`; nếu worker treo vẫn giữ lock thì flush và close **fail-fast** thay vì chờ; snapshot thất bại được giữ trong bộ nhớ **và** ghi `resource_recovery.log`; `onDisable()` log theo kết quả thật.
- **Tests (8/8 PASS):**
  - `d1NormalShutdownFlushesDirtyResourcesAndReportsClean`
  - `d1WorkerTimeoutReportsFailureAndExportsRecoverySnapshot`
  - `d1InterruptedShutdownReportsFailureAndPreservesInterruptFlag`
  - `d1WorkerHoldingConnectionLockDoesNotBlockMainThreadIndefinitely` (assert trả về < 2000 ms)
  - `d1SaveAllBlockingSqlExceptionPreservesStateAndWritesRecoveryLog`
  - `d1ConnectionCloseFailureReportsNotClean`
  - `d1ShutdownResultIsNeverCleanIfAnyMandatoryStepFails`
  - `d1RecoveryFileWriteFailureDoesNotMaskDatabaseErrorAndLeavesRecordSafe`
- **Bằng chứng:** Lần chạy đầu, test lock-blocked **FAIL** (shutdown mất ≥ 2 s vì flush vẫn chờ lock 2 s). Đã sửa bằng fast-fail khi worker timeout còn giữ lock, chạy lại PASS.

### A1 – Session Epoch TOCTOU (MEDIUM)

- **Vấn đề ban đầu:** Worker kiểm tra epoch rồi mới `activeEntries.put`; logout có thể chen giữa → entry mồ côi.
- **Nguyên nhân gốc:** Check và put là hai thao tác tách rời trên hai map.
- **Phương án sửa:** Cài entry trong `activeSessionEpochs.computeIfPresent` (chỉ khi epoch khớp); logout xóa epoch + entry trong `activeSessionEpochs.compute`. Không có I/O trong callback; không giữ lock object theo UUID.
- **Tests (2/2 PASS, dùng `CountDownLatch`, không `Thread.sleep`):**
  - `a1LogoutDuringAsyncLoadLeavesZeroOrphanedEntries`
  - `a1RapidLogoutAndReloginPreservesNewestSessionAndBlocksOldCallback`

### A2 – Fallback không an toàn khi Join (MEDIUM)

- **Vấn đề ban đầu:** Nếu load tài nguyên thất bại, listener gọi `initializeOrSync` → entry đầy tài nguyên với `persistedCharacter=false` → thay đổi không bao giờ được lưu.
- **Phương án sửa:** Xóa fallback. `completeJoinAsync` phân loại kết quả; `LOAD_FAILED` → log SEVERE + thông báo tiếng Việt, **không tạo entry**, `consume/restore` trả `RESOURCE_NOT_FOUND`. Người chơi chưa chọn Race giữ nguyên hành vi cũ. Reconnect sau khi DB phục hồi load lại bình thường.
- **Tests (5/5 PASS):**
  - `a2ExistingCharacterLoadsAndRestoresPersistedResources`
  - `a2ExistingCharacterDbFailureBlocksFallbackAndDisallowsMutations`
  - `a2SessionInvalidatedMidJoinLeavesNoActiveResourceSession`
  - `a2BrandNewPlayerWithoutRaceGetsNewPreRaceOutcomeWithoutTouchingDb`
  - `a2DatabaseRecoveryAllowsReconnectAfterPreviousJoinFailure`

### B1 – Mutation/Version không nguyên tử (MEDIUM)

- **Vấn đề ban đầu:** `CharacterResources` và `ManagedEntry` dùng hai monitor khác nhau → snapshot có thể thấy giá trị mới với version cũ.
- **Phương án sửa:** Chính sách khóa (ghi trong Javadoc): luôn lấy `synchronized (entry)` **trước** monitor của `CharacterResources`. `consume`, `restore`, `setMax`, `syncMaxResources`, `markPersistedAndSaveAsync` và `snapshotIfDirty` đều qua ranh giới này. Version chỉ tăng khi thao tác thành công và thật sự thay đổi `current`. Listener chạy sau khi nhả lock (tránh nested-lock deadlock).
- **Tests (3/3 PASS):**
  - `b1ConcurrentSnapshotCannotObserveNewResourceWithOldVersion` (hook dừng giữa mutation và tăng version, snapshot đồng thời bị chặn cho đến khi version mới được ghi)
  - `b1NewerMutationRemainsDirtyAfterOlderSnapshotCommits`
  - `b1FailedConsumeRestoreOrUnchangedSetMaxNeverAdvancesVersion`

### C1 – Retry Backoff & Dead-letter (MEDIUM)

- **Vấn đề ban đầu:** `pendingRetrySaves` retry vô hạn mỗi 30 s, spam log, giữ UUID offline vĩnh viễn.
- **Phương án sửa:** `PendingRetryRecord` + `RetryPolicy` (5 s, ×2, tối đa 15 phút, 10 lần). Không retry trước `nextRetryAt`. Snapshot online mới hơn vượt qua backoff của bản offline cũ. Batch lỗi được tách ra commit từng UUID để UUID khỏe vẫn lưu được. Hết lượt retry → ghi `resource_recovery.log` rồi mới loại khỏi bộ nhớ.
- **Tests (8/8 PASS, dùng `Clock` giả, không chờ thực tế):**
  - `c1DoesNotRetryBeforeNextRetryAt`
  - `c1ExponentialBackoffAndMaxDelayCap`
  - `c1StopsRetryingAfterMaxAttemptsAndExportsToDeadLetter`
  - `c1RecoveryRecordContainsUuidResourcesVersionTimestampAttemptsAndReason`
  - `c1NewerSnapshotReplacesOlderPendingRetryRecord`
  - `c1SuccessfulRetryRemovesPendingRecord`
  - `c1SingleFailingUuidNeverBlocksOtherPlayersInSameFlushBatch`
  - `c1OnlineMutationSupersedesOlderOfflineRetryBackoffAndSavesImmediately`

---

## D. Kết quả kiểm thử

| Hạng mục | Kết quả |
|---|---|
| `mvn clean test` | **BUILD SUCCESS** — `Tests run: 77, Failures: 0, Errors: 0, Skipped: 0` |
| `mvn clean package` | **BUILD SUCCESS** (11.226 s) — `Tests run: 77, Failures: 0, Errors: 0, Skipped: 0` |
| Chạy lại `ResourcePersistenceStabilityTest` 3 lần (kiểm tra flaky) | 3/3 exit code 0 |
| Test cũ (51) | 51/51 PASS (gồm 1 test đã điều chỉnh clock, xem Mục B) |
| Test mới (26) | 26/26 PASS |
| `@Disabled` / `assume*` trong test | 0 |
| Schema v2 / migration v1→v2 | PASS (`DatabaseAndRepositoryTest`, `ResourcePersistenceTest.migrationV1ToV2PreservesExistingMilestone1Records`, `Milestone21IntegrationTest`) |
| Option A persistence (12 test cũ) | 12/12 PASS |
| Bukkit import trong `resources/`, `database/` | 0 |
| `synchronized` còn sót trong `DatabaseManager` | 0 (mọi truy cập connection qua `ReentrantLock`) |
| Artifact `target/AshenRPG.jar` | 14,494,277 bytes, SHA-256 `6B129A67882DC7478B134AE02B49BDE4B3228B8E13759C007DCAF33BBEC3660F`, 67 class plugin, 0 class Paper/Bukkit/Kyori, có `org/sqlite/JDBC.class` |

**Lịch sử thất bại trong quá trình làm (không che giấu):**
1. Lỗi compile do hook test để package-private → đổi sang public.
2. Lỗi compile do `InterruptedException` chưa bắt trong một test → sửa test.
3. `d1WorkerHoldingConnectionLockDoesNotBlockMainThreadIndefinitely` FAIL (≥ 2 s) → sửa production code (fast-fail khi worker treo giữ lock, flush dùng timeout của shutdown).
4. `databaseWriteFailureKeepsDirtyStateAndRetries` FAIL do backoff mới → điều chỉnh clock trong test (Mục B).

---

## E. Đánh giá an toàn dữ liệu

| Hạng mục | Kết quả |
|---|---|
| Database live bị đụng tới? | **Không.** SHA-256 `server/plugins/AshenRPG/ashen_realms.db` trước và sau = `2A38EF97…09BBC6` |
| JAR live bị thay? | **Không.** `server/plugins/AshenRPG.jar` = `00762C3F…24EDF2` (không đổi) |
| `server.properties` / `MASTER_BLUEPRINT.md` | Không đổi (SHA-256 khớp baseline) |
| Dữ liệu người chơi cũ | Bảo toàn: `Admin` (high_elf/arcanist/L1/tutorial=1), `Test1` (drakari/None/L1/tutorial=0); `character_resources` Admin = (80.0, 40.0, 75.0, 40.0) |
| Schema live | v2, `PRAGMA integrity_check = ok` |
| Snapshot chưa lưu | Không có — live `resource_recovery.log` chưa tồn tại (plugin mới chưa deploy) |
| Fault injection | Chỉ trên SQLite tạm trong `@TempDir` |

**Cơ chế recovery/dead-letter:**
- File: `plugins/AshenRPG/resource_recovery.log` (append-only, tối đa 5 MB).
- Mỗi dòng: `recordedAt`, `source` (`SHUTDOWN_FAILURE`, `PERIODIC_FLUSH_RETRY_EXHAUSTED`, `SINGLE_SAVE_RETRY_EXHAUSTED`, `INITIAL_SAVE_RETRY_EXHAUSTED`, `LOGOUT_RETRY_EXHAUSTED`), `uuid`, `hp`, `mp`, `sta`, `poise`, `version`, `updatedAt`, `attempts`, `firstFailedAt`, `reason`.
- Mỗi bản ghi đồng thời được log SEVERE vào server log.
- Khi shutdown thất bại, snapshot vẫn được giữ trong bộ nhớ cho đến khi process kết thúc.

> [!NOTE]
> Paper server từ TEST C vẫn đang chạy (PID 7704) với **JAR cũ**. Gói vá này không start/stop/deploy gì lên server.

---

## F. Công việc còn lại

- **B2** – `commitBatchLatest` đánh dấu commit cả row bị skip; `lastCommittedVersionByUuid` không bounded.
- **E1** – `flushDirtyAsync` chưa có coalescing guard (`flushInFlight`).
- **E2** – `StatConfig.readIntervalSeconds` ép `intValue()` trước khi kẹp (tràn số).
- **A3** – `GuiManager.handleClassClick` gọi save thừa; `recalculateAndSyncResources` là dead code.
- **G1** – `StatManager.recalculate` chạy trên `ashen-db-worker` (bẫy cho M2.2+).
- **G2** – `setAutoCommit` trong `finally` có thể che exception gốc.
- **Client TEST D** – Resource Restore: NOT TESTED.
- **Client TEST E** – Multi-player Isolation: NOT TESTED.
- **Paper runtime test cho JAR mới:** NOT TESTED (cần sự cho phép deploy).
- **Xác nhận của chủ dự án** về điều chỉnh clock trong test cũ (Mục B).

---

## G. Trạng thái cuối cùng

### **PATCH PASS**

Cả 5 Finding bắt buộc (D1, A1, A2, B1, C1) đã được sửa và mỗi Finding có test tự động riêng đều PASS (26/26), không làm hỏng 51 test hiện có (77/77 PASS), không đụng database/JAR/server live.

Trạng thái này **chỉ ở mức mã nguồn và kiểm thử tự động**. Gói vá **chưa** được kiểm chứng runtime trên Paper 1.21.4. **Milestone 2.1 chưa được đánh dấu hoàn thành.**
