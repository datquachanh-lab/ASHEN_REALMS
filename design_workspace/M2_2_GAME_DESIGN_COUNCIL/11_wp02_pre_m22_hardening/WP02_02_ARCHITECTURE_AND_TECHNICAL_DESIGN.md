# WP02_02 – ARCHITECTURE & TECHNICAL DESIGN (`WP02_02_ARCHITECTURE_AND_TECHNICAL_DESIGN.md`)

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.2 – Combat & Skill Foundation (Pre-M2.2 Hardening)  
**Work Package:** WP-02 – Pre-M2.2 Thread-Safety, Cache & Listener Hardening  
**Revision:** `1.1`  
**Mode:** `PLAN & DESIGN ONLY — NO SOURCE EDITS — NO BUILD — NO IMPLEMENTATION TESTS — NO DEPLOY`  
**Date:** 2026-12-02  

---

## 1. Current Architecture (`VERIFIED` on M2.1 Baseline)

1. **`StatManager` (`src/main/java/com/ashenrealms/rpg/stats/StatManager.java`):**
   - `listeners` (`L30`) dùng `CopyOnWriteArrayList<StatChangeListener>`, `registerListener` (`L158-161`) gọi thẳng `listeners.add(listener)` không kiểm tra trùng lặp và không có `unregisterListener`.
   - `notifyListeners()` (`L189-193`) gọi thẳng `listener.onStatsRecalculated(uuid, previous, current)` không có `try/catch` và chạy trực tiếp trên thread gọi `recalculate()` / `recalculateUnassigned()` / `getOrCalculate()`.
   - `getOrCalculate(CharacterData)` (`L117-121`) khi cache miss gọi `recalculate(data)` (`L83-84`), ghi vào `statsCache` và gọi `notifyListeners()` ngay cả khi tra cứu offline.
2. **`AshenCommand.handleAdminInfo()` (`src/main/java/com/ashenrealms/rpg/commands/AshenCommand.java:249-277`):**
   - Gọi `characterManager.findCharacter(target.uuid()).whenComplete(...)`. Nếu player offline (cache miss), continuation chạy trên `ashen-db-worker`, gọi `statManager.getOrCalculate(data)` (`L265`), làm ô nhiễm `statsCache` vĩnh viễn (`ADM-01`) và có nguy cơ gọi `notifyListeners()` off-main-thread (`ADM-02`).
3. **`PlayerConnectionListener` & `CharacterManager` (`PlayerConnectionListener.java:74, 127-195`; `CharacterManager.java:59-78, 103-110, 232-236, 332-355`):**
   - `onPlayerJoin` (`L74`) truyền lambda `() -> plugin.isEnabled() && player.isOnline()` vào `completeJoinAsync`; lambda này bị gọi trên `ashen-db-worker` tại `L138` và `L153` (`C3`).
   - Nhánh `SESSION_INVALIDATED` (`L153-159`) gọi `resourceManager.unloadAndSaveAsync(uuid)` nhưng bỏ sót `statManager.invalidate(uuid)` (`CM-03`). Hơn nữa, nếu dùng `statManager.invalidate(uuid)` thuần theo `UUID` mà không kiểm tra thế hệ session (`sessionEpoch`), một join task cũ (`J1`) bị trễ có thể xóa nhầm `statsCache` của một session mới (`J2`) vừa reconnect trước khi `J1` kết thúc (`F-03`).
   - `CharacterManager.setTutorialCompleted()` (`L232-236`) mutate trực tiếp field của `CharacterData` trong `cache` trên `ashen-db-worker` mà không tạo bản sao mới (`CM-01`).
4. **`DatabaseManager.executeSync()` (`DatabaseManager.java:296-299`):**
   - Đang là `public`, gọi `executeWithConnection()` (chờ `connectionLock.lock()` vô hạn, không timeout). `0` callsites production (`VERIFIED`), nhưng có rủi ro dev M2.2 gọi nhầm trên Main Thread (`SYNC-01`).

---

## 2. Target Architecture & Component Responsibilities (`PROPOSED`)

