# WP02_03 – RISK & SECURITY REVIEW (`WP02_03_RISK_AND_SECURITY_REVIEW.md`)

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.2 – Combat & Skill Foundation (Pre-M2.2 Hardening)  
**Work Package:** WP-02 – Pre-M2.2 Thread-Safety, Cache & Listener Hardening  
**Revision:** `1.1`  
**Mode:** `PLAN & DESIGN ONLY — NO SOURCE EDITS — NO BUILD — NO IMPLEMENTATION TESTS — NO DEPLOY`  
**Date:** 2026-12-02  

---

## 1. Risk Assessment Matrix (`WP-02`)

| Risk ID | Category | Severity | Description & Root Cause | Status | Proposed Mitigation |
|---|---|---|---|---|---|
| **`WP02-R01`** | **Concurrency / Threading** | `HIGH` | **`StatChangeListener` chạy trên `ashen-db-worker` (`STAT-02` / `G1`, `F-01`, `F-04`, `F-06`):** Khi `WP-06` gắn ActionBar HUD / Vanilla attribute listener, nếu listener gọi Bukkit API (kể cả `player.isOnline()`) trực tiếp trên `ashen-db-worker`, Paper async-thread guard sẽ ném exception. | `VERIFIED` *(structural)* | Khóa **Option A**: Listener chỉ được gọi Bukkit API & kiểm tra `player.isOnline()` **sau khi dispatch sang Main Thread** (`BukkitScheduler.runTask`), kết hợp `try/catch (RuntimeException)` cô lập (`F-04`) và test 2 giai đoạn (`F-06`). |
| **`WP02-R02`** | **Data Integrity / Stale & Wiped Cache** | `HIGH` | **Race Join/Quit/Reconnect làm sót hoặc xóa nhầm `statsCache` (`CM-03`, `F-03`):** `onPlayerQuit` + reconnect nhanh có thể khiến join task cũ (`J1`) chạy vào `SESSION_INVALIDATED` và gọi `invalidate(uuid)` xóa nhầm cache của session mới (`J2`). | `VERIFIED` *(static race window)* | Dùng `sessionEpoch` đơn điệu theo `UUID` (`invalidateIfEpoch(uuid, joinEpoch)`) không thêm lock; `J1` không thể xóa hoặc ghi đè `J2`. |
| **`WP02-R03`** | **Memory Leak / DoS (Admin)** | `MEDIUM` | **Offline Admin Info làm phình `statsCache` (`ADM-01`):** Mỗi lần `/ashen admin info <offline>` chạy `getOrCalculate(data)` (`AshenCommand.java:265`), entry bị đẩy vào `statsCache` và không bao giờ được `invalidate` vì player không online để quit. | `VERIFIED` | Chuyển `handleAdminInfo()` sang `StatManager.calculateSnapshotOnly(data)` (zero cache write, zero listener notification). |
| **`WP02-R04`** | **Concurrency / JMM Visibility** | `MEDIUM` | **In-place mutation `setTutorialCompleted()` (`CM-01`, `F-02`):** Ghi field non-`volatile` của `CharacterData` trên `ashen-db-worker` song song với `.copy()` trên Main Thread có thể gây torn read. | `VERIFIED` | Copy-on-Write (`cached.copy()` -> mutate copy -> `cache.put(uuid, updated)`) bảo đảm *safe publication* cho trạng thái trước `put()`; ghi nhận `CharacterData` vẫn mutable theo quy ước không mutate sau `put()`. |
| **`WP02-R05`** | **Technical / Main Thread Stall** | `LOW–MEDIUM` | **Dev M2.2 gọi nhầm `DatabaseManager.executeSync()` (`SYNC-01`):** Ở baseline M2.1, hàm là `public` và chờ `connectionLock.lock()` vô hạn, có thể treo Main Thread nếu worker đang chạy SQL chậm. | `VERIFIED` | Thu hẹp `executeSync()` từ `public` xuống **package-private** (`com.ashenrealms.rpg.database`) theo `WP02-OPEN-01 = Option A (APPROVED)`. |
| **`WP02-R06`** | **Concurrency / Bukkit API** | `LOW–MEDIUM` | **`Player.isOnline()` gọi trên async thread (`C3`, `F-01`):** `PlayerConnectionListener.java:74` truyền `player.isOnline()` vào `completeJoinAsync` trên `ashen-db-worker`. | `VERIFIED` | Thay bằng `characterManager.isOnlineSession(uuid)` + `sessionEpoch` thuần Java trên nhánh async; `player.isOnline()` chỉ kiểm tra trên Main Thread (`L80`). |
| **`WP02-R07`** | **Regression / Test Breakage** | `LOW` | **Thu hẹp `executeSync()` hoặc sửa `PlayerConnectionListener` có thể làm gãy test M2.1 hiện có:** tests cần một bridge package-local thay vì gọi trực tiếp API từ package khác. | `VERIFIED` (0 production callers; 1 test-only bridge) | `DatabaseManager.executeSync()` là package-private; các test ngoài package gọi qua `com.ashenrealms.rpg.database.TestDatabaseAccess` trong `src/test/`. Đây là nơi duy nhất gọi trực tiếp phương thức này. Tầng `database/` vẫn thuần Java. Toàn bộ 121 tests hiện có PASS; chi tiết tại `WP02_08_IMPLEMENTATION_REPORT.md`. |

---

## 2. Security, Exploit & Failure Scenarios

1. **Exploit Risk — Repeated Admin Info Spam (`ADM-01`):** Trong M2.1, admin hoặc script có quyền tra cứu hàng nghìn UUID offline qua `/ashen admin info` có thể làm tăng trưởng `statsCache` không giới hạn -> `calculateSnapshotOnly()` triệt tiêu hoàn toàn bề mặt phình bộ nhớ này.
2. **Exploit / Griefing Risk — Listener Exception Cascade (`STAT-01`, `F-04`):** Nếu 1 listener (ví dụ HUD/telemetry) gặp dữ liệu bất thường và ném `RuntimeException`, việc thiếu `try/catch` khiến `completeJoinAsync` rơi vào `.exceptionally -> LOAD_FAILED`, khóa người chơi khỏi gameplay dù SQLite load thành công -> `try/catch (RuntimeException)` cô lập ngăn chặn triệt để lỗi dây chuyền mà vẫn cho JVM `Error` lan truyền đúng chuẩn.
3. **Failure Scenario — Rapid Join/Quit/Reconnect Race (`F-03`):** Người chơi join (`S1`), quit, và reconnect (`S2`) liên tục trong `< 5ms` giữa lúc `ashen-db-worker` đang chạy `J1`:
   - *Hậu quả nếu chỉ dùng `invalidate(uuid)`:* `J1` rơi vào `SESSION_INVALIDATED` và xóa nhầm `statsCache` vừa nạp của `S2`.
   - *Hậu quả sau WP-02 (`sessionEpoch`):* `J1` mang `joinEpoch = 1` không khớp `currentEpoch = 3`, nên `invalidateIfEpoch(uuid, 1)` là no-op an toàn tuyệt đối cho `S2`.

---

## 3. Revision History

| Revision | Date | Reason | Author |
|---|---|---|---|
| `1.0` | `2026-12-02` | Khởi tạo Risk & Security Review cho `WP-02`. | Senior Architect / Tech Lead |
| `1.1` | `2026-12-02` | Cập nhật `F-01`..`F-04` & `F-06` (`sessionEpoch`, `RuntimeException` boundary, Main-Thread online check). | Senior Architect / Tech Lead |
