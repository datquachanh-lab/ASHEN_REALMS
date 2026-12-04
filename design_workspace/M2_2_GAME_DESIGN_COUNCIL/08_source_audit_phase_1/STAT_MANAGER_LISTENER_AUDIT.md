# STAT MANAGER LISTENER AUDIT (`STAT_MANAGER_LISTENER_AUDIT.md`)

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Giai đoạn:** Source Audit Phase 1 — **TASK C**  
**Chế độ:** `AUDIT ONLY — NO IMPLEMENTATION`  
**Ngày kiểm toán:** 2026-12-02  

---

## 1. Scope & Files Inspected

- **Phạm vi:** Audit `StatChangeListener`, `StatManager.registerListener()`, `notifyListeners()`, toàn bộ đường gọi `recalculate()` / `recalculateUnassigned()` / `getOrCalculate()`, xử lý ngoại lệ và vòng đời listener.
- **Tệp đã đọc trực tiếp:**
  - `src/main/java/com/ashenrealms/rpg/stats/StatChangeListener.java` (lines `1–13`)
  - `src/main/java/com/ashenrealms/rpg/stats/StatManager.java` (lines `1–194`)
  - `src/main/java/com/ashenrealms/rpg/listeners/PlayerConnectionListener.java` (lines `127–196`)
  - `src/main/java/com/ashenrealms/rpg/gui/GuiManager.java` (lines `267–293`)
  - `src/main/java/com/ashenrealms/rpg/commands/AshenCommand.java` (lines `249–278, 619–664`)

---

## 2. Listener Infrastructure & Registration Table

- **Interface:** `com.ashenrealms.rpg.stats.StatChangeListener` (`@FunctionalInterface`):
  `void onStatsRecalculated(UUID ownerUuid, CharacterStats previous, CharacterStats current);`
- **Lưu trữ:** `private final List<StatChangeListener> listeners = new CopyOnWriteArrayList<>();` (`StatManager.java:30`).
- **Đăng ký:** `public void registerListener(StatChangeListener listener)` (`StatManager.java:158-161`).
- **Hủy đăng ký:** **KHÔNG TỒN TẠI** (`removeListener` / `unregisterListener` không có trong `StatManager.java`).

| # | Scope | Location | Registered Listener | Unregistered? | Execution Context |
|---|---|---|---|---|---|
| 1 | `src/main/java` | *(Không có)* | **0 listener đăng ký trong production** | N/A | N/A |
| 2 | `src/test/java` | `StatFoundationTest.java:98-99` | Test lambda đếm `listenerCalls` | Không | JUnit test thread |

*(Ghi chú bổ sung: `ResourceManager.registerListener(ResourceChangeListener)` tại `ResourceManager.java:695` cũng đang có **0** bản đăng ký trong `src/main/java`.)*

---

## 3. Execution Thread Analysis of `notifyListeners()`

Mặc dù hiện tại chưa có listener nào được đăng ký trong production, `notifyListeners()` (`StatManager.java:189-193`) được gọi **đồng bộ trên chính thread gọi `recalculate` / `recalculateUnassigned` / `getOrCalculate`**:

| Caller | Location | Trigger | Thread Calling `notifyListeners()` |
|---|---|---|---|
| `PlayerConnectionListener.completeJoinAsync` | `PlayerConnectionListener.java:148-149` | Player join | **`ashen-db-worker` (Async)** |
| `AshenCommand.handleAdminInfo` | `AshenCommand.java:265` | `/ashen admin info <player>` (`getOrCalculate`) | **`Bukkit Main Thread`** (nếu online cache hit) hoặc **`ashen-db-worker` (Async)** (nếu offline cache miss!) |
| `AshenCommand.sendFormattedProfile` | `AshenCommand.java:636` | `/ashen profile` hoặc `handleAdminInfo` fallback (`runSync`) | **`Bukkit Main Thread`** |
| `AshenCommand.syncAndPersistAfterRace` | `AshenCommand.java:628` | `/ashen admin setrace` (qua `runSync`) | **`Bukkit Main Thread`** |
| `AshenCommand.syncStatsIfLoaded` | `AshenCommand.java:656` | `/ashen admin setclass`, `setlevel` (qua `runSync`) | **`Bukkit Main Thread`** |
| `GuiManager.recalculateAndSavePersistedResources` | `GuiManager.java:287-288` | Click chọn Race / Class GUI (qua `runSync`) | **`Bukkit Main Thread`** |
| `GuiManager.recalculateAndSyncResources` | `GuiManager.java:272-273` | Helper nội bộ (chưa thấy callsite trực tiếp trong `GuiManager`) | Caller thread |

---

## 4. Findings

