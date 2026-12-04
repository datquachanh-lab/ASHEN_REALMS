# CHARACTER CACHE SERIALIZATION SUPPLEMENT (`CHARACTER_CACHE_SERIALIZATION_SUPPLEMENT.md`)

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Giai đoạn:** Source Audit Phase 1 — Supplemental Verification **TASK E**  
**Chế độ:** `AUDIT ONLY — NO IMPLEMENTATION — NO BUILD — NO DEPLOY`  
**Ngày kiểm toán:** 2026-12-02  

---

## 1. Complete Inventory of `CharacterManager.cache` Mutations

Khai báo tại `CharacterManager.java:32`:
`private final Map<UUID, CharacterData> cache = new ConcurrentHashMap<>();`

| # | Method | Lines | Mutation on `cache` | Execution Thread | `CharacterData` Handling |
|---|---|---|---|---|---|
| 1 | `loadPlayer` | `71–76` | `cache.put(uuid, data)` (nếu `onlineSessions.contains(uuid)`); `cache.remove(uuid)` (nếu DB rỗng) | `ashen-db-worker` (`supplyAsync`) | Trả về `Optional.of(data.copy())` (`74`) |
| 2 | `selectRace` | `140, 148, 160` | `cache.put(uuid, created)` hoặc `cache.put(uuid, existing)` | `ashen-db-worker` (`supplyAsync`) | Object mới tạo trong task DB |
| 3 | `selectClass` | `207, 218` | `cache.put(uuid, existing)` | `ashen-db-worker` (`supplyAsync`) | Object mới đọc từ DB trong task |
| 4 | `setTutorialCompleted` | `232–236` | `cache.get(uuid)` -> **`cached.setTutorialCompleted(completed)` & `cached.setUpdatedAt(...)`** | `ashen-db-worker` (`supplyAsync`) | **In-place mutation** trên object đang nằm trong `cache`, không gọi `cache.put` |
| 5 | `adminSetRace` | `254, 265` | `cache.put(uuid, created)` hoặc `cache.put(uuid, existing)` | `ashen-db-worker` (`supplyAsync`) | Object mới tạo/đọc từ DB |
| 6 | `adminSetClass` | `291` | `cache.put(uuid, existing)` | `ashen-db-worker` (`supplyAsync`) | Object mới đọc từ DB |
| 7 | `adminSetLevel` | `312` | `cache.put(uuid, existing)` | `ashen-db-worker` (`supplyAsync`) | Object mới đọc từ DB |
| 8 | `adminResetCharacter` | `322` | `cache.remove(uuid)` | `ashen-db-worker` (`supplyAsync`) | Xóa sau `repository.deleteByUuid` |
| 9 | `unloadPlayer` | `344` | `CharacterData removed = cache.remove(uuid);` | `ashen-db-worker` (`runAsync`) | Copy snapshot (`348`) rồi `repository.update` (`350`) |
| 10 | `saveAllBlocking` | `365, 395` | `cache.clear()` (cùng `onlineSessions.clear()`, `loadingPlayers.clear()`) | **Bukkit Main Thread** (`AshenRPG.onDisable()` -> `shutdownWithFlush`) | Đọc `cache.values()`, gọi `data.copy()` (`382`), chỉ clear nếu `flushed == true` (`394`) |

*(Lưu ý: `onlineSessions` và `loadingPlayers` tại dòng `33–34` cũng bị mutate trên **Bukkit Main Thread** trong `loadPlayer:59-60` và `unloadPlayer:336-337`, còn `loadingPlayers.remove(uuid)` ở `loadPlayer:78` chạy trên `ashen-db-worker`.)*

---

## 2. Layer-by-Layer Thread-Safety & Serialization Analysis

### 2.1. DB Task Serialization (`DatabaseManager.java:148-152, 252-285`)
- **Verified Fact (`HIGH` confidence):** `dbExecutor = Executors.newSingleThreadExecutor(...)` đặt tên thread là `ashen-db-worker`. Mọi lambda truyền qua `databaseManager.supplyAsync(...)` và `runAsync(...)` được xếp hàng FIFO và chạy tuần tự từng tác vụ một trên duy nhất thread `ashen-db-worker` (chừng nào executor chưa shutdown và tác vụ trước không bị treo vô hạn).

### 2.2. Cache Map Operation Safety (`CharacterManager.java:32`)
- **Verified Fact (`HIGH` confidence):** `cache` là `ConcurrentHashMap<UUID, CharacterData>`. Các thao tác ở mức Map (`put`, `get`, `remove`, `clear`, duyệt `values()`) đều an toàn cấu trúc (không gây `ConcurrentModificationException` hay hỏng bucket nội bộ khi đọc từ Main Thread đồng thời với `ashen-db-worker`).

