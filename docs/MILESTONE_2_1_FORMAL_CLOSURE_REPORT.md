# MILESTONE 2.1 – FORMAL CLOSURE REPORT
## ASHEN REALMS: THE ETERNAL TOWER

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.1 – Stat Foundation + Resource Foundation (SQLite Schema v2, Option A)  
**Ngày lập hồ sơ:** 2026-12-02  
**Trạng thái đóng:** Chờ chủ dự án review và phê duyệt chính thức *(không tự đóng thay người dùng)*

---

## A. Executive Decision

- **Final Verdict:** **`PASS`**
- **Closure Recommendation:** **`READY FOR FORMAL CLOSURE`**
- **Date:** `2026-12-02`
- **Scope:** `Milestone 2.1 – Stat Foundation + Resource Foundation (SQLite Schema v2, Option A)`, bao gồm hardening `D1` (Database Lifecycle & Deferred Close), `C1` (Resource Recovery Log), kiểm chứng OS-level `FileLock` (`C1-F2`), kiểm thử Paper `1.21.4` runtime độc lập (`test_runtime_server`), và kiểm chứng Minecraft client thực (**TEST D** & **TEST E**).

---

## B. Completed Scope

1. **D1 – Database Lifecycle & Deferred Close (`DatabaseManager.java`):**
   - `initialize()` xử lý cleanup đầy đủ cho `SQLException`, `RuntimeException`, `Error` (`Throwable`), bảo toàn exception gốc và gắn lỗi cleanup qua `addSuppressed(...)`.
   - `acquireOwnershipLocked()` áp dụng fail-closed giữa `.lock` OS-level và JVM registry (`System.getProperties()` chỉ chứa kiểu JDK bootstrap).
   - `shutdownWithFlush()` an toàn trước `InterruptedException` (gồm double-interrupt lúc idle), giữ nguyên trạng thái `closeRequested` cho deferred close khi worker còn giữ `connectionLock`, không double-close, không rò rỉ connection hoặc OS `.lock`.
2. **C1 – Resource Recovery Log (`ResourceRecoveryLog.java`, `ResourceManager.java`):**
   - Phân tách rollback thành công vs rollback thất bại; khi append + rollback cùng thất bại, ghi nhận trạng thái **POISONED** fail-closed trong JVM registry theo canonical path, không xóa/truncate dữ liệu hợp lệ cũ và không evict snapshot khỏi `pendingRetrySaves`.
   - Kiểm chứng CRC32 cho từng dòng qua `verifyRecordLine(...)` và công cụ thủ công không phá hủy `verifyAndClearPoisonIfFileIntact()`.
3. **OS FileLock & Canonical Path Contention (`C1-F2`):**
   - Tầng 1: `WeakReference<ReentrantLock>` chia sẻ toàn JVM theo `resolveCanonicalKey(path)`.
   - Tầng 2: `FileChannel.tryLock()` OS-level fail-closed cho cả `OverlappingFileLockException` (same-JVM) và `tryLock() == null` (cross-process 2-JVM test với `RecoveryLockHelperMain`).
4. **Controlled Paper 1.21.4 Runtime Test (`test_runtime_server`):**
   - Chạy độc lập trên `127.0.0.1:25566` (JDK `21.0.13.1`, Paper `1.21.4-232-12d8fe0`), 3/3 chu kỳ startup/shutdown sạch, áp dụng migration v1→v2 và giữ `PRAGMA integrity_check = ok`.
5. **Client TEST D – Resource Restore:**
   - Kiểm chứng trực tiếp với client `Admin` (`UUID: 40c73079-eb42-3445-9f3c-c31a5964a44a`, `Drakari`): consume/restore tài nguyên (`100/50/100/50` → `75/35/80/35`), logout/reconnect khôi phục đúng `75/35/80/35`, sau cập nhật `65/35/80/35` + graceful restart khôi phục đúng `65/35/80/35`, khớp 100% SQLite.
