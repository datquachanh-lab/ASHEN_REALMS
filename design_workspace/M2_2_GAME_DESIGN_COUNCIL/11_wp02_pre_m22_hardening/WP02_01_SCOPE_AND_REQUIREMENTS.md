# WP02_01 – SCOPE & REQUIREMENTS (`WP02_01_SCOPE_AND_REQUIREMENTS.md`)

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.2 – Combat & Skill Foundation (Pre-M2.2 Hardening)  
**Work Package:** WP-02 – Pre-M2.2 Thread-Safety, Cache & Listener Hardening  
**Revision:** `1.1`  
**Mode:** `SCOPE BASELINE; IMPLEMENTATION RESULTS IN WP02_08`  
**Implementation Authorization:** `GRANTED IN CODEX CONTINUATION` (see `WP02_08_IMPLEMENTATION_REPORT.md`)  
**Date:** 2026-12-02  

---

## 1. Official Work Package Register (`WP-01` – `WP-06` — Owner Confirmed via `/grill-me`)

| WP ID | Official Name | Scope Summary | Dependency & Status |
|---|---|---|---|
| **`WP-01`** | **Database Shutdown Hardening** | Shutdown state machine (`QUIESCING..TERMINATED`), `CharacterRecoveryLog v2` + `ARCL/ARLS`, 4-point live-worker `Connection.close()` & ownership invariant, `Statement.setQueryTimeout()` (`WP01-S1`) | **Design Baseline Approved (`Rev 12`)**; implementation not started |
| **`WP-02`** | **Pre-M2.2 Thread-Safety, Cache & Listener Hardening** | Close Source Audit Phase 1 concurrency/cache/listener/sync findings (`STAT-01..03`, `ADM-01..02`, `CM-01..03`, `C3`, `SYNC-01`) before M2.2 gameplay code | **Active Planning (`Rev 1.0`)**; independent of WP-01 code, preserves `WP01-OPEN-02` & Lock DAG |
| **`WP-03`** | **`CharacterRepository.updateBatch` & Shutdown Flush Optimization** | Deferred batch persistence optimization for `CharacterManager.saveAllBlocking()` (`WP01-OPEN-03`) | **Out of Scope of WP-02**; depends on WP-01 |
| **`WP-04`** | **M2.2a – Combat Foundation** | `StatConfig` CRIT split, `DamageCalculator`, `CombatClock`, `DodgeListener`, `PoiseManager`/CC DR/Shield, `CharacterManager` XP API, `DeathPenaltyListener` | **Out of Scope of WP-02**; depends on `WP-02` |
| **`WP-05`** | **M2.2b – Skill System & Kits** | `config/skills.yml`, Hotbar 1–7, `SkillManager`/`SkillExecutor`/`CooldownManager`, 4 Passives & 27 Skills | **Out of Scope of WP-02**; depends on `WP-04` |
| **`WP-06`** | **M2.2c – HUD, Vanilla Bridge & Paper Runtime** | ActionBar HUD, Normalized 20-Heart Vanilla bridge, QA security tests & Paper `1.21.4` runtime tests | **Out of Scope of WP-02**; depends on `WP-02`, `WP-04`, `WP-05` |

---

## 2. Objectives

Đóng kín toàn bộ các lỗ hổng thread-safety, stale cache, exception propagation trong listener, và API blocking không kiểm soát đã được xác minh tĩnh trong `Source Audit Phase 1` trên baseline M2.1 (`VERIFIED`), tạo nền tảng an toàn trước khi triển khai `WP-04` (`M2.2a`) mà **không** phá vỡ `WP-01 Revision 13`, `SQLite Schema v2`, hoặc các test M2.1 (`110/110`).

---

## 3. In Scope (`WP-02` Official Boundaries — Owner Confirmed)

1. **`StatManager` Listener & Thread Contract Hardening (`STAT-01`, `STAT-02`, `STAT-03` / `G1`, `F-01`, `F-04` — `VERIFIED` in `StatManager.java:30, 83-84, 105-106, 158-161, 189-193`):**
   - Bọc `try/catch (RuntimeException ex)` cô lập từng `StatChangeListener` trong `notifyListeners()` để 1 listener ném `RuntimeException` không làm sập pipeline đăng nhập hoặc các listener khác (không nuốt JVM `Error`).
   - Bổ sung `unregisterListener(StatChangeListener)` và chống đăng ký trùng lặp trong `registerListener(...)`.
   - Khóa **Option A (Owner Confirmed, `F-01`)**: `recalculate` / `recalculateUnassigned` / `notifyListeners` được phép gọi từ Main Thread hoặc `ashen-db-worker`. Listener **tuyệt đối không** gọi bất kỳ Bukkit `Player`/API nào trực tiếp trên worker thread; nếu cần Bukkit API, listener phải dispatch sang Main Thread (`BukkitScheduler.runTask`) và kiểm tra `player.isOnline()` / `plugin.isEnabled()` **bên trong Main Thread task đó** ngay trước khi thao tác Bukkit.
