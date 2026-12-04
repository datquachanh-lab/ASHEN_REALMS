# CHARACTER MANAGER CACHE AUDIT (`CHARACTER_MANAGER_CACHE_AUDIT.md`)

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Giai đoạn:** Source Audit Phase 1 — **TASK A**  
**Chế độ:** `AUDIT ONLY — NO IMPLEMENTATION`  
**Ngày kiểm toán:** 2026-12-02  

---

## 1. Scope & Files Inspected

- **Phạm vi:** Toàn bộ khai báo cache, đọc/ghi/thay thế/xóa cache, luồng thực thi (`Bukkit Main Thread` vs `ashen-db-worker`), tính nguyên tử và vòng đời session trong `CharacterManager` cùng toàn bộ callsites liên quan.
- **Tệp đã đọc trực tiếp:**
  - `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java` (lines `1–415`)
  - `src/main/java/com/ashenrealms/rpg/character/CharacterData.java` (lines `1–205`)
  - `src/main/java/com/ashenrealms/rpg/listeners/PlayerConnectionListener.java` (lines `1–196`)
  - `src/main/java/com/ashenrealms/rpg/gui/GuiManager.java` (lines `140–293`)
  - `src/main/java/com/ashenrealms/rpg/commands/AshenCommand.java` (lines `1–445, 595–740`)
  - `src/main/java/com/ashenrealms/rpg/AshenRPG.java` (lines `1–216`)

---

## 2. Inventory: Cache Declarations & All Mutations

### 2.1. Khai báo cấu trúc lưu trữ (`CharacterManager.java:32-34`)
- `private final Map<UUID, CharacterData> cache = new ConcurrentHashMap<>();` (line `32`)
- `private final Set<UUID> onlineSessions = ConcurrentHashMap.newKeySet();` (line `33`)
- `private final Set<UUID> loadingPlayers = ConcurrentHashMap.newKeySet();` (line `34`)

### 2.2. Bảng Truy vết Toàn bộ Reads / Writes / Removals / Replacements

| Method | Lines | Operation | Thread Context | Guard / Defensive Copy |
|---|---|---|---|---|
| `loadPlayer` | `59–60` | `onlineSessions.add(uuid)`, `loadingPlayers.add(uuid)` | Caller (`Bukkit Main Thread` từ `PlayerJoinEvent`) | — |
| `loadPlayer` | `71–76` | `cache.put(uuid, data)` (nếu `onlineSessions.contains(uuid)`), hoặc `cache.remove(uuid)` (nếu player mới chưa có DB row) | `ashen-db-worker` (`databaseManager.supplyAsync`) | Trả về `Optional.of(data.copy())` (`74`) |
| `loadPlayer` | `78` | `loadingPlayers.remove(uuid)` | `whenComplete` (`ashen-db-worker`) | — |
| `getCached` | `92–98` | `cache.get(uuid)` | Caller (`Main Thread` từ `AshenCommand`, `GuiManager`, `GuiListener`) | Trả về `data.copy()` (`97`) |
| `findCharacter` | `103–110` | `cache.get(uuid)` (hit) hoặc `supplyAsync` (miss) | Hit: `Caller Thread`; Miss: `ashen-db-worker` | Hit trả `cached.copy()` (`107`); Miss đọc DB |
| `selectRace` | `140, 148, 160` | `cache.put(uuid, created/existing)` | `ashen-db-worker` | Kiểm tra `onlineSessions.contains(uuid)` (hoặc `\|\| cache.containsKey(uuid)`) |
| `selectClass` | `207, 218` | `cache.put(uuid, existing)` | `ashen-db-worker` | `onlineSessions.contains(uuid) \|\| cache.containsKey(uuid)` |
| `setTutorialCompleted` | `232–236` | `cached = cache.get(uuid)` -> **`cached.setTutorialCompleted(...)` & `cached.setUpdatedAt(...)`** | `ashen-db-worker` | **Mutate trực tiếp object trong `cache`**, không `cache.put` |
| `adminSetRace` | `254, 265` | `cache.put(uuid, created/existing)` | `ashen-db-worker` | `onlineSessions` / `cache.containsKey` |
| `adminSetClass` | `291` | `cache.put(uuid, existing)` | `ashen-db-worker` | `onlineSessions` / `cache.containsKey` |
| `adminSetLevel` | `312` | `cache.put(uuid, existing)` | `ashen-db-worker` | `onlineSessions` / `cache.containsKey` |
| `adminResetCharacter` | `322` | `cache.remove(uuid)` | `ashen-db-worker` | Chạy sau `repository.deleteByUuid` |
| `unloadPlayer` | `336–337` | `onlineSessions.remove(uuid)`, `loadingPlayers.remove(uuid)` | Caller (`Bukkit Main Thread` từ `PlayerQuitEvent`) | — |
| `unloadPlayer` | `341–350` | `if (onlineSessions.contains(uuid)) return;` -> `cache.remove(uuid)` -> `removed.copy()` -> `repository.update` | `ashen-db-worker` (`databaseManager.runAsync`) | Guard chống ghi đè nếu rejoin nhanh |
| `saveAllBlocking` | `363–400` | Đọc `cache.values()`, `data.copy()`, ghi DB qua `executeSyncWithTimeout`, sau đó `cache.clear()` / `onlineSessions.clear()` / `loadingPlayers.clear()` | `Bukkit Main Thread` (`AshenRPG.onDisable()` qua `shutdownWithFlush`) | Chỉ clear nếu `flushed == true` (`394`) |

