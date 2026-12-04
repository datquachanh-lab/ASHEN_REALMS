# MILESTONE 2.1 – FORMAL CLOSURE EXECUTION REPORT
## ASHEN REALMS: THE ETERNAL TOWER

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.1 – Stat Foundation + Resource Foundation (SQLite Schema v2, Option A)  
**Ngày thực hiện:** `2026-12-02`

---

## 1. Executive Summary

- Đã hoàn tất **Phase A → Phase H** của quy trình đóng chính thức và đóng băng baseline kỹ thuật cho **Milestone 2.1**, tổng hợp và đối chiếu đầy đủ cả 4 báo cáo bằng chứng (`D1/C1 Final Hardening`, `Post-Hardening Verification`, `C1 OS FileLock Verification`, `Controlled Paper Runtime Test`).
- Toàn bộ source code Java (`54` main files, `14` test files), cấu hình YAML, `pom.xml`, `MASTER_BLUEPRINT.md`, artifact `target/AshenRPG.jar` (`A824B8CD...34DB3E`), database test (`test_runtime_server/plugins/AshenRPG/ashen_realms.db`), và môi trường live (`server/`) đều **nhất quán và không bị sửa đổi sai phạm vi**.
- Toàn bộ hồ sơ đóng milestone, baseline freeze và ghi chú bàn giao Milestone 2.2 đã sẵn sàng để chủ dự án review và phê duyệt chính thức. **Agent không tự ý đóng Milestone 2.1, không deploy JAR lên live và không triển khai Milestone 2.2.**

---

## 2. Evidence Audit

Đã đọc và đối chiếu trực tiếp 4 báo cáo:
1. [MILESTONE_2_1_D1_C1_FINAL_HARDENING_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_D1_C1_FINAL_HARDENING_REPORT.md)
2. [MILESTONE_2_1_POST_HARDENING_VERIFICATION_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_POST_HARDENING_VERIFICATION_REPORT.md)
3. [MILESTONE_2_1_C1_OS_FILELOCK_VERIFICATION_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_C1_OS_FILELOCK_VERIFICATION_REPORT.md)
4. [MILESTONE_2_1_CONTROLLED_PAPER_RUNTIME_TEST_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_CONTROLLED_PAPER_RUNTIME_TEST_REPORT.md)

| ID | Requirement | Evidence | Verdict |
|---|---|---|---|
| D1 | Database lifecycle | Hardening & Deep Audit (`DatabaseManager.java`: `initialize()` Throwable cleanup, ownership registry, interrupt-safe `shutdownWithFlush()`, deferred close, no double close) | **PASS** |
| C1 | Recovery Log | Hardening & Deep Audit (`ResourceRecoveryLog.java`, `ResourceManager.java`: rollback separation, poisoned fail-closed state, pending snapshot retention, CRC32 verification); Paper runtime fault injection = `NOT TESTED` (`INFO-1`) | **PASS** *(unit/integration/audit)*; **NOT TESTED** *(runtime fault injection)* |
| C1-F2 | OS FileLock | Targeted OS FileLock Verification (canonical path lock registry, same-JVM `OverlappingFileLockException`, 2-JVM `tryLock() == null` via `RecoveryLockHelperMain.java`, `33/33` in `ResourcePostPatchSafetyTest`) | **PASS** |
| RT-01 | Paper startup | Controlled Paper 1.21.4 Runtime (`Paper 1.21.4-232-12d8fe0`, JDK `21.0.13.1`, JAR `A824B8CD...34DB3E`, 3 chu kỳ + phiên client TEST D/E, 0 lỗi) | **PASS** |
| RT-02 | Graceful shutdown | Controlled Paper Runtime & `test_runtime_server/logs/latest.log` (`disabled cleanly. Resources released.`, exit code `0`, `LOCK_EXISTS=False`, `WAL_EXISTS=False`) | **PASS** |
| RT-03 | Database integrity | Kiểm tra read-only `test_runtime_server/plugins/AshenRPG/ashen_realms.db`: `PRAGMA integrity_check = ok`, `schema_version = 2`, 6 bảng | **PASS** |
| TEST-D | Resource Restore | Controlled Paper Runtime Mục F (`Admin` `40c73079...` consume/restore → logout/reconnect → restart/reconnect hiển thị `65/35/80/35`, khớp SQLite) | **PASS** |
| TEST-E | Multi-player Isolation | Controlled Paper Runtime Mục G (`Admin` `40c73079...` & `Test1` `4ce4a7ff...` đồng thời online, thay đổi độc lập qua logout/reconnect & restart, `0` cross-player contamination) | **PASS** |
| BUILD | Maven regression | `mvn clean test` (`110/110 PASS`), 3/3 flakiness checks PASS, `mvn clean package` (`BUILD SUCCESS`), 0 file source sửa sau build `02:31:54` | **PASS** |
| LIVE | Live integrity | `server/plugins/AshenRPG.jar` giữ SHA-256 `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`, `ashen_realms.db` live không bị đụng chạm | **PASS** |

