# WP02_07 – FINAL DESIGN REVIEW (`WP02_07_FINAL_DESIGN_REVIEW.md`)

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.2 – Combat & Skill Foundation (Pre-M2.2 Hardening)  
**Work Package:** WP-02 – Pre-M2.2 Thread-Safety, Cache & Listener Hardening  
**Revision:** `1.3`  
**Mode:** `FINAL DESIGN REVIEW AND IMPLEMENTATION RESULT UPDATE`  
**Review Status:** `DESIGN BASELINE COMPLETE; POST-IMPLEMENTATION RESULTS RECORDED`  
**Implementation Authorization:** `GRANTED IN CODEX CONTINUATION`  
**Date:** 2026-12-02  

---

## 1. Scope Completeness (`VERIFIED`)

- Đã khóa chính thức **Work Package Register (`WP-01` – `WP-06`)** với Project Owner qua `/grill-me`: `WP-02` là **Pre-M2.2 Thread-Safety, Cache & Listener Hardening**, bao phủ `4` nhóm (`STAT-01..03`, `ADM-01..02`, `CM-01..03`/`C3`, `SYNC-01`).
- Ranh giới **Out of Scope** (`WP-01`, `WP-03` `updateBatch`, `D3` `synchronous=FULL`, `WP-04..06` Gameplay/Combat/Skills/HUD, immutable `CharacterData` refactor) được tách bạch nhất quán xuyên suốt `WP02_01` → `WP02_06`.

## 2. Architecture Consistency & Revision 1.1 Findings Closure (`VERIFIED`)

| Finding | Severity | Resolution in Revision 1.1 | Status |
|---|---|---|---|
| **`F-01`** | `HIGH` | Chuẩn hóa Option A Thread Contract: `StatChangeListener` & `completeJoinAsync` tuyệt đối không gọi Bukkit API trên worker; `player.isOnline()` chỉ chạy sau khi dispatch sang Main Thread (`WP02_01..03, 05`). | `CLOSED IN DOCS` |
| **`F-02`** | `HIGH` | Bỏ khẳng định quá mức *"effectively immutable"*; chỉ khẳng định *safe publication* trước `put()` và kiểm toán đủ 4 đường mutation của `CharacterData` (`WP02_01..03, 05`). | `CLOSED IN DOCS` |
| **`F-03`** | `HIGH` | Bổ sung `sessionEpoch` (`ConcurrentHashMap<UUID, AtomicLong>` + `invalidateIfEpoch` dùng `computeIfPresent`, **0** lock mới) kèm Sequence Diagram & kịch bản Quit+Reconnect (`WP02_01..05`). | `CLOSED IN DOCS` |
| **`F-04`** | `MEDIUM` | Thống nhất `try/catch (RuntimeException ex)` + `Level.WARNING` trong `notifyListeners()`; JVM `Error` không bị nuốt (`WP02_01..05`). | `CLOSED IN DOCS` |
| **`F-05`** | `MEDIUM` | Đồng bộ phép đếm QA trong design: 10 QA items gồm 9 hạng mục WP-02 và 1 regression item; implementation report ghi 121/121 test PASS. Paper scheduler runtime được giữ là `NOT TESTED` (`WP02_05, 08`). | `CLOSED; LIMITATION RECORDED` |
| **`F-06`** | `MEDIUM` | Mở rộng `WP02-QA-03` kiểm chứng 2 giai đoạn tách bạch callback thread (`ashen-db-worker`) và Main Thread execution cho Bukkit API (`WP02_02, 03, 05`). | `CLOSED IN DOCS` |

- `WP-02` **không** thêm lock mới, giữ nguyên Lock Ordering DAG M2.1, giữ nguyên tầng `database/` & `resources/` thuần Java, và giữ nguyên `SQLite Schema v2`.

## 3. Dependency Verification (`VERIFIED` Design-Level)

