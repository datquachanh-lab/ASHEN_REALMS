# WP02_06 – OWNER DECISION REGISTER (`WP02_06_OWNER_DECISION_REGISTER.md`)

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.2 – Combat & Skill Foundation (Pre-M2.2 Hardening)  
**Work Package:** WP-02 – Pre-M2.2 Thread-Safety, Cache & Listener Hardening  
**Revision:** `1.3`  
**Mode:** `PLAN & DESIGN ONLY — NO SOURCE EDITS — NO BUILD — NO IMPLEMENTATION TESTS — NO DEPLOY`  
**Date:** 2026-12-02  

---

## 1. Confirmed Owner Decisions for WP-02 (`5/5 APPROVED` via `/grill-me` on `2026-12-02`)

| Decision ID | Topic | Owner Decision (Confirmed) | Status |
|---|---|---|---|
| **`WP02-D1`** | Official Work Package Register (`WP-01`–`WP-06`) & `WP-02` Identity | `WP-02 = Pre-M2.2 Thread-Safety, Cache & Listener Hardening`; `WP-03 = CharacterRepository.updateBatch`; `WP-04 = M2.2a`; `WP-05 = M2.2b`; `WP06 = M2.2c` | `APPROVED` |
| **`WP02-D2`** | `WP-02` In-Scope Findings | Đóng `4` nhóm: `StatManager` (`STAT-01..03`/`G1`), `AshenCommand` (`ADM-01..02`), `CharacterManager`/`PlayerConnectionListener` (`CM-01..03`, `C3`), `DatabaseManager.executeSync()` (`SYNC-01`). Loại trừ `D3` (`synchronous=FULL`) và `WP-03` (`updateBatch`) | `APPROVED` |
| **`WP02-D3`** | `CM-01` (`CharacterManager.setTutorialCompleted()`) | **Copy-on-Write** (`cached.copy()` -> mutate copy -> `cache.put`), giữ nguyên `CharacterData` mutable & `WP01-OPEN-02 Minimal Fail-Closed` | `APPROVED` |
| **`WP02-D4`** | `STAT-02` (`StatManager.notifyListeners()` Thread Contract) | **Option A:** Cho phép gọi `recalculate`/`notifyListeners` từ Main Thread hoặc `ashen-db-worker`; bắt buộc listener đụng Bukkit API tự dispatch về Main Thread + `try/catch (RuntimeException)` cô lập + `unregisterListener` | `APPROVED` |
| **`WP02-OPEN-01`** | `SYNC-01` (`DatabaseManager.executeSync()` Visibility) | **Option A:** Đổi `executeSync()` từ `public` sang **package-private** (`com.ashenrealms.rpg.database`) — `0` production callsites; tests truy cập qua đúng một test-only bridge cùng package; giữ `database/` thuần Java không import `org.bukkit` | `APPROVED` |

*(Ghi chú: Toàn bộ `8/8` Owner Decisions của `WP-01` [`WP01-Q1..Q3`, `WP01-OPEN-01..05`] cũng đã được Owner chốt đầy đủ: `WP01-OPEN-04 = Option B [76B]` và `WP01-OPEN-05 = Option A [Preserve sequence_no]`.)*

---

## 2. Pending Decisions and Authorization

- **None (`0` open design decisions remaining for `WP-02`).**
- Không còn quyết định thiết kế đang mở.
- Project Owner đã cấp quyền tiếp tục dự án trong cuộc hội thoại Codex hiện tại; quyền đó được dùng để triển khai và chạy kiểm thử WP-02.
- Build đóng gói JAR, chạy Paper server và deploy chưa được thực hiện trong báo cáo này.

---

## 3. Revision History

| Revision | Date | Reason | Author |
|---|---|---|---|
| `1.0` | `2026-12-02` | Khởi tạo Owner Decision Register cho `WP-02` (`4` quyết định đã khóa qua `/grill-me`, `1` câu hỏi chi tiết `WP02-OPEN-01` chờ chốt). | Senior Architect / Tech Lead |
| `1.2` | `2026-12-02` | Ghi nhận Owner chốt `WP02-OPEN-01 = Option A` (package-private `executeSync()`), `WP01-OPEN-04 = Option B (76B)`, và `WP01-OPEN-05 = Option A`; không còn câu hỏi thiết kế mở cho `WP-02`. | Senior Architect / Tech Lead |
| `1.3` | `2026-12-02` | Ghi nhận quyền triển khai WP-02 do Project Owner cấp trong Codex; làm rõ test-only bridge là callsite duy nhất ngoài production; xem `WP02_08_IMPLEMENTATION_REPORT.md`. | Senior Architect / Tech Lead |