---

## 3. Source Integrity

- **VCS Status:** Workspace chưa khởi tạo kho Git (`NO_GIT_REPO` — không có `.git`).
- **Tính nhất quán Source ↔ JAR:**
  - Thời điểm build `target/AshenRPG.jar`: `2026-12-02 02:31:54`.
  - `src/main` (`54` files, mới nhất `ResourceRecoveryLog.java` @ `2026-12-02 02:22:03`): `newer_than_jar = []`.
  - `src/test` (`14` files, mới nhất `ResourcePostPatchSafetyTest.java` @ `2026-12-02 02:23:05`): `newer_than_jar = []`.
  - `pom.xml` (`2026-12-01 12:50:52`): `newer_than_jar = []`.
- **Kết luận:** Không có bất kỳ chỉnh sửa nào trên production source, test source, `pom.xml`, YAML configs hoặc `MASTER_BLUEPRINT.md` (`34DE40C1DD923F154863854E2E143FFF7B7A4DA93CC143FD54E246029C1E9AE1`) sau bản build được kiểm chứng.

---

## 4. Artifact Integrity

- **Candidate JAR:** `target/AshenRPG.jar`
  - **Size:** `14,509,381 bytes`
  - **SHA-256:** `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` *(khớp chính xác expected candidate hash và khớp `test_runtime_server/plugins/AshenRPG.jar`)*
- **Kiểm tra cấu trúc đóng gói ZIP/JAR:**
  - `307` entries, `70` plugin classes (`com/ashenrealms/...`).
  - Có `org/sqlite/JDBC.class` (`True`) và `55` thư viện native (`org/sqlite/native/`).
  - `0` dependency bị shade ngoài thiết kế (`io/papermc/`, `org/bukkit/`, `net/kyori/`, `com/destroystokyo/` đều rỗng).

---

## 5. Database Baseline

- **Kiểm tra read-only trên `test_runtime_server/plugins/AshenRPG/ashen_realms.db`:**
  - **Size:** `61,440 bytes`, **SHA-256 hiện tại (post-TEST D/E):** `796D227612C2B52CD464F25B75A98EAD2F4318838DDE86973D9050C78C317F0C` *(khác biệt hợp lệ so với snapshot pre-client `backups/test_runtime_pre_client/ashen_realms.db` `ECE6A545...30C1` do chứa dữ liệu test thật của `Admin` và `Test1`)*.
  - **Schema Version:** `2` (`V1InitialSchemaMigration` + `V2CharacterResourcesMigration`).
  - **PRAGMA integrity_check:** `ok`.
  - **Player & Resource Rows (khớp báo cáo runtime):**
    - `Admin` (`40c73079-eb42-3445-9f3c-c31a5964a44a`, `drakari`): `65.0 / 35.0 / 80.0 / 35.0`
    - `Test1` (`4ce4a7ff-f9e7-32af-9c15-ad176dbecf5a`, `umbrakin`): `45.0 / 20.0 / 55.0 / 20.0`

---

## 6. Known Limitations

