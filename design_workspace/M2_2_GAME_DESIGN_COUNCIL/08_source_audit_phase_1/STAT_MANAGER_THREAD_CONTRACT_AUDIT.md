# STAT MANAGER THREAD CONTRACT AUDIT (`STAT_MANAGER_THREAD_CONTRACT_AUDIT.md`)

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Giai đoạn:** Source Audit Phase 1 — Supplemental Verification **TASK G**  
**Chế độ:** `AUDIT ONLY — NO IMPLEMENTATION — NO BUILD — NO DEPLOY`  
**Ngày kiểm toán:** 2026-12-02  

---

## 1. Complete Callsite Table (`recalculate`, `recalculateUnassigned`, `getOrCalculate`)

Toàn bộ các callsites trong `src/main/java` (xác minh tĩnh 100%):

| # | Method Called | File & Line | Caller Chain | Execution Thread |
|---|---|---|---|---|
| 1 | `statManager.recalculate(data)` | `PlayerConnectionListener.java:148` | `onPlayerJoin` (`69`) -> `completeJoinAsync` (`127`) -> `loadPlayer().thenCompose(...)` | **`ashen-db-worker` (Async)** |
| 2 | `statManager.recalculateUnassigned(uuid)` | `PlayerConnectionListener.java:149` | `onPlayerJoin` (`69`) -> `completeJoinAsync` (`127`) -> `loadPlayer().thenCompose(...)` | **`ashen-db-worker` (Async)** |
| 3 | `statManager.getOrCalculate(data)` | `AshenCommand.java:265` | `handleAdminInfo` (`238`) -> `characterManager.findCharacter().whenComplete(...)` | **Dual-thread!** Hit (online): **`Bukkit Main Thread`**. Miss (offline): **`ashen-db-worker` (Async)** |
| 4 | `statManager.getOrCalculate(data)` | `AshenCommand.java:636` | `sendFormattedProfile` <- `handleProfile` (`162`) hoặc `handleAdminInfo` fallback (`276` qua `runSync`) | **`Bukkit Main Thread`** |
| 5 | `statManager.recalculate(...)` | `AshenCommand.java:628` | `syncAndPersistAfterRace` <- `handleAdminSetRace` (`339` qua `runSync`) | **`Bukkit Main Thread`** |
| 6 | `statManager.recalculate(...)` | `AshenCommand.java:656` | `syncStatsIfLoaded` <- `handleAdminSetClass` (`374`), `handleAdminSetLevel` (`415` qua `runSync`) | **`Bukkit Main Thread`** |
| 7 | `statManager.recalculate(...)` / `recalculateUnassigned(...)` | `GuiManager.java:287–288` | `recalculateAndSavePersistedResources` <- `handleRaceClick` (`160`), `handleClassClick` (`227` qua `runTask`) | **`Bukkit Main Thread`** |
| 8 | `statManager.recalculate(...)` / `recalculateUnassigned(...)` | `GuiManager.java:272–273` | `recalculateAndSyncResources` *(private, **0 callers** trong `GuiManager.java`)* | Caller thread (chưa dùng) |

---

## 2. Cache-Hit vs Cache-Miss `CompletableFuture` Behavior

- Trong `CharacterManager.findCharacter(UUID)` (`CharacterManager.java:103-110`):
  - **Cache hit:** `CompletableFuture.completedFuture(Optional.of(cached.copy()))` (`107`). Mọi `.whenComplete(...)` gắn trực tiếp vào future đã hoàn tất sẽ chạy **đồng bộ ngay trên thread gọi** (tức **`Bukkit Main Thread`** khi gọi từ `AshenCommand.handleAdminInfo`).
  - **Cache miss:** `databaseManager.supplyAsync(...)` (`109`). Callback `.whenComplete(...)` chạy **trên `ashen-db-worker`** khi truy vấn SQLite hoàn tất.
- Hệ quả trực tiếp tại `AshenCommand.java:265`: `statManager.getOrCalculate(data)` chạy trên `Bukkit Main Thread` cho người chơi đang online (cache hit, thường cũng hit `statsCache`), nhưng chạy trên **`ashen-db-worker`** cho người chơi offline (cache miss cả `CharacterManager.cache` lẫn `StatManager.statsCache`), kích hoạt `recalculate(data)` -> ghi `statsCache` + gọi `notifyListeners()` off-main-thread!