---

## 3. Findings

### Finding `CM-01`: In-Place Mutation trên Object `CharacterData` trong `setTutorialCompleted()` thiếu Happens-Before Visibility
- **Severity:** `MEDIUM`
- **Status:** `VERIFIED`
- **File path:** `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java` & `CharacterData.java`
- **Exact line range:** `CharacterManager.java:227-240` (đặc biệt `231-237`), `CharacterData.java:18-25, 168-170, 180-182, 189-204`
- **Relevant source excerpt:**
  ```java
  boolean updated = repository.updateTutorialCompleted(conn, uuid, completed);
  if (updated) {
      CharacterData cached = cache.get(uuid);
      if (cached != null) {
          cached.setTutorialCompleted(completed);
          cached.setUpdatedAt(Instant.now().toEpochMilli());
      }
  }
  ```
- **Technical explanation (Source-confirmed fact + Static analysis inference):**
  `CharacterData` là lớp **mutable** với các field thường (`private boolean tutorialCompleted;`, `private long updatedAt;`, không `volatile`, không đồng bộ). Trong khi mọi phương thức khác (`selectRace`, `selectClass`, `adminSet*`) đều tạo object mới từ DB rồi gọi `cache.put(uuid, existing)`, riêng `setTutorialCompleted` lại lấy reference `cached` từ `ConcurrentHashMap` và mutate trực tiếp trên `ashen-db-worker`. Đồng thời, `getCached()` (`96-97`) và `findCharacter()` (`105-107`) gọi `data.copy()` trên `Bukkit Main Thread`.
- **Impact:** Theo Java Memory Model, Main Thread đọc `cached.copy()` không có cạnh happens-before từ lần ghi `setTutorialCompleted`/`setUpdatedAt` trên `ashen-db-worker` (có thể đọc giá trị cũ tạm thời). Ngoài ra, nếu một method mới trong tương lai giữ reference `CharacterData` chưa copy hoặc mutate song song, sẽ phát sinh race condition.
- **Recommendation:** Khi cập nhật `setTutorialCompleted`, nên tạo bản sao (`CharacterData updatedCopy = cached.copy()`, set field trên bản sao) rồi gọi `cache.replace(uuid, cached, updatedCopy)` hoặc `cache.put(uuid, updatedCopy)` trên `ashen-db-worker` (hoặc chuyển `CharacterData` thành immutable snapshot).
- **Confidence level:** `HIGH` (verified in source).