- **`WP-01` ↔ `WP-02`:** Không xung đột vùng code (`WP-01` tập trung vào `shutdownWithFlush` / `CharacterRecoveryLog` / `setQueryTimeout`, còn `WP-02` tập trung vào `StatManager`, `AshenCommand`, `setTutorialCompleted`, `PlayerConnectionListener` `sessionEpoch`, và visibility của `executeSync()`).
- **`WP-02` → `WP-04..06`:** `WP02-FR-01..07` giải quyết trực tiếp bẫy luồng `G1` và `CM-01..03` trước khi `WP-04` (`M2.2a`) và `WP-06` (`M2.2c` ActionBar HUD) được triển khai.

## 4. Risk Coverage & QA Results

- Toàn bộ `7` rủi ro (`WP02-R01` – `WP02-R07`) có phương án giảm thiểu trong `WP02_02`; 121/121 automated tests PASS theo `WP02_08`.
- `WP02-QA-03` đã xác minh unit thread contract; Paper scheduler runtime vẫn `NOT TESTED`.
- `WP02-R07` đã được kiểm tra: không có production caller của `executeSync()`; tests sử dụng một test-only package-local bridge.

## 5. Open Questions & Outstanding Owner Decisions

- **`WP02-OPEN-01` (`APPROVED — Option A`):** `DatabaseManager.executeSync()` là **package-private** (`com.ashenrealms.rpg.database`, giữ `database/` thuần Java); không có production caller, test access qua `TestDatabaseAccess`.
- **Không còn câu hỏi thiết kế mở cho `WP-02` (`5/5` Owner Decisions `APPROVED`).**
- **Các quyết định ở cấp dự án khác:**
  - `WP01-OPEN-04` (`Option B – 76B` state frame) và `WP01-OPEN-05` (`Option A – Preserve sequence_no`) của `WP-01` cũng đã được Owner **`APPROVED`** (`8/8` WP-01 Owner Decisions khóa đầy đủ).
  - Bảng `BASE-01..08` / `OWN-01..02` / `OPT-01..02` của `M2.2` (`07_owner_approval/OWNER_DECISION_REPORT.md`) thuộc phạm vi `WP-04..06`, chưa ảnh hưởng `WP-02`.

## 6. Implementation and Validation Assessment

- **Design Status:** **`DESIGN BASELINE COMPLETE`** (`5/5` WP-02 Owner Decisions approved).
- **Implementation Authorization:** **`GRANTED IN CODEX CONTINUATION`**.
- **Automated Test Status:** **`121/121 PASS`**, 0 failures/errors/skips.
- **Paper Runtime:** **`NOT TESTED`**; no deployment or server start was performed.
- Implementation details and protected-artifact hashes: `WP02_08_IMPLEMENTATION_REPORT.md`.

---

## 7. Revision History

| Revision | Date | Reason | Author |
|---|---|---|---|
| `1.0` | `2026-12-02` | Hoàn tất Final Design Review cho bộ tài liệu quy hoạch `WP-02` (`WP02_01`–`WP02_07`). | Senior Architect / Tech Lead |
| `1.1` | `2026-12-02` | Đóng toàn bộ `F-01`–`F-06` từ Review Findings Register và cập nhật trạng thái `REVISION 1.1 — PENDING RE-REVIEW`. | Senior Architect / Tech Lead |
| `1.2` | `2026-12-02` | Ghi nhận Owner phê duyệt `WP02-OPEN-01 = Option A` (và `WP01-OPEN-04/05`), chuyển trạng thái sang `DESIGN BASELINE COMPLETE — AWAITING IMPLEMENTATION AUTHORIZATION`. | Senior Architect / Tech Lead |
| `1.3` | `2026-12-02` | Ghi nhận quyền triển khai do Owner cấp trong Codex, kết quả 121/121 test và giới hạn Paper scheduler runtime chưa kiểm thử. | Senior Architect / Tech Lead |
