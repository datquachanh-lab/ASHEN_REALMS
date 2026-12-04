# WP02_04 – IMPLEMENTATION PLAN (`WP02_04_IMPLEMENTATION_PLAN.md`)

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.2 – Combat & Skill Foundation (Pre-M2.2 Hardening)  
**Work Package:** WP-02 – Pre-M2.2 Thread-Safety, Cache & Listener Hardening  
**Revision:** `1.2`  
**Mode:** `IMPLEMENTATION STATUS UPDATED — ORIGINAL PLAN RETAINED`  
**Implementation Authorization:** `GRANTED IN CODEX CONTINUATION` (see `WP02_08_IMPLEMENTATION_REPORT.md`)  
**Date:** 2026-12-02  

---

## 1. Work Breakdown Structure (WBS — `PROPOSED`)

| Task ID | Target File(s) | Work Description | Complexity | Preconditions |
|---|---|---|---|---|
| **`WP02-T1`** | `src/main/java/com/ashenrealms/rpg/stats/StatManager.java` | Bọc `try/catch (RuntimeException)` cô lập trong `notifyListeners()` (`STAT-01`, `F-04`), thêm dedup + `unregisterListener()` (`STAT-03`), cập nhật Javadoc Thread Contract **Option A** (`F-01`), thêm `invalidateIfEpoch(UUID, long)` (`F-03`), và thêm `calculateSnapshotOnly(CharacterData)` (`ADM-01`). | `LOW` | Owner Implementation Auth |
| **`WP02-T2`** | `src/main/java/com/ashenrealms/rpg/commands/AshenCommand.java` | Chuyển `handleAdminInfo()` (`L265`) sang `getStats(uuid)` read-only / `calculateSnapshotOnly(data)` + xử lý ngoại lệ tính toán sạch về `CommandSender` qua `runSync()` (`ADM-01`, `ADM-02`). | `LOW` | `WP02-T1` |
| **`WP02-T3`** | `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java` | Sửa `setTutorialCompleted()` (`L232-236`) sang Copy-on-Write (`cached.copy()` -> update -> `cache.put`) (`CM-01`, `F-02`) + bổ sung Javadoc continuation thread contract ở `findCharacter()` (`CM-02`). | `LOW` | Owner Implementation Auth |
| **`WP02-T4`** | `src/main/java/com/ashenrealms/rpg/listeners/PlayerConnectionListener.java` | Loại bỏ `player.isOnline()` khỏi async `completeJoinAsync` (`L74`, `C3`, `F-01`), thêm `sessionEpochs` (`ConcurrentHashMap<UUID, AtomicLong>`) tăng khi join/quit, và dùng `invalidateIfEpoch(uuid, joinEpoch)` ở nhánh `SESSION_INVALIDATED` / `LOAD_FAILED` (`CM-03`, `F-03`). | `LOW–MEDIUM` | `WP02-T1`, `WP02-T3` |
| **`WP02-T5`** | `src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java` | Thu hẹp `executeSync()` (`L296`) từ `public` xuống **package-private** (`com.ashenrealms.rpg.database`) theo `WP02-OPEN-01 = Option A (APPROVED)` (không có production caller; test dùng một bridge package-local) (`SYNC-01`). | `LOW` | Owner Implementation Auth |
| **`WP02-T6`** | `src/test/java/com/ashenrealms/rpg/...` | Bổ sung unit/concurrency tests cho `WP-02` (`WP02-QA-01..10`) và chạy hồi quy toàn bộ `110/110` tests M2.1. | `MEDIUM` | `WP02-T1..T5` |

---

## 2. Suggested Execution Order & Dependencies

```
WP02-T1 (StatManager) ──┬──> WP02-T2 (AshenCommand) ──┐
                        │                             ├──> WP02-T6 (WP-02 Unit/Concurrency + 110+ Regression)
WP02-T3 (CharacterMgr) ─┴──> WP02-T4 (JoinListener) ──┤
                                                      │
WP02-T5 (DatabaseManager.executeSync) ────────────────┘
```

- **Độc lập với WP-01:** `WP-02` có thể thực hiện trước, song song (khác vùng hàm), hoặc sau `WP-01` mà không gây xung đột `DatabaseManager.shutdownWithFlush()` hay `CharacterRecoveryLog`.

---

## 3. Rollback Considerations

- Mọi thay đổi của `WP-02` là cục bộ trên 5 file Java (`StatManager`, `AshenCommand`, `CharacterManager`, `PlayerConnectionListener`, `DatabaseManager`), **không** chạm `SQLite Schema v2`, **không** đổi định dạng file YAML hay recovery log.
- Nếu phát hiện bất kỳ hồi quy nào trên `110/110` M2.1 tests hoặc Paper `1.21.4` runtime, có thể rollback sạch từng file về baseline `MILESTONE_2_1_BASELINE_FREEZE.md` (đã khóa SHA-256) mà không cần migration ngược.

---

## 4. Execution Status

- `WP02-T1..T6`: implemented; 121/121 tests pass (110 existing M2.1 regression tests + 11 WP-02 tests).
- Paper scheduler runtime and server startup were not tested. See `WP02_08_IMPLEMENTATION_REPORT.md` for evidence and remaining checks.

## 5. Revision History

| Revision | Date | Reason | Author |
|---|---|---|---|
| `1.0` | `2026-12-02` | Khởi tạo Implementation Plan (Design-Only) cho `WP-02`. | Senior Architect / Tech Lead |
| `1.1` | `2026-12-02` | Bổ sung `invalidateIfEpoch` vào `WP02-T1` & `sessionEpochs` vào `WP02-T4` (`F-03`), khóa `RuntimeException` (`F-04`). | Senior Architect / Tech Lead |
| `1.2` | `2026-12-02` | Ghi nhận `WP02-T1..T6` đã triển khai, kết quả test và Paper runtime còn NOT TESTED trong `WP02_08`. | Senior Architect / Tech Lead |