### Finding `CM-02`: Phân tách Luồng Continuation của `findCharacter()` & Thứ tự Thực thi Ngoài `ashen-db-worker`
- **Severity:** `MEDIUM`
- **Status:** `VERIFIED`
- **File path:** `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java`
- **Exact line range:** `CharacterManager.java:23-24, 103-110, 363-400`
- **Relevant source excerpt:**
  ```java
  CharacterData cached = cache.get(uuid);
  if (cached != null) {
      return CompletableFuture.completedFuture(Optional.of(cached.copy()));
  }
  return databaseManager.supplyAsync(conn -> repository.findByUuid(conn, uuid));
  ```
- **Technical explanation (Source-confirmed fact):**
  Javadoc tại dòng `23-24` ghi mọi cache mutation và DB operation được sắp xếp trên `ashen-db-worker`. Thực tế:
  1. `findCharacter()` trả `completedFuture` khi cache hit (callback `.whenComplete`/`.thenApply` chạy **trên caller thread**, ví dụ Main Thread) nhưng trả `supplyAsync` future khi cache miss (callback chạy **trên `ashen-db-worker`**). Xem thêm Task D (`AshenCommand.handleAdminInfo`).
  2. `saveAllBlocking()` chạy trên Main Thread trong `onDisable()`. Nếu `dbExecutor` bị timeout trong `shutdownWithFlush()` (`DatabaseManager.java:388`), một worker bị kẹt vẫn có thể tồn tại song song khi `saveAllBlocking` chạy (dù `executeSyncWithTimeout` có khóa `connectionLock` và fail-closed khi worker giữ lock).
- **Impact:** Caller dùng `findCharacter().whenComplete(...)` dễ nhầm thread thực thi giữa online hit (Main Thread) và offline miss (`ashen-db-worker`).
- **Recommendation:** Chuẩn hóa quy ước không xử lý logic Bukkit/cache ngoài `runSync(...)` trong continuation của `findCharacter()`.
- **Confidence level:** `HIGH`.

### Finding `CM-03`: Nguy cơ Stale `StatManager.statsCache` khi Player Quit Giữa `loadPlayer` và `recalculate`
- **Severity:** `MEDIUM`
- **Status:** `VERIFIED` (Static race window; `Runtime-dependent behavior` để tái hiện)
- **File path:** `src/main/java/com/ashenrealms/rpg/listeners/PlayerConnectionListener.java` & `CharacterManager.java`
- **Exact line range:** `PlayerConnectionListener.java:136-150, 185-195`; `CharacterManager.java:59-78, 332-355`
- **Relevant source excerpt:**
  ```java
  // completeJoinAsync (ashen-db-worker):
  if (!stillOnlineCheck.getAsBoolean() || !characterManager.isOnlineSession(uuid)) { ... }
  ...
  CharacterStats stats = persistedCharacter
          ? statManager.recalculate(data)
          : statManager.recalculateUnassigned(uuid);
  ```
- **Technical explanation (Static analysis inference dựa trên source):**
  Trong `onPlayerQuit` (`185-195`), Main Thread gọi `statManager.invalidate(uuid)` (`192`) và `characterManager.unloadPlayer(uuid)` (`194`). Nếu player thoát đúng vào cửa sổ **sau khi** `completeJoinAsync` kiểm tra `isOnlineSession` (`138`) và **trước/trong khi** gọi `statManager.recalculate` (`148-149`), thì `recalculate` trên `ashen-db-worker` sẽ ghi entry vào `StatManager.statsCache` **sau** `statManager.invalidate(uuid)` của Main Thread.