### 2.3. `CharacterData` Object Mutation Safety (`CharacterData.java:12-205`, `CharacterManager.java:232-236`)
- **Verified Finding (`HIGH` confidence, Static Verification):** `ConcurrentHashMap` **KHÔNG** bảo vệ các field mutable bên trong đối tượng `CharacterData` lưu trong nó.
  - `CharacterData` (`14–25`) có các field thường (non-`final`, non-`volatile`) gồm `username`, `race`, `playerClass`, `level`, `xp`, `currentFloor`, `gold`, `guildId`, `tutorialCompleted`, `updatedAt`.
  - Trong `setTutorialCompleted()` (`CharacterManager.java:232-236`):
    ```java
    CharacterData cached = cache.get(uuid);
    if (cached != null) {
        cached.setTutorialCompleted(completed);
        cached.setUpdatedAt(Instant.now().toEpochMilli());
    }
    ```
    Mutation này xảy ra trên `ashen-db-worker` mà không tạo bản sao mới và không gọi `cache.put(...)`. Trong khi đó `getCached()` (`96-97`) và `findCharacter()` (`105-107`) gọi `data.copy()` trên **Bukkit Main Thread** mà không có cạnh *happens-before* giữa lần ghi `setTutorialCompleted` và lần đọc `copy()`.
  - Ngược lại, `CharacterManager` **không** làm rò rỉ tham chiếu `CharacterData` ra ngoài cache (mọi API trả về đều dùng `.copy()`).

### 2.4. Global Cache Mutation Ordering & Shutdown Overlap (`DatabaseManager.java:358-431`, `CharacterManager.java:363-400`)
- **Verified Fact (`HIGH` confidence):** Single-thread `dbExecutor` **KHÔNG** bảo đảm thứ tự toàn cục (global ordering) cho mọi mutation/continuation liên quan đến cache:
  1. **`saveAllBlocking()` vs Outstanding DB Tasks (Normal vs Timeout Shutdown):**
     - Trong trường hợp shutdown bình thường (`DatabaseManager.java:365-379`), `dbExecutor.shutdown()` được gọi trước, rồi `dbExecutor.awaitTermination(5000ms)` (hoặc `shutdownNow()` + `2000ms`). Nếu worker kết thúc sạch (`workerTerminatedCleanly == true`), **không có** sự chồng chéo giữa `saveAllBlocking()` và `ashen-db-worker`.
     - **Tuy nhiên**, nếu worker bị treo quá `5000ms + 2000ms` (`workerTimedOutDuringShutdown = true`, dòng `388`), `shutdownWithFlush()` **vẫn tiếp tục gọi `preCloseFlush.getAsBoolean()`** (`420`), tức `CharacterManager.saveAllBlocking()` chạy trên **Bukkit Main Thread** trong khi `ashen-db-worker` vẫn còn sống!
     - Nếu worker đang kẹt *bên trong* `connectionLock`, `executeSyncWithTimeout` (`DatabaseManager.java:310-314`) từ chối ngay (`SQLException`), `flushed` giữ nguyên `false` và `cache.clear()` **không** chạy (`CharacterManager.java:394`). Nhưng nếu worker kẹt *ngoài* `connectionLock` (ví dụ ngay trước `connectionLock.lock()` hoặc trong phần cập nhật `cache` sau khi nhả lock), `saveAllBlocking()` có thể chạy song song với `ashen-db-worker`!
  2. **Asynchronous Shutdown Race (`onPlayerQuit` vs `onDisable`):**
     - `AshenRPG.onDisable()` (`137`) hủy Bukkit tasks trước, rồi gọi `shutdownWithFlush()`. Mọi task `supplyAsync`/`runAsync` đã vào hàng đợi trước `dbExecutor.shutdown()` sẽ được chạy nốt trong 5s drain; mọi lời gọi sau khi `shuttingDown = true` bị từ chối bằng `failedFuture` (`DatabaseManager.java:254-255`).
     - Các `CompletableFuture` continuation (`.whenComplete`, `.thenCompose`, `.thenApply` trong `PlayerConnectionListener` và `AshenCommand`) không chạy trên `dbExecutor` theo thứ tự FIFO của worker nếu future hoàn thành trước (như `findCharacter` cache hit trả `completedFuture` chạy trên caller thread).

---

## 3. Summary Distinction Matrix

| Aspect | Protected by Current Code? | Mechanism / Gap | Verification |
|---|---|---|---|
| **DB task serialization** | **Có** (khi worker không treo) | `Executors.newSingleThreadExecutor` (`ashen-db-worker`) | Static |
| **Cache map operation safety** | **Có** | `ConcurrentHashMap` | Static |
| **`CharacterData` object mutation safety** | **Một phần (Thiếu tại `setTutorialCompleted`)** | Các hàm khác tạo object mới + `cache.put`; `setTutorialCompleted` mutate in-place không `volatile` | Static |
| **Global lifecycle ordering** | **Không tuyệt đối** | `saveAllBlocking()` chạy trên Main Thread nếu worker timeout; `CompletableFuture` continuations không qua `dbExecutor` | Static (xác suất timeout cần Runtime) |