| Component | Target Responsibilities |
|---|---|
| **`StatManager`** | (1) **Exception Handling Contract (`F-04`):** `notifyListeners()` bọc `try/catch (RuntimeException ex)` quanh từng listener, log `Level.WARNING` kèm tên class listener + `UUID`, rồi tiếp tục gọi các listener còn lại; tuyệt đối **không** bắt `Error`/`Throwable` của JVM.<br>(2) `registerListener()` kiểm tra `!listeners.contains(listener)` (hoặc `CopyOnWriteArraySet`); thêm `unregisterListener(StatChangeListener)`.<br>(3) **Option A Thread Contract (`F-01`):** `recalculate` / `recalculateUnassigned` / `notifyListeners` có thể chạy trên Main Thread hoặc `ashen-db-worker`. Mọi `StatChangeListener` **tuyệt đối không** gọi Bukkit `Player`/API trực tiếp trên worker thread; nếu cần thao tác Bukkit API, listener bắt buộc dispatch sang Main Thread (`BukkitScheduler.runTask(plugin, ...)`) và kiểm tra `plugin.isEnabled() && player.isOnline()` **bên trong Main Thread task đó** ngay trước khi thực thi.<br>(4) **Session-Epoch Cache Guard (`F-03`):** `statsCache` lưu `CachedStats(CharacterStats stats, long sessionEpoch)` (hoặc `invalidateIfEpoch(UUID uuid, long expectedEpoch)` dùng `ConcurrentHashMap.computeIfPresent` nguyên tử, **0** lock mới) để task cũ không ghi đè hoặc xóa nhầm session mới.<br>(5) Thêm `calculateSnapshotOnly(CharacterData)` thuần tính toán: chạy đủ `StatModifierProvider` + `customModifiers`, trả `CharacterStats` mới mà **không** ghi `statsCache` và **không** gọi `notifyListeners()`. |
| **`AshenCommand`** | `handleAdminInfo()` (`L265`): dùng `statManager.getStats(data.getUuid()).orElseGet(() -> statManager.calculateSnapshotOnly(data))` (chỉ đọc `statsCache` nếu đang online, ngược lại tính transient không ghi cache/không trigger listener), bọc `try/catch (RuntimeException)` báo lỗi sạch về `sender` qua `runSync(...)`. |
| **`CharacterManager`** | `setTutorialCompleted()` (`L232-236`): chuyển sang **Copy-on-Write** (`CharacterData updated = cached.copy(); updated.setTutorialCompleted(completed); updated.setUpdatedAt(...); cache.put(uuid, updated);`). Tài liệu hóa Javadoc `findCharacter()` về thread thực thi continuation (`completedFuture` vs `supplyAsync`). *(Xem Mục 3.1 về giới hạn Copy-on-Write vs bất biến — `F-02`.)* |
| **`PlayerConnectionListener`** | (1) **Zero Async Bukkit API (`F-01`, `C3`):** Loại bỏ hoàn toàn `player.isOnline()` khỏi `stillOnlineCheck` ở `onPlayerJoin` (`L74`). Async pipeline (`completeJoinAsync`) chỉ kiểm tra `sessionEpoch` & `characterManager.isOnlineSession(uuid)` thuần Java; `player.isOnline()` chỉ được kiểm tra trên Main Thread bên trong `runTask(...)` (`L80`).<br>(2) **Session-Epoch Race Guard (`F-03`):** Duy trì `ConcurrentHashMap<UUID, AtomicLong> sessionEpochs` tăng đơn điệu trên Main Thread ở cả `onPlayerJoin` và `onPlayerQuit` (không thêm lock). Truyền `joinEpoch` vào `completeJoinAsync`: nhánh `SESSION_INVALIDATED` (`L153-159`) và `LOAD_FAILED` (`L175-180`) chỉ gọi `statManager.invalidateIfEpoch(uuid, joinEpoch)` và chỉ unload `ResourceManager` khi chưa có session mới (`sessionEpochs.get(uuid).get() == joinEpoch`). |
| **`DatabaseManager`** | Thu hẹp `executeSync()` (`L296`) từ `public` xuống **package-private** (`com.ashenrealms.rpg.database`) theo `WP02-OPEN-01 = Option A (APPROVED)`, giữ nguyên `executeSyncWithTimeout()` cho `onDisable()` (`SYNC-01`). |

---

## 3. Memory Visibility & Session Race Analysis (`F-02`, `F-03`)

