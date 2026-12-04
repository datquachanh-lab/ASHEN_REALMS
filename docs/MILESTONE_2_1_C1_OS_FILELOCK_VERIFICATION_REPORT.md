# MILESTONE 2.1 – C1 OS FILELOCK VERIFICATION REPORT
## C1-F2 Targeted Regression & Runtime Readiness

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.1 – Stat Foundation + Resource Foundation (SQLite Schema v2, Option A)  
**Ngày:** 2026-12-02  
**Môi trường build:** JDK 21.0.13 (Eclipse Adoptium Temurin), Apache Maven 3.10.2  

---

## A. Executive Summary

- **Mục tiêu:** Đóng coverage gap về OS-level `FileLock` contention đã được chỉ ra trong `MILESTONE_2_1_POST_HARDENING_VERIFICATION_REPORT.md` trước khi bước vào kiểm thử runtime trên Paper 1.21.4.
- **Kết quả kiểm chứng trực tiếp:**
  - **`OverlappingFileLockException` (same-JVM contention):** Đã tái hiện trực tiếp giữa `FileChannel` ngoài và `ResourceRecoveryLog.recordFailure()`. Xác nhận `ResourceRecoveryLog` bắt `OverlappingFileLockException`, trả `false` (fail-closed), không poison file, không làm hỏng lock của channel thứ 1, và `ResourceManager` giữ nguyên snapshot trong `pendingRetrySaves`. Sau khi nhả lock, lần ghi tiếp theo thành công với CRC32 hợp lệ.
  - **`tryLock() == null` (cross-process contention giữa 2 JVM riêng biệt):** Đã tái hiện trực tiếp bằng **Process A** và **Process B** (`RecoveryLockHelperMain`) trên Windows. Khi Process A giữ exclusive `FileLock`, `tryLock()` của Process B trả `null`, từ chối ghi fail-closed (`RESULT:false:POISONED=false`), không làm hỏng/truncate dòng của Process A. Sau khi Process A release, Process B acquire lock thành công và append dòng thứ 2 đạt `verifyRecordLine() == true`.
  - **Fail-closed I/O:** Kiểm chứng thành công cả `tryLock()` ném `IOException` (qua test seam `TryLockActionForTest`) lẫn `FileChannel.open()` ném `IOException`.
- **Full Regression & Build:** **110/110** tests PASS (`mvn clean test`, `mvn clean package`), **3/3** lượt chạy lặp chống flaky PASS.
- **Final Verdict:** **`PASS`**
- **Runtime Recommendation:** **`READY FOR CONTROLLED PAPER RUNTIME TEST`**

---

## B. OS FileLock Architecture (`ResourceRecoveryLog.java`)