Các giới hạn được bảo toàn nguyên trạng (không nâng cấp thành PASS):
1. **`INFO-1 – Recovery Log Runtime Fault Injection`:** Normal path runtime = PASS; hardening unit/integration = PASS; OS FileLock = PASS; kích hoạt fault injection trực tiếp qua gameplay trên Paper runtime = **`NOT TESTED`** (vì không inject lỗi DB vào runtime sạch; `resource_recovery.log` không phát sinh).
2. **`INFO-2 – Deferred Close Runtime Stress`:** Graceful shutdown bình thường = PASS; deferred-close = đã kiểm chứng ở mức code/unit test; runtime stress với worker bị treo trên Paper thật = **`NOT TESTED`**.
3. **`INFO-3 – Live Deployment`:** Candidate JAR chưa được deploy; live server tiếp tục chạy bản cũ (`00762C3F...24EDF2`) cho tới khi có quyết định rollout riêng.
4. **Workspace VCS & Placeholder Config:** Workspace chưa có `.git` (`NO_GIT_REPO`); các giá trị cân bằng `TODO/UNCONFIGURED` trong `stats.yml`/`races.yml`/`classes.yml` giữ nguyên chờ phê duyệt trước M2.2.

---

## 7. Formal Closure Report

- Đã lập đầy đủ 10 mục theo chuẩn Phase E tại [MILESTONE_2_1_FORMAL_CLOSURE_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_FORMAL_CLOSURE_REPORT.md).
- Khuyến nghị đóng: **`READY FOR FORMAL CLOSURE`** (chờ người dùng phê duyệt).

---

## 8. Baseline Freeze

- Đã đóng băng toàn bộ baseline Project, Code SHA-256 Manifest, Artifact, Test, Database Schema v2, Operational Restrictions và Change Control tại [MILESTONE_2_1_BASELINE_FREEZE.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_BASELINE_FREEZE.md).

---

## 9. M2.2 Handover

- Đã tổng hợp bàn giao kỹ thuật cho Milestone 2.2 bám sát `MASTER_BLUEPRINT.md` & `DEVELOPMENT_ROADMAP.md` (API contracts, schema v2, lifecycle assumptions, affected modules, compatibility constraints, 6 nhóm câu hỏi quyết định còn mở và pre-implementation audit) tại [MILESTONE_2_2_HANDOVER_NOTES.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_2_HANDOVER_NOTES.md).

---

## 10. Live Safety

- **`server/plugins/AshenRPG.jar`:** `14,473,968 bytes`, `LastWriteTime = 2026-12-01 22:40:11`, SHA-256 `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` — nguyên vẹn.
- **`server/plugins/AshenRPG/ashen_realms.db`:** Không bị mở, sửa hoặc restart; tiến trình live server không bị tác động.
- Không có deployment, migration ngoài kế hoạch hay thay đổi M2.2 nào được thực thi.

---

## 11. Changed Files

Chỉ tạo mới **4** file tài liệu trong `docs/` (không chỉnh sửa bất kỳ source code, test, config, hay file live nào):
1. [MILESTONE_2_1_FORMAL_CLOSURE_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_FORMAL_CLOSURE_REPORT.md)
2. [MILESTONE_2_1_BASELINE_FREEZE.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_BASELINE_FREEZE.md)
3. [MILESTONE_2_2_HANDOVER_NOTES.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_2_HANDOVER_NOTES.md)
4. [MILESTONE_2_1_FORMAL_CLOSURE_EXECUTION_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_FORMAL_CLOSURE_EXECUTION_REPORT.md)

*(Workspace `NO_GIT_REPO` — không tự commit/push.)*

---

## 12. Final Verdict

### **`PASS – READY FOR FORMAL CLOSURE`**

*(Hồ sơ đóng Milestone 2.1 và Baseline Freeze đã hoàn tất đầy đủ bằng chứng kiểm chứng, sẵn sàng để chủ dự án review và phê duyệt chính thức. Milestone 2.1 chưa tự đóng và Milestone 2.2 chưa bắt đầu.)*