2. **`AshenCommand` Offline Lookup Hardening (`ADM-01`, `ADM-02` — `VERIFIED` in `AshenCommand.java:249-277`, `StatManager.java:117-121`):**
   - Bổ sung `StatManager.calculateSnapshotOnly(CharacterData)` (thuần tính toán, không ghi `statsCache`, không gọi `notifyListeners`).
   - Chuyển `AshenCommand.handleAdminInfo()` (`L265`) dùng `calculateSnapshotOnly(data)` (hoặc chỉ đọc `statsCache` khi online và `calculateSnapshotOnly` khi cache miss) và xử lý ngoại lệ tính toán sạch sẽ về `CommandSender` trên Main Thread.
3. **`CharacterManager` & `PlayerConnectionListener` Race Fixes (`CM-01`, `CM-02`, `CM-03`, `C3`, `F-02`, `F-03` — `VERIFIED` in `CharacterManager.java:59-78, 103-110, 232-236, 332-355`, `PlayerConnectionListener.java:74, 138-159`):**
   - **`CM-01` (Owner Confirmed Copy-on-Write, `F-02`):** Sửa `CharacterManager.setTutorialCompleted()` (`L232-236`) sang copy-on-write (`cached.copy()` -> mutate bản sao -> `cache.put(uuid, updated)`), bảo đảm *safe publication* cho mọi trạng thái ghi trước `put()` và không mutate reference cũ của `copy()`, trong khi giữ nguyên class `CharacterData` mutable và `WP01-OPEN-02 Minimal Fail-Closed`.
   - **`CM-03` (`F-03` Session-Epoch Guarded Invalidation):** Dùng `sessionEpoch` đơn điệu theo `UUID` (tăng trên Main Thread khi join/quit, không thêm lock) để nhánh `SESSION_INVALIDATED` / `LOAD_FAILED` tại `PlayerConnectionListener.java:153-180` chỉ dọn `statManager.invalidateIfEpoch(uuid, joinEpoch)` và không bao giờ xóa nhầm `statsCache` của session mới vừa reconnect.
   - **`C3` (`F-01`):** Loại bỏ hoàn toàn lời gọi Bukkit `Player.isOnline()` trên `ashen-db-worker` ở `PlayerConnectionListener.java:74, 138, 153`, thay bằng `characterManager.isOnlineSession(uuid)` + `sessionEpoch` thuần Java; chỉ kiểm tra `player.isOnline()` trên Main Thread trong `runTask` (`L80`).
   - **`CM-02`:** Tài liệu hóa rõ hợp đồng thread continuation của `CharacterManager.findCharacter()` (`completedFuture` trên caller thread vs `supplyAsync` trên `ashen-db-worker`).
4. **`DatabaseManager.executeSync()` Visibility Hardening (`SYNC-01` / `C6` — `VERIFIED` in `DatabaseManager.java:296-299`; `WP02-OPEN-01 = Option A APPROVED`):**
   - Thu hẹp visibility từ `public` xuống **package-private** (`com.ashenrealms.rpg.database`) đối với `executeSync()` không timeout (không có production caller; test dùng đúng một bridge package-local trong `src/test`; giữ `database/` thuần Java).

---

## 4. Out of Scope

- Toàn bộ thiết kế và triển khai **`WP-01`** (Database Shutdown Hardening — Rev 13).
- **`WP-03`**: `CharacterRepository.updateBatch` (`WP01-OPEN-03`).
- **`D3`**: Thay đổi `PRAGMA synchronous = NORMAL` sang `FULL` hoặc `WAL` config.
- Toàn bộ **`WP-04` (`M2.2a`)**, **`WP-05` (`M2.2b`)**, **`WP-06` (`M2.2c`)**: `DamageCalculator`, `DodgeListener`, `PoiseManager`, `DeathPenaltyListener`, `CharacterManager` XP API, `StatConfig` CRIT split, `skills.yml`, ActionBar HUD.
- Refactor `CharacterData` thành immutable `record` (đã loại bỏ theo quyết định Copy-on-Write).

---

## 5. Functional & Non-Functional Requirements