1. **Phân lớp bảo vệ 2 tầng:**
   - **Tầng 1 (JVM-wide):** `pathLock` (`ReentrantLock` chia sẻ theo canonical path qua `WeakReference` trong `System.getProperties()`) tuần tự hóa mọi thread và mọi instance `ResourceRecoveryLog` trong cùng JVM.
   - **Tầng 2 (OS-level):** Bên trong `pathLock`, `recordFailure()` ([ResourceRecoveryLog.java#L153-L218](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/resources/ResourceRecoveryLog.java#L153-L218)) mở `FileChannel` (`CREATE, WRITE`) và gọi `tryLockActionForTest.tryLock(channel)` (mặc định `FileChannel::tryLock`):
     - Nếu cùng JVM có một `FileChannel` ngoài (không đi qua `ResourceRecoveryLog`) đang giữ lock trên file → `OverlappingFileLockException` bị bắt ở `L164`, log `SEVERE`, trả `false`.
     - Nếu một OS process khác giữ lock trên file → `tryLock()` trả `null` ở `L171`, log `SEVERE`, trả `false`.
     - Nếu hệ thống tập tin ném `IOException` khi mở channel hoặc gọi `tryLock()` → bắt ở `L224`, log `SEVERE`, trả `false`.
   - `osLock.release()` luôn chạy trong `finally` (`L215-L221`) trước khi `try-with-resources` đóng `FileChannel`.
2. **Test seam tối thiểu đã bổ sung:**
   - Thêm `@FunctionalInterface TryLockActionForTest` + `setTryLockActionForTest(...)` trong [ResourceRecoveryLog.java#L51-L54](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/resources/ResourceRecoveryLog.java#L51-L54) (mặc định `FileChannel::tryLock`, không thay đổi logic production).

---

## C. `OverlappingFileLockException` Test

- **Test:** `ResourcePostPatchSafetyTest.c1SameJvmOverlappingFileLockExceptionFailsClosedWithoutCorruptingLock` ([ResourcePostPatchSafetyTest.java#L1462-L1529](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/test/java/com/ashenrealms/rpg/ResourcePostPatchSafetyTest.java#L1462-L1529))
- **Kịch bản & Kết quả (`PASS`):**
  1. Ghi trước 1 bản ghi hợp lệ (`uSeed`) bằng `seedLog`.
  2. Mở `externalChannel` + `externalLock = externalChannel.lock()` trong cùng JVM (bỏ qua `ReentrantLock` của `ResourceRecoveryLog`).
  3. `ResourceManager` hết retry (`maxAttempts = 2`) và gọi `targetLog.recordFailure(...)` → kích hoạt **`OverlappingFileLockException`** thật từ JDK `FileChannel.tryLock()`.
  4. Xác minh:
     - `externalLock.isValid() == true` (lock của channel thứ nhất không bị mất).
     - `targetLog.isPoisoned() == false` (contention không poison file).
     - `resMgr.hasPendingRetry(uPlayer) == true`, `isPendingRetryExhausted(uPlayer) == true`, `lastDeadLetteredVersion == 0L`, HP `58.0` được giữ trong `pendingRetrySaves`.
     - File vẫn chỉ có đúng 1 dòng của `uSeed`, kích thước không đổi, `verifyRecordLine() == true`.
  5. Sau khi đóng `externalLock`/`externalChannel` và tiến đồng hồ qua `maxDelayMillis`, `resMgr.flushDirtyAsync()` export thành công dòng thứ 2 (`uPlayer`, `hp=58.0`), cả 2 dòng đạt `verifyRecordLine() == true`.

---

## D. Cross-process `tryLock() == null` Contention Test

- **Helper:** [RecoveryLockHelperMain.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/test/java/com/ashenrealms/rpg/RecoveryLockHelperMain.java)
- **Test:** `ResourcePostPatchSafetyTest.c1CrossProcessTryLockNullPreventsAppendAndSucceedsAfterRelease` ([ResourcePostPatchSafetyTest.java#L1531-L1606](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/test/java/com/ashenrealms/rpg/ResourcePostPatchSafetyTest.java#L1531-L1606))
- **Giao thức đồng bộ (0 `Thread.sleep`, dùng `stdin`/`stdout` pipe + timeout 10s + `finally destroyForcibly`):**
  1. **Process A** (`HOLD_LOCK`) ghi 1 dòng `seedUuid` có CRC32 hợp lệ, mở `FileChannel` + `channel.lock()`, xuất `"LOCKED:true"` qua `stdout`.
  2. **Process B** (`TRY_APPEND`) nhận lệnh `"ATTEMPT"`, gọi `ResourceRecoveryLog.recordFailure(...)` trên cùng file → OS `channel.tryLock()` trả `null` → xuất **`"RESULT:false:POISONED=false"`**; kích thước file giữ nguyên bằng kích thước lúc Process A khóa.
  3. Test gửi `"RELEASE"` cho Process A → Process A nhả `FileLock`, đóng channel, xuất `"RELEASED"` và thoát với exit code `0`.
  4. Test gửi `"ATTEMPT"` lần 2 cho Process B → Process B acquire `FileLock` thành công, xuất **`"RESULT:true:POISONED=false"`** và thoát với exit code `0`.
  5. Test xác minh file cuối cùng có đúng **2 dòng** (`seedUuid` và `appendUuid`), cả 2 đều đạt `ResourceRecoveryLog.verifyRecordLine() == true`.

---

## E. Fail-closed Assessment

| Điểm lỗi mô phỏng | Test tương ứng | Kết quả | Phân biệt hành vi |
|---|---|---|---|
| **1. `OverlappingFileLockException`** | `c1SameJvmOverlappingFileLockExceptionFailsClosedWithoutCorruptingLock` | **PASS** | Không ghi, không poison, không mất lock ngoài, giữ snapshot trong `pendingRetrySaves`. |
| **2. Cross-process `tryLock() == null`** | `c1CrossProcessTryLockNullPreventsAppendAndSucceedsAfterRelease` | **PASS** | Không append, không truncate dữ liệu Process A, không poison, thử lại thành công sau release. |
| **3. `tryLock()` ném `IOException`** | `c1TryLockIoExceptionFailsClosedWithoutPoisoningOrEvicting` | **PASS** | Không poison, giữ snapshot `69.0` HP trong `pendingRetrySaves`; khi lock I/O phục hồi thì export thành công. |
| **4. `FileChannel.open()` thất bại** | `c1FileChannelOpenFailureFailsClosedWithoutPoisoning` | **PASS** | Parent path là file thường → không poison, giữ snapshot `81.0` HP trong `pendingRetrySaves`. |
| **5. Append `IOException` (rollback OK vs rollback fail)** | `c1RecoveryLogRemainsUsableAfterSuccessfulRollback`, `c1RollbackFailurePoisonsRecoveryLog` | **PASS** | Chỉ rollback thất bại mới đánh dấu **POISONED**; lỗi khóa/mở file tách biệt hoàn toàn với lỗi rollback. |
| **6. `osLock.release()` / `channel.close()`** | Code review `ResourceRecoveryLog.java:215-228` | **An toàn** | `osLock.release()` chạy trong `finally` (không che dữ liệu đã `force(true)`); `channel.close()` lỗi được bắt ở `catch (IOException)` và trả `false` fail-closed. |

---

## F. Regression Test Results & Build Artifact

- **`mvn clean test` (JDK 21):** `Tests run: 110, Failures: 0, Errors: 0, Skipped: 0`, **`BUILD SUCCESS`** (`11.373 s`) — gồm **106** test trước đó + **4** test OS FileLock mới (`ResourcePostPatchSafetyTest`: **33/33 PASS**).
- **Kiểm tra lặp chống flaky (3 lần liên tiếp):** `-Dtest=ResourcePostPatchSafetyTest,ResourcePersistenceStabilityTest test` → **3/3 PASS** (`exit code = 0`).
- **`mvn clean package` (JDK 21):** `Tests run: 110, Failures: 0, Errors: 0, Skipped: 0`, **`BUILD SUCCESS`** (`13.792 s`).

### Built JAR vs Live JAR
- **Built JAR (`target/AshenRPG.jar`):** `14,509,381 bytes`, SHA-256 `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` (`70` plugin classes, có `org/sqlite/JDBC.class`, `0` Paper/Bukkit/Kyori shaded).
- **Live JAR (`server/plugins/AshenRPG.jar`):** `14,473,968 bytes`, SHA-256 `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` *(không thay đổi)*.

---

## G. Static Safety Audit

- Import `org.bukkit` / `io.papermc` trong `database/` và `resources/`: **0**.
- Lời gọi thực thi `Thread.sleep(...)` trong `ResourcePostPatchSafetyTest.java` & `RecoveryLockHelperMain.java`: **0** *(chỉ có chữ `Thread.sleep` trong câu Javadoc của `RecoveryLockHelperMain`)*.
- `@Disabled` / `assumeTrue` / `assumeFalse` trong toàn `src/test/`: **0**.
- Live server & data: `server/plugins/AshenRPG/ashen_realms.db` (`61,440 bytes`, `LastWriteTime = 12/01/2026 23:04:05`), `resource_recovery.log` (`False`), `server.properties` (`16A916B7...9413A9`), `MASTER_BLUEPRINT.md` (`34DE40C1...1E9AE1`), schema v2 và YAML configs đều không thay đổi.

---

## H. Remaining Limitations

1. **Chưa kiểm thử runtime thực tế trên Paper 1.21.4:** Toàn bộ kiểm chứng hiện tại chạy trên JDK 21 + SQLite tạm + 2-JVM process test; chưa deploy và chưa kiểm thử trực tiếp trên Paper server (Client **TEST D** và **TEST E** chưa thực hiện).
2. **Chưa có auto-replay `resource_recovery.log` khi startup:** Khôi phục từ recovery file sau restart vẫn là thao tác thủ công.
3. **Các finding ngoài phạm vi D1/C1:** `B2`, `E1`, `E2`, `A3`, `G1`, `G2` từ báo cáo review trước vẫn giữ nguyên phạm vi riêng.

---

## I. Final Verdict

### **`PASS`**

*(Cả `OverlappingFileLockException` trong cùng JVM lẫn cross-process `tryLock() == null` giữa 2 JVM process riêng biệt đều đã được tái hiện và kiểm chứng fail-closed an toàn; 110/110 tests PASS và 3/3 lượt kiểm tra lặp PASS.)*

---

## J. Runtime Recommendation

### **`READY FOR CONTROLLED PAPER RUNTIME TEST`**

*(Đề xuất bước tiếp theo: chờ chủ dự án phê duyệt triển khai có kiểm soát `target/AshenRPG.jar` SHA-256 `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` lên môi trường test Paper 1.21.4 để thực hiện kiểm thử runtime và Client **TEST D** / **TEST E**. Không tự ý deploy hoặc đóng Milestone 2.1.)*
