# MILESTONE 2.1 – CONTROLLED PAPER RUNTIME TEST REPORT
## D1 Database Lifecycle + C1 Resource Recovery Log + Client TEST D/E

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.1 – Stat Foundation + Resource Foundation (SQLite Schema v2, Option A)  
**Ngày:** 2026-12-02  

---

## A. Executive Summary

- **Final Verdict:** **`PASS`** *(Server-side isolated Paper 1.21.4 runtime Phases A, B, C, G, H, I và Client Phases E (**TEST D – Resource Restore**) & F (**TEST E – Multi-player Isolation**) đều **PASS**; không có lỗi/exception/leak; Phase D gameplay fault injection để kích hoạt `resource_recovery.log` trên runtime thật ghi nhận `NOT TESTED` vì không inject lỗi vào production build).*
- **Runtime Readiness:** Server Paper 1.21.4 độc lập tại `test_runtime_server` (cổng `25566`) đã khởi động, nạp `AshenRPG` (`A824B8CD...34DB3E`), áp dụng migration v1→v2, phục vụ đồng thời 2 client thực (`Admin` và `Test1`), lưu & khôi phục tài nguyên chính xác qua logout/reconnect và graceful restart, và tắt sạch với `PRAGMA integrity_check = ok`, `0` lỗi, `0` leak `.lock`/`-wal`.
- **Trạng thái Milestone 2.1:** Báo cáo kiểm chứng runtime đã hoàn tất; **không tự ý đóng Milestone 2.1 hoặc chuyển sang Milestone 2.2** (chờ quyết định điều phối của người dùng).

---

## B. Environment (Phase A – Environment Preflight)

| Check | Expected | Actual | Result |
|---|---|---|---|
| Java | 21 | OpenJDK `21.0.13.1` (Temurin LTS) | **PASS** |
| Paper | 1.21.4 | `1.21.4-232-12d8fe0 (MC: 1.21.4)` | **PASS** |
| Plugin JAR SHA-256 | `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` | `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` | **PASS** |
| Test DB | Isolated | `test_runtime_server/plugins/AshenRPG/ashen_realms.db` (`61,440 bytes`) | **PASS** |
| Live server untouched | Yes | `server/plugins/AshenRPG.jar` = `00762C3F...24EDF2`; `server/` DB untouched | **PASS** |
| Port available | Yes (`25566`) | `127.0.0.1:25566` (isolated test server, `online-mode=false`) | **PASS** |

- **Plugin version:** `AshenRPG v1.0.0-SNAPSHOT`
- **Test directory:** `c:\Users\Admin\Desktop\ASHEN_REALMS\test_runtime_server`
- **Client count:** `2` (`Admin` UUID `40c73079-eb42-3445-9f3c-c31a5964a44a`, `Test1` UUID `4ce4a7ff-f9e7-32af-9c15-ad176dbecf5a`)

---

## C. Startup (Phase B – Paper Startup Test)

- **Startup result:** **PASS** — Paper `1.21.4-232` remapped `AshenRPG.jar` (`1948ms`) và hoàn tất `Done (...)` trong cả 3 chu kỳ.
- **Plugin enable result:** **PASS** — `[AshenRPG] AshenRPG v1.0.0-SNAPSHOT enabled successfully.`
- **Database initialization:** **PASS** — Chu kỳ 1 áp dụng `v1` & `v2`, mở `ashen_realms.db (schema v2)`; chu kỳ 2 & 3 mở lại schema v2 sạch sẽ, không chạy lại migration.
- **Resource subsystem initialization:** **PASS** — `Stat & Resource Foundation initialized (policy: CLAMP_CURRENT, dirty-save-interval: 30s).`
- **Console command check:** Lệnh `ashen` trả về `[AshenRPG] Lệnh AshenRPG: /ashen <profile|race|class|admin>`.
- **Errors/warnings:** **0** exception, **0** error, **0** connection leak.

---

## D. Database Lifecycle (Phase C)