### Finding `STAT-01`: `StatManager.notifyListeners()` Không Cô lập Exception
- **Severity:** `HIGH` (khi có listener đăng ký ở M2.2; `MEDIUM` ở M2.1 vì chưa có listener production)
- **Status:** `VERIFIED`
- **File path:** `src/main/java/com/ashenrealms/rpg/stats/StatManager.java`
- **Exact line range:** `189–193`
- **Relevant source excerpt:**
  ```java
  private void notifyListeners(UUID uuid, CharacterStats previous, CharacterStats current) {
      for (StatChangeListener listener : listeners) {
          listener.onStatsRecalculated(uuid, previous, current);
      }
  }
  ```
- **Technical explanation (Source-confirmed fact):** Vòng lặp `for` gọi trực tiếp `listener.onStatsRecalculated(...)` không có `try/catch`. Nếu một listener ném `RuntimeException` (ví dụ lỗi HUD hoặc gọi Bukkit API sai thread), mọi listener đứng sau bị bỏ qua và ngoại lệ tràn ra ngoài `recalculate()` / `getOrCalculate()`.
- **Impact:** Có thể làm hỏng quá trình đăng nhập (`completeJoinAsync` rơi vào `LOAD_FAILED`), làm sập lệnh `/ashen profile` hoặc `/ashen admin info`, hoặc bỏ lỡ bước cập nhật `ResourceManager` ngay sau `recalculate` trong `GuiManager`/`AshenCommand`.
- **Recommendation:** Bọc từng lần gọi listener trong `try { ... } catch (RuntimeException ex)` và log qua `Logger` (truyền `Logger` vào `StatManager`).
- **Confidence level:** `HIGH`.

### Finding `STAT-02`: `StatChangeListener` Có thể Chạy Trên `ashen-db-worker` (Nguy cơ Lỗi Thread Safety với Bukkit API ở M2.2)
- **Severity:** `HIGH` (cho thiết kế M2.2 ActionBar HUD / Bukkit attribute sync)
- **Status:** `VERIFIED`
- **File path:** `StatManager.java:84, 106, 120`, `PlayerConnectionListener.java:148-149`, `AshenCommand.java:265`
- **Technical explanation (Source-confirmed fact):** `notifyListeners` chạy trên `ashen-db-worker` khi được gọi từ `PlayerConnectionListener.completeJoinAsync` (`148-149`) hoặc `AshenCommand.handleAdminInfo` (`265` khi cache miss). Listener nhận `UUID`, `CharacterStats` (chỉ đọc), không nhận trực tiếp `CharacterData` hay `DatabaseManager`, nhưng nếu code listener tự tra `Bukkit.getPlayer(uuid)` để gọi Bukkit API (HUD, health scale, speed) hoặc gọi DB API đồng bộ mà không check/chuyển Main Thread, Paper sẽ ném lỗi async API access hoặc gây race condition.
- **Recommendation:** Tài liệu hóa rõ `StatChangeListener` có thể được gọi từ async thread, hoặc luôn dispatch các tác vụ Bukkit API về Main Thread trước khi thao tác `Player`.
- **Confidence level:** `HIGH`.

### Finding `STAT-03`: Thiếu `unregisterListener` và Kiểm tra Chống Đăng ký Trùng Lặp
- **Severity:** `LOW`
- **Status:** `VERIFIED`
- **File path:** `src/main/java/com/ashenrealms/rpg/stats/StatManager.java`
- **Exact line range:** `30, 158–161`
- **Technical explanation (Source-confirmed fact):** `registerListener` gọi thẳng `listeners.add(listener)` trên `CopyOnWriteArrayList`. Không có kiểm tra `!listeners.contains(listener)` và không có `unregisterListener(StatChangeListener)`.
- **Impact:** Nếu module M2.2 đăng ký listener theo player session hoặc reload cục bộ mà không có `unregisterListener`, sẽ gây đăng ký trùng lặp và giữ tham chiếu memory leak. (Nếu chỉ đăng ký singleton 1 lần ở `AshenRPG.onEnable()`, rủi ro memory leak không phát sinh).
- **Recommendation:** Thêm `unregisterListener` / `clearListeners` và kiểm tra trùng lặp (hoặc `CopyOnWriteArraySet` / `contains`).
- **Confidence level:** `HIGH`.

---

## 5. Risk Assessment & Missing Evidence

- **Đánh giá rủi ro:** Ở M2.1 hiện tại chưa có listener production nào nên lỗi chưa kích hoạt ở runtime. Tuy nhiên ngay khi M2.2 gắn ActionBar HUD / Stat UI listener (đã được Hội đồng Thiết kế lưu ý là bẫy `G1`), `STAT-01` và `STAT-02` sẽ kích hoạt ngay lập tức nếu không sửa trước.
- **Missing Evidence:** Chưa có implementation code của các listener M2.2 (ActionBar HUD, ASHEN GUARD telemetry) để kiểm tra hành vi cụ thể bên trong listener.

## 6. Questions Requiring Owner Decisions

1. Owner có phê duyệt đưa 2 hạng mục hardening (`try/catch` cô lập trong `notifyListeners` + `unregisterListener` + buộc HUD listener dispatch lên Main Thread) vào bước đầu tiên của `M2.2a` không?