### 3.1. `CharacterData` Copy-on-Write & Memory Visibility (`F-02` — No Overclaim)

- **Phân biệt rõ Copy-on-Write với Structural Immutability:**
  - `CharacterData` (`CharacterData.java:12-25`) giữ nguyên các setter hiện có (không refactor thành immutable `record` theo Owner Decision `CM-01` / `WP02-D3`). Do đó, **`CharacterData` KHÔNG bất biến về mặt cấu trúc**.
  - `ConcurrentHashMap.put(uuid, updated)` chỉ bảo đảm **an toàn publication (*happens-before*)** cho các giá trị field đã được ghi **trước** thời điểm gọi `cache.put(...)` so với các thread gọi `cache.get(uuid)` sau đó, đồng thời bảo vệ các bản `copy()` đã phát hành trước đó khỏi bị mutate in-place bởi `setTutorialCompleted()`.
- **Kiểm toán mọi đường mutation của `CharacterData` trong `CharacterManager.java` (`VERIFIED`):**
  1. `loadPlayer` (`L67-72`): mutate `setUsername`/`setUpdatedAt` **trước** `cache.put(uuid, data)` -> an toàn publication.
  2. `selectRace`, `selectClass`, `adminSetRace`, `adminSetClass`, `adminSetLevel`: tạo/đọc object mới **trước** `cache.put(...)` -> an toàn publication.
  3. `unloadPlayer` (`L344-349`): `cache.remove(uuid)` trước khi gọi `removed.copy()` và `snapshot.setUpdatedAt(...)` -> không đụng object trong cache.
  4. `setTutorialCompleted` (`L232-236`): là đường **duy nhất** còn mutate in-place object đang nằm trong `cache` -> đóng kín bằng Copy-on-Write trong `WP-02`.
  *(Khuyến nghị quy ước: không bất kỳ code nào trong `WP-02..WP-06` được mutate trực tiếp instance `CharacterData` sau khi đã đưa vào `cache`.)*

### 3.2. Join / Quit / Rapid-Reconnect Session Race (`F-03`)

```mermaid
sequenceDiagram
    participant Main as Bukkit Main Thread
    participant Epochs as sessionEpochs (AtomicLong)
    participant Worker as ashen-db-worker
    participant SM as StatManager (statsCache)

    Main->>Epochs: onPlayerJoin(S1) -> epoch = 1
    Main->>Worker: completeJoinAsync(uuid, joinEpoch=1)
    Main->>Epochs: onPlayerQuit(S1) -> epoch = 2, invalidateIfEpoch(uuid, 2)
    Main->>Epochs: onPlayerJoin(S2) -> epoch = 3
    Main->>Worker: completeJoinAsync(uuid, joinEpoch=3)
    Worker->>SM: [Task J1] check isEpochCurrent(uuid, 1) == FALSE
    Note over Worker,SM: J1 enters SESSION_INVALIDATED -> calls invalidateIfEpoch(uuid, 1) -> NO-OP (epoch is 3!)
    Worker->>SM: [Task J2] check isEpochCurrent(uuid, 3) == TRUE -> recalculateWithEpoch(data, 3)
    Note over SM: S2 statsCache intact; 0 stale cache from S1; 0 accidental wipe of S2!
```

- **Chứng minh tính an toàn Lock Ordering DAG:** `sessionEpochs` là `ConcurrentHashMap<UUID, AtomicLong>` và `statsCache` dùng `computeIfPresent` không khóa lồng; **0** lock mới được thêm vào, bảo toàn 100% Lock Ordering DAG M2.1.

---

## 4. Revision History

| Revision | Date | Reason | Author |
|---|---|---|---|
| `1.0` | `2026-12-02` | Khởi tạo thiết kế kiến trúc kỹ thuật `WP-02` trên baseline M2.1 + WP-01 Rev 12. | Senior Architect / Tech Lead |
| `1.1` | `2026-12-02` | Đóng `F-01` (Main-Thread online check), `F-02` (bỏ overclaim effectively immutable, audit 4 đường mutation), `F-03` (`sessionEpoch` chống race reconnect), `F-04` (`RuntimeException` only), `F-06` (hợp đồng 2 giai đoạn). | Senior Architect / Tech Lead |