---

## 3. `notifyListeners()` Execution Context, Concurrency & Bukkit API Risks

Định nghĩa tại `StatManager.java:84, 106, 189-193`:
```java
CharacterStats previous = statsCache.put(uuid, computed);
notifyListeners(uuid, previous, computed);
```
```java
private void notifyListeners(UUID uuid, CharacterStats previous, CharacterStats current) {
    for (StatChangeListener listener : listeners) {
        listener.onStatsRecalculated(uuid, previous, current);
    }
}
```

1. **Execution Context (`VERIFIED`, `HIGH` confidence):** `notifyListeners()` không chuyển thread; nó chạy trực tiếp trên thread gọi `recalculate()`, `recalculateUnassigned()`, hoặc `getOrCalculate()`. Như bảng ở Mục 1 đã chứng minh, `notifyListeners()` hiện có thể chạy trên **cả `Bukkit Main Thread` lẫn `ashen-db-worker`**.
2. **Concurrent Listener Execution (`VERIFIED`, `HIGH` confidence):**
   - **CÓ.** `StatManager` không dùng lock hay hàng đợi tuần tự hóa quanh `recalculate()` / `notifyListeners()` (`listeners` là `CopyOnWriteArrayList`, chỉ an toàn khi duyệt chứ **không** serialize các lời gọi `onStatsRecalculated`).
   - Hai thread (`Bukkit Main Thread` từ lệnh admin/GUI và `ashen-db-worker` từ `PlayerConnectionListener`/`AshenCommand.handleAdminInfo`) có thể gọi `notifyListeners()` **đồng thời** (thậm chí cho cùng một `UUID`, dẫn đến nhận `previous`/`current` lệch thứ tự).
3. **Bukkit API Access Risks (`VERIFIED`, `HIGH` confidence):**
   - Bất kỳ `StatChangeListener` nào ở M2.2 (ví dụ: cập nhật ActionBar HUD, `Player.setHealthScale`, `AttributeInstance`, gửi title/particle) nếu gọi Bukkit API trực tiếp trong `onStatsRecalculated` sẽ chạy sai thread khi được kích hoạt từ `PlayerConnectionListener.completeJoinAsync` (`148-149`) hoặc `AshenCommand.handleAdminInfo` (`265`).
   - Do `notifyListeners()` thiếu `try/catch` (`189-193`), ngoại lệ từ Paper async-thread check sẽ làm sập luôn luồng đăng nhập (`LOAD_FAILED`) hoặc làm rớt lệnh admin.

---

## 4. Recommended Explicit Thread Contract for M2.2

Để loại bỏ mơ hồ trước khi viết code M2.2:
1. **Phân tách rõ API đọc thuần túy vs API cập nhật trạng thái:** Thêm `StatManager.calculateSnapshotOnly(CharacterData)` (không ghi `statsCache`, không gọi `notifyListeners`) cho các lệnh tra cứu offline như `AshenCommand.handleAdminInfo()`.
2. **Chốt hợp đồng luồng cho `StatChangeListener`:**
   - **Lựa chọn A (Khuyến nghị):** Quy định rõ `StatChangeListener` **có thể được gọi từ bất kỳ thread nào** (`Main` hoặc `ashen-db-worker`); mọi listener đụng Bukkit API **bắt buộc** tự dispatch về `Bukkit Main Thread` (`plugin.getServer().getScheduler().runTask(...)`) và kiểm tra `player.isOnline()`.
   - **Lựa chọn B:** Đưa mọi lệnh `recalculate` / `notifyListeners` về `Bukkit Main Thread` trước khi cập nhật `statsCache` và phát sự kiện.
3. **Cô lập ngoại lệ & vòng đời:** Bọc `try/catch` từng listener trong `notifyListeners()` và bổ sung `unregisterListener()`.

*(Lưu ý: Đây là khuyến nghị thiết kế dựa trên phân tích tĩnh; chưa có `StatChangeListener` production nào trong M2.1 nên chưa cần/chưa thực hiện kiểm thử runtime.)*