| Req ID | Mô tả Yêu cầu | Phân loại | Nguồn Kiểm chứng |
|---|---|---|---|
| **`WP02-FR-01`** | `StatManager.notifyListeners()` phải bọc `try/catch (RuntimeException ex)` quanh từng listener, log `Level.WARNING` kèm tên class listener + `UUID`, và tiếp tục gọi các listener còn lại; JVM `Error` không bị nuốt. | `Functional` | `STAT-01`, `F-04` (`StatManager.java:189-193`) |
| **`WP02-FR-02`** | `StatManager.registerListener()` phải chống đăng ký trùng lặp; bổ sung `unregisterListener(StatChangeListener)` (và `clearListeners()` nếu cần test). | `Functional` | `STAT-03` (`StatManager.java:30, 158-161`) |
| **`WP02-FR-03`** | `StatManager.calculateSnapshotOnly(CharacterData)` tính toán trả `CharacterStats` đầy đủ (base + race + class + providers + custom modifiers nếu có) nhưng **0** `statsCache.put` và **0** `notifyListeners`. | `Functional` | `ADM-01` (`AshenCommand.java:265`) |
| **`WP02-FR-04`** | `AshenCommand.handleAdminInfo()` dùng `calculateSnapshotOnly(data)` (hoặc `getStats(uuid)` read-only rồi fallback `calculateSnapshotOnly(data)`), bắt `RuntimeException` và phản hồi lỗi sạch trên Main Thread. | `Functional` | `ADM-01`, `ADM-02` (`AshenCommand.java:249-277`) |
| **`WP02-FR-05`** | `CharacterManager.setTutorialCompleted()` tạo bản sao `CharacterData updated = cached.copy()`, cập nhật `tutorialCompleted` & `updatedAt` trên bản sao rồi gọi `cache.put(uuid, updated)` (safe publication, không mutate object đang nằm trong `cache`). | `Functional` | `CM-01`, `F-02` (`CharacterManager.java:232-236`) |
| **`WP02-FR-06`** | `PlayerConnectionListener.completeJoinAsync()` dùng `sessionEpoch` đơn điệu theo `UUID` (tăng khi join/quit): nhánh `SESSION_INVALIDATED` (`L153-159`) & `LOAD_FAILED` chỉ gọi `statManager.invalidateIfEpoch(uuid, joinEpoch)` khi epoch vẫn khớp session cần dọn, không xóa nhầm cache của session mới reconnect. | `Functional` | `CM-03`, `F-03` (`PlayerConnectionListener.java:148-180`) |
| **`WP02-FR-07`** | `completeJoinAsync()` & mọi `StatChangeListener` trên worker thread **tuyệt đối không** gọi Bukkit `Player.isOnline()` hay Bukkit API trực tiếp; nhánh async dùng `characterManager.isOnlineSession(uuid)` + `sessionEpoch`, còn `player.isOnline()` chỉ kiểm tra **sau khi dispatch sang Main Thread**. | `Functional` | `C3`, `F-01` (`PlayerConnectionListener.java:74, 80, 138, 153`) |
| **`WP02-FR-08`** | `DatabaseManager.executeSync()` bị thu hẹp từ `public` xuống **package-private** (`com.ashenrealms.rpg.database`) theo `WP02-OPEN-01 = Option A (APPROVED)`. | `Functional` | `SYNC-01` (`DatabaseManager.java:296-299`) |
| **`WP02-NFR-01`** | **Zero Schema / Persistence Breakage:** Giữ nguyên 100% `SQLite Schema v2`, `ResourceManager` Option A, và không tạo chu trình khóa mới trên Lock Ordering DAG. | `Non-Functional` | `MILESTONE_2_1_BASELINE_FREEZE.md` |
| **`WP02-NFR-02`** | **Zero M2.1 Regression:** Toàn bộ `110/110` tests M2.1 phải giữ nguyên ý nghĩa và pass sau khi triển khai. | `Non-Functional` | `MILESTONE_2_1_BASELINE_FREEZE.md:21` |
| **`WP02-NFR-03`** | **WP-01 Compatibility:** Không đưa `CharacterData` immutable refactor hay cross-manager snapshot barrier làm thay đổi hợp đồng `WP01-OPEN-02`. | `Non-Functional` | `WP01_OWNER_REVIEW_SUMMARY.md` |

---

## 6. Constraints & Dependencies

- **Constraints:** `NO CODE CHANGES`, `NO BUILD`, `NO DEPLOY`, giữ nguyên `SQLite Schema v2`, giữ nguyên `6/6` Owner Decisions của WP-01.
- **Dependencies:**
  - *Design-level dependency with WP-01:* WP-02 không sửa `shutdownWithFlush()` hay `CharacterRecoveryLog`; ngược lại, việc sửa `CM-01` (copy-on-write) giúp `CharacterData` trong `CharacterManager.cache` không bị mutate in-place nửa chừng, hoàn toàn tương thích với `WP01-OPEN-02 Minimal Fail-Closed`.
  - *Downstream dependency (`WP-04..WP-06`):* `WP-04` (`M2.2a`) và `WP-06` (`M2.2c` ActionBar HUD listener) phụ thuộc trực tiếp vào `WP02-FR-01..03` và `WP02-FR-05..07`.

---

## 7. Revision History

| Revision | Date | Reason | Author |
|---|---|---|---|
| `1.0` | `2026-12-02` | Khởi tạo Scope & Requirements chính thức cho `WP-02` dựa trên `Work Package Register` đã chốt qua `/grill-me` và `Source Audit Phase 1`. | Senior Architect / Tech Lead |
| `1.1` | `2026-12-02` | Xử lý `F-01`..`F-04` từ Revision 1.0 Review: chuẩn hóa Main-Thread online check (`F-01`), làm rõ safe publication Copy-on-Write (`F-02`), bổ sung `sessionEpoch` chống race reconnect (`F-03`), và khóa `RuntimeException` contract (`F-04`). | Senior Architect / Tech Lead |