- **C1 (Initialization):** **PASS** — Database tạo đúng trong `test_runtime_server/plugins/AshenRPG/ashen_realms.db`, đủ 6 bảng (`auction_listings`, `character_resources`, `item_instances`, `player_floors`, `players`, `schema_migrations`), `schema_version = 2`.
- **C2 (Repeated gameplay access):** **PASS** — `Admin` và `Test1` kết nối thực tế trên `127.0.0.1:25566`, thực hiện chọn Race, chạy `/ashen profile`, tiêu hao/hồi phục tài nguyên, logout/reconnect và giữ đồng bộ chính xác với SQLite (`character_resources`).
- **C3 (Graceful Shutdown):** **PASS** — `stop` tắt sạch (`exit code = 0`), log `[AshenRPG] AshenRPG v1.0.0-SNAPSHOT disabled cleanly. Resources released.`, không còn `ashen_realms.db.lock` (`LOCK_EXISTS=False`) hay `-wal` (`WAL_EXISTS=False`).
- **C4 (Restart):** **PASS** — Khởi động lại mở lại `ashen_realms.db`, `PRAGMA integrity_check = ok`, khôi phục chính xác tài nguyên của cả `Admin` (`65/35/80/35`) và `Test1` (`45/20/55/20`).
- **Deferred close:** Không kích hoạt trong điều kiện tắt bình thường (không có worker treo).

---

## E. Resource Recovery Log (Phase D)

- **Trạng thái thực tế sau 3 chu kỳ:** `test_runtime_server/plugins/AshenRPG/resource_recovery.log` **không tồn tại** (`REC_EXISTS=False`), đúng kỳ vọng vì không có lỗi ghi SQLite xảy ra trong runtime sạch.
- **Record integrity / CRC / Pending snapshot retention / Recovery replay qua gameplay:** **NOT TESTED** trên Paper runtime (không sửa production code để giả lập lỗi DB trên runtime; đã được kiểm chứng ở mức unit/integration + 2-JVM process trong `ResourcePostPatchSafetyTest`).

---

## F. Client TEST D – Resource Restore (Phase E)

**Trạng thái:** **`PASS`** *(đã kiểm chứng trực tiếp qua Minecraft Java Edition 1.21.4 Client `Admin` trên `127.0.0.1:25566`)*.

| Step | Expected | Actual | Result |
|---|---|---|---|
| Baseline | Correct | `Admin` (`Drakari`) vào server với `HP 100/100 \| MP 50/50 \| STA 100/100 \| Poise 50/50` | **PASS** |
| Save | Persisted | Consume `40 HP, 25 MP, 30 STA, 20 Poise` + Restore `15 HP, 10 MP, 10 STA, 5 Poise` → `HP 75/100 \| MP 35/50 \| STA 80/100 \| Poise 35/50` | **PASS** |
| Logout | Saved | `Admin` ngắt kết nối khỏi `127.0.0.1:25566`, dữ liệu được flush sạch | **PASS** |
| Reconnect | Restored | `Admin` đăng nhập lại, `/ashen profile` hiển thị `HP 75/100 \| MP 35/50 \| STA 80/100 \| Poise 35/50` | **PASS** |
| Restart | Persisted | Sau graceful restart (`Admin` có thêm `consume hp 10`), reconnect hiển thị `HP 65/100 \| MP 35/50 \| STA 80/100 \| Poise 35/50`, khớp SQLite `(65.0, 35.0, 80.0, 35.0)` | **PASS** |
| Recovery | Correct | `NOT TESTED` (chưa kích hoạt lỗi DB qua gameplay; đã kiểm chứng ở `ResourcePostPatchSafetyTest`) | **NOT TESTED** |

---

## G. Client TEST E – Multi-player Isolation (Phase F)

**Trạng thái:** **`PASS`** *(đã kiểm chứng đồng thời 2 Minecraft Client `Admin` và `Test1` trên `127.0.0.1:25566`)*.