6. **Client TEST E – Multi-player Isolation:**
   - Kiểm chứng đồng thời 2 client riêng biệt `Admin` (`40c73079-eb42-3445-9f3c-c31a5964a44a`) và `Test1` (`4ce4a7ff-f9e7-32af-9c15-ad176dbecf5a`, `Umbrakin`): thay đổi độc lập, `Admin` logout trong khi `Test1` tiếp tục online và restore `+5 MP` (`45/15/55/20` → `45/20/55/20`), `Admin` reconnect không lẫn dữ liệu, sau server restart cả hai giữ nguyên `65/35/80/35` (`Admin`) và `45/20/55/20` (`Test1`), `0` cross-player contamination.

---

## C. Evidence Matrix

| ID | Requirement | Evidence | Verdict |
|---|---|---|---|
| D1 | Database lifecycle | [MILESTONE_2_1_D1_C1_FINAL_HARDENING_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_D1_C1_FINAL_HARDENING_REPORT.md), [MILESTONE_2_1_POST_HARDENING_VERIFICATION_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_POST_HARDENING_VERIFICATION_REPORT.md) (`d1Initialize*`, `d1DoubleInterrupted*`, `d1InterruptedShutdown*`) | **PASS** |
| C1 | Recovery Log | [MILESTONE_2_1_D1_C1_FINAL_HARDENING_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_D1_C1_FINAL_HARDENING_REPORT.md), [MILESTONE_2_1_POST_HARDENING_VERIFICATION_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_POST_HARDENING_VERIFICATION_REPORT.md) (`c1RollbackFailure*`, `c1Poisoned*`, `c1TwoInstances*`, `c1ConcurrentAppend*`, `c1NullRecoveryLog*`); fault injection trên Paper runtime = `NOT TESTED` (`INFO-1`) | **PASS** *(unit/integration/audit)*; **NOT TESTED** *(runtime fault injection)* |
| C1-F2 | OS FileLock | [MILESTONE_2_1_C1_OS_FILELOCK_VERIFICATION_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_C1_OS_FILELOCK_VERIFICATION_REPORT.md) (4 test mới + `RecoveryLockHelperMain.java`, `ResourcePostPatchSafetyTest`: 33/33 PASS) | **PASS** |
| RT-01 | Paper startup | [MILESTONE_2_1_CONTROLLED_PAPER_RUNTIME_TEST_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_CONTROLLED_PAPER_RUNTIME_TEST_REPORT.md) (`Paper 1.21.4-232-12d8fe0`, JDK `21.0.13.1`, 3 chu kỳ + phiên client TEST D/E, 0 lỗi enable) | **PASS** |
| RT-02 | Graceful shutdown | [MILESTONE_2_1_CONTROLLED_PAPER_RUNTIME_TEST_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_CONTROLLED_PAPER_RUNTIME_TEST_REPORT.md) + `test_runtime_server/logs/latest.log` (`AshenRPG v1.0.0-SNAPSHOT disabled cleanly. Resources released.`, exit code `0`, `LOCK_EXISTS=False`, `WAL_EXISTS=False`) | **PASS** |
| RT-03 | Database integrity | Kiểm tra read-only `test_runtime_server/plugins/AshenRPG/ashen_realms.db`: `PRAGMA integrity_check = ok`, `schema_version = 2`, 6 bảng đầy đủ | **PASS** |
| TEST-D | Resource Restore | [MILESTONE_2_1_CONTROLLED_PAPER_RUNTIME_TEST_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_CONTROLLED_PAPER_RUNTIME_TEST_REPORT.md) mục F (`Admin` `100/50/100/50` → `75/35/80/35` → logout/reconnect → `65/35/80/35` → restart/reconnect khớp SQLite) | **PASS** |
| TEST-E | Multi-player Isolation | [MILESTONE_2_1_CONTROLLED_PAPER_RUNTIME_TEST_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_CONTROLLED_PAPER_RUNTIME_TEST_REPORT.md) mục G (`Admin` `40c73079...` & `Test1` `4ce4a7ff...` online song song, độc lập qua logout/reconnect & restart, `0` contamination) | **PASS** |
| BUILD | Maven regression | [MILESTONE_2_1_C1_OS_FILELOCK_VERIFICATION_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_C1_OS_FILELOCK_VERIFICATION_REPORT.md) mục F (`mvn clean test`: `110/110 PASS`; flakiness `-Dtest=ResourcePostPatchSafetyTest,ResourcePersistenceStabilityTest`: `3/3 PASS`; `mvn clean package`: `BUILD SUCCESS`; source timestamp không đổi sau build) | **PASS** |
| LIVE | Live integrity | Hash & metadata trực tiếp: `server/plugins/AshenRPG.jar` giữ SHA-256 `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`, `server/plugins/AshenRPG/ashen_realms.db` thuộc tiến trình live riêng và không bị đụng chạm | **PASS** |