- **Impact:** Một entry `CharacterStats` mồ côi của player đã offline có thể nằm lại trong `statsCache` (bị dọn nếu player đó join lại hoặc khi server tắt, nhưng vẫn là stale cache). Lưu ý `ResourceManager` có check lại `isOnlineSession` ở dòng `154` và gọi `unloadAndSaveAsync(uuid)` ở dòng `156`, nhưng **không** gọi lại `statManager.invalidate(uuid)` trong nhánh `SESSION_INVALIDATED` (`153-159`).
- **Recommendation:** Gọi `statManager.invalidate(uuid)` bên trong nhánh `SESSION_INVALIDATED` (`PlayerConnectionListener.java:153-159`) hoặc đồng bộ hóa vòng đời `StatManager` qua `ashen-db-worker` / Main Thread.
- **Confidence level:** `HIGH` (race window xác nhận qua đọc source; xác suất kích hoạt phụ thuộc timing runtime).

### Finding `CM-04`: `CharacterManager` Bảo vệ Tốt Tham chiếu Rời Khỏi Cache (`copy()`) và Thứ tự Ghi DB Trước Cache
- **Severity:** `INFO`
- **Status:** `VERIFIED`
- **File path:** `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java`
- **Exact line range:** `74, 97, 107, 135-141, 153-161, 212-219, 252-267, 285-293, 310-313, 348-350, 382-384`
- **Technical explanation (Source-confirmed fact):**
  - Không có phương thức nào trả trực tiếp reference `CharacterData` từ `cache` ra ngoài (`getCached`, `findCharacter`, `loadPlayer` đều gọi `.copy()`).
  - Tất cả lệnh ghi (`selectRace`, `selectClass`, `adminSetRace`, `adminSetClass`, `adminSetLevel`, `setTutorialCompleted`, `adminResetCharacter`) đều thực hiện `repository.*(conn, ...)` **trước** rồi mới cập nhật `cache` nếu DB thành công. Vì vậy không xảy ra tình trạng DB ghi thất bại mà cache vẫn giữ dữ liệu giả.
  - Vì mọi tác vụ `supplyAsync` / `runAsync` xếp hàng tuần tự trên single-thread `ashen-db-worker`, hai async operations trên cùng một nhân vật trong `CharacterManager` được tuần tự hóa FIFO và không xảy ra lost update do ghi DB song song.
- **Confidence level:** `HIGH`.

### Finding `CM-05`: Chưa có API XP / Death XP Penalty trong `CharacterManager`
- **Severity:** `INFO`
- **Status:** `PROPOSED` / `MISSING` (trong source M2.1)
- **File path:** `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java`
- **Technical explanation:** Hiện chỉ có `adminSetLevel` (`298-316`). Không có hàm `addXp`, `setXp`, hay `applyDeathXpPenaltyAsync` trong `src/main/java`.

---

## 4. Risk Assessment & Missing Evidence

- **Đánh giá rủi ro tổng thể:** `LOW–MEDIUM`. Thiết kế single-thread `ashen-db-worker` + `data.copy()` + `onlineSessions` guard giải quyết tốt hầu hết race condition DB-vs-cache của M2.1. Chỉ còn 3 điểm cần siết cho M2.2: `setTutorialCompleted` in-place mutation (`CM-01`), `SESSION_INVALIDATED` không invalidate `statManager` (`CM-03`), và chuẩn hóa thread contract của `findCharacter` (`CM-02`).
- **Missing Evidence / Giới hạn phân tích tĩnh:** Không chạy unit test hay runtime Paper server trong đợt audit này (theo lệnh `AUDIT ONLY`); xác suất xảy ra race window `CM-01`/`CM-03` phụ thuộc timing runtime.

## 5. Questions Requiring Owner Decisions

1. Khi triển khai XP / Death Penalty ở M2.2 (`CM-05` / `D1`), Owner xác nhận có chuyển `CharacterData` sang immutable record hoặc ép `setTutorialCompleted`/XP update luôn tạo bản sao mới + `cache.put` không?