| Check | Player A (`Admin`) | Player B (`Test1`) |
|---|---|---|
| UUID distinct | `40c73079-eb42-3445-9f3c-c31a5964a44a` (`Drakari`) — **PASS** | `4ce4a7ff-f9e7-32af-9c15-ad176dbecf5a` (`Umbrakin`) — **PASS** |
| Initial resource | `100/100 \| 50/50 \| 100/100 \| 50/50` — **PASS** | `100/100 \| 50/50 \| 100/100 \| 50/50` — **PASS** |
| Modified resource | Consume `10 HP` → `65/100 \| 35/50 \| 80/100 \| 35/50` — **PASS** | Consume `55 HP, 35 MP, 45 STA, 30 Poise` → `45/100 \| 15/50 \| 55/100 \| 20/50`; sau khi `Admin` logout, restore `5 MP` → `45/100 \| 20/50 \| 55/100 \| 20/50` — **PASS** |
| Saved resource | SQLite `(65.0, 35.0, 80.0, 35.0)` — **PASS** | SQLite `(45.0, 20.0, 55.0, 20.0)` — **PASS** |
| Restored resource | Reconnect sau khi offline & sau server restart: `65/100 \| 35/50 \| 80/100 \| 35/50` — **PASS** | Reconnect sau server restart: `45/100 \| 20/50 \| 55/100 \| 20/50` — **PASS** |
| Cross-player contamination | **Không có** (**PASS**) | **Không có** (**PASS**) |

---

## H. Stability (Phase G & Phase H)

- **Số chu kỳ restart đã chạy:** **3/3 chu kỳ** (`paper_cycle_1.log`, `paper_cycle_2.log`, `paper_cycle_3.log`), tất cả exit code `0`.
- **Data integrity:** `PRAGMA integrity_check = ok`, `schema_version = 2`, SHA-256 `test_runtime_server/.../ashen_realms.db` ổn định `ECE6A54551FF11C3A9236E9D04E5DADC04C8CBF2DB27CD9EAF0D33D7043930C1` (`61,440 bytes`).
- **Lock behavior:** `LOCK_EXISTS=False`, `WAL_EXISTS=False` sau mỗi lần `stop`.
- **Errors:** **0**.

---

## I. Regression (Phase I)

- **`mvn clean test` (JDK 21):** `Tests run: 110, Failures: 0, Errors: 0, Skipped: 0`, **`BUILD SUCCESS`**.
- **`mvn clean package` (JDK 21):** `Tests run: 110, Failures: 0, Errors: 0, Skipped: 0`, **`BUILD SUCCESS`**.
- **Final JAR SHA-256 (`target/AshenRPG.jar`):** `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` *(không thay đổi source code trong quá trình test)*.

---

## J. Safety & Limitations

- **Live server untouched:** Đã xác minh `server/plugins/AshenRPG.jar` giữ nguyên SHA-256 `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`, `server/plugins/AshenRPG/ashen_realms.db` thuộc tiến trình live riêng và không bị đụng chạm bởi test.
- **Chưa thực hiện trên Paper runtime:** Kích hoạt thực tế `resource_recovery.log` qua fault injection khi đang chơi (đã được kiểm chứng ở `ResourcePostPatchSafetyTest` và 2-JVM OS FileLock test).

---

## K. Findings

- **CRITICAL / HIGH / MEDIUM / LOW:** **Không phát hiện lỗi nào** trong cả 3 chu kỳ startup/shutdown độc lập lẫn phiên kiểm chứng 2 client thực (`Admin` & `Test1`), bao gồm logout/reconnect khi người kia còn online và graceful restart.
- **INFORMATIONAL (`INFO-1`):**
  - *Root cause:* Không có lỗi SQLite thật xảy ra trong runtime sạch, nên `resource_recovery.log` không phát sinh (`REC_EXISTS=False`).
  - *Evidence:* Cả 2 client lưu/khôi phục đúng `character_resources`, `PRAGMA integrity_check = ok`, `LOCK_EXISTS=False`, `WAL_EXISTS=False`.
  - *Impact:* Cơ chế recovery log đã được kiểm chứng đầy đủ ở unit/integration/2-JVM tests; runtime sạch xác nhận normal path không gây fallback giả.

---

## L. Final Decision

**`PASS`** *(Phạm vi Controlled Paper Runtime Test — bao gồm Server Lifecycle D1, Client **TEST D**, Client **TEST E**, Graceful Restart & Shutdown Integrity — đạt **PASS** với `0` lỗi và live server hoàn toàn nguyên vẹn. Milestone 2.1 chưa được tự ý đóng; chờ quyết định của người dùng.)*