---

## D. Quality Gates

- **Maven tests:** `110/110` PASS (`0` failures, `0` errors, `0` skipped across 13 suites).
- **Flakiness:** `3/3` lần chạy lặp liên tiếp (`ResourcePostPatchSafetyTest`, `ResourcePersistenceStabilityTest`) đạt PASS, `0` `Thread.sleep(...)` trong test safety mới.
- **Maven package:** `BUILD SUCCESS` tạo `target/AshenRPG.jar` với đầy đủ SQLite JDBC driver.
- **Runtime:** 3/3 chu kỳ startup/shutdown Paper `1.21.4` + phiên client thực **TEST D** / **TEST E** + post-restart verification hoàn tất với `0` exception và `0` AshenRPG/SQLite warning.
- **Database integrity:** `PRAGMA integrity_check = ok`, `schema_migrations = [v1, v2]`, không còn `.lock`, `-wal`, hoặc `resource_recovery.log` sau `stop`.
- **Player isolation:** 2 UUID tách biệt (`40c73079-eb42-3445-9f3c-c31a5964a44a` và `4ce4a7ff-f9e7-32af-9c15-ad176dbecf5a`), trạng thái SQLite khớp 100% hiển thị client của từng người chơi.

---

## E. Artifact Integrity

- **JAR name:** `target/AshenRPG.jar`
- **Size:** `14,509,381 bytes` (`LastWriteTime = 2026-12-02 02:31:54`)
- **SHA-256:** `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` *(khớp 100% với `test_runtime_server/plugins/AshenRPG.jar` và báo cáo trước)*
- **JAR composition:** `307` entries, `70` plugin classes (`com/ashenrealms/...`), có `org/sqlite/JDBC.class` + `55` thư viện native dưới `org/sqlite/native/`, `0` dependency bị shade sai thiết kế (`io/papermc/`, `org/bukkit/`, `net/kyori/`, `com/destroystokyo/` đều vắng mặt).
- **Java/Paper compatibility:** Biên dịch `--release 21` (JDK `21.0.13.1`), Paper API `1.21.4-R0.1-SNAPSHOT` (`provided`), kiểm chứng trực tiếp trên Paper `1.21.4-232-12d8fe0`.
- **Truy vết phiên bản candidate:** Bản 106 tests trước đó (`0BD61DEA7119F7CF200C36937F2DBEDC99519225850BFD53753AD7ABC137CBB4`, 69 classes) được bổ sung tối thiểu test seam `TryLockActionForTest` + 4 OS FileLock tests + `RecoveryLockHelperMain.java` để tạo candidate 110 tests hiện tại (`A824B8CD...34DB3E`, 70 classes); không có thay đổi source nào sau thời điểm build `2026-12-02 02:31:54`.

---

## F. Known Limitations

### INFO-1 – Recovery Log Runtime Fault Injection
- **Normal persistence path:** Runtime PASS.
- **Recovery Log hardening:** Unit/integration PASS.
- **OS FileLock contention:** PASS (same-JVM + 2-JVM process).
- **Recovery fault injection trực tiếp trên Paper runtime:** **`NOT TESTED`**.
- *Giải thích:* Không có lỗi SQLite thực tế xảy ra trong runtime sạch nên `resource_recovery.log` không được tạo (`REC_EXISTS=False`). Tuyệt đối không tự ý kích hoạt lỗi database trên live server để kiểm chứng.

### INFO-2 – Deferred Close Runtime Stress
- **Graceful shutdown bình thường:** Runtime PASS (`0` lỗi, `LOCK_EXISTS=False`, `WAL_EXISTS=False`).
- **Deferred-close logic:** Đã được kiểm chứng ở mức đọc mã nguồn và unit tests deterministic (`d1InterruptedShutdownWithActiveWorkerUsesDeferredClose`, `d1InterruptedShutdownNeverReleasesOwnershipEarly`).
- **Runtime stress với worker bị treo trên Paper thật:** **`NOT TESTED`**.

### INFO-3 – Live Deployment
- Candidate JAR (`A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E`) **chưa được deploy** lên `server/`.
- Live server vẫn đang chạy JAR cũ (`00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`).
- Chưa có phê duyệt production rollout từ chủ dự án.

### Ghi chú VCS & Config cân bằng
- Workspace hiện chưa khởi tạo Git (`NO_GIT_REPO`); toàn vẹn baseline được neo bằng danh sách kích thước, timestamp và SHA-256.
- Các file `src/main/resources/config/stats.yml`, `races.yml`, `classes.yml` vẫn giữ các giá trị placeholder `TODO/UNCONFIGURED` chờ phê duyệt cân bằng gameplay (thuộc bàn giao cho M2.2).

---

## G. Live Server Protection

- **`server/plugins/AshenRPG.jar`:** `14,473,968 bytes`, `LastWriteTime = 2026-12-01 22:40:11`, SHA-256 `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` (**không thay đổi**).
- **`server/plugins/AshenRPG/ashen_realms.db`:** `61,440 bytes`, `LastWriteTime = 2026-12-01 23:04:05` (đang được tiến trình live server riêng nắm giữ cùng `-shm`/`-wal`; không bị mở, chỉnh sửa, copy hay restart trong suốt quá trình kiểm chứng M2.1).
- **Trạng thái deploy:** Không thực hiện copy JAR candidate sang `server/plugins/`.

---

## H. Residual Risk Register

| Severity | Item | Mô tả & Tác động | Kiểm soát / Trạng thái |
|---|---|---|---|
| **CRITICAL** | Không có | Không phát hiện finding CRITICAL nào. | Đã xác minh |
| **HIGH** | Không có | Không phát hiện finding HIGH nào. | Đã xác minh |
| **MEDIUM** | Không có | Không phát hiện finding MEDIUM nào. | Đã xác minh |
| **LOW** | Không có | Không phát hiện finding LOW mở trong phạm vi D1/C1/Runtime. | Đã xác minh |
| **INFORMATIONAL** | `INFO-1` | Fault injection trực tiếp kích hoạt `resource_recovery.log` trên Paper runtime chưa chạy (`NOT TESTED`). | Đã phủ ở `ResourcePostPatchSafetyTest` (33/33) & 2-JVM test. |
| **INFORMATIONAL** | `INFO-2` | Runtime stress với worker bị treo kích hoạt deferred close trên Paper thật chưa chạy (`NOT TESTED`). | Đã phủ ở code audit & `d1InterruptedShutdown*` tests. |
| **INFORMATIONAL** | `INFO-3` | Candidate JAR chưa deploy lên `server/`; live server chạy bản cũ `00762C3F...24EDF2`. | Chờ rollout approval riêng từ chủ dự án. |
| **INFORMATIONAL** | Backlog ngoài D1/C1 & Config | Các ghi nhận cải tiến mức thấp trước đây (`B2`, `E1`, `E2`, `A3`, `G1`, `G2`) và giá trị `TODO/UNCONFIGURED` trong `stats.yml`/`races.yml`/`classes.yml` chưa thuộc scope D1/C1; chưa có `.git` trong workspace. | Chuyển sang [MILESTONE_2_2_HANDOVER_NOTES.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_2_HANDOVER_NOTES.md). |

---

## I. Final Recommendation

**`READY FOR FORMAL CLOSURE`**

*(Đề xuất chủ dự án xem xét và phê duyệt đóng chính thức **Milestone 2.1 – Stat Foundation + Resource Foundation**. Hồ sơ đóng và baseline freeze đã hoàn tất; agent không tự ý đóng Milestone 2.1 hay triển khai Milestone 2.2.)*

---

## J. Handover

Toàn bộ trạng thái mã nguồn, artifact, database schema v2, hợp đồng API hiện hành, ràng buộc tương thích và các quyết định còn mở cho **Milestone 2.2** được đóng băng và bàn giao tại:
- [MILESTONE_2_1_BASELINE_FREEZE.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_BASELINE_FREEZE.md)
- [MILESTONE_2_2_HANDOVER_NOTES.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_2_HANDOVER_NOTES.md)
