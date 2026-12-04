# ASHEN COMMAND THREAD SAFETY AUDIT (`ASHEN_COMMAND_THREAD_SAFETY_AUDIT.md`)

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Giai đoạn:** Source Audit Phase 1 — **TASK D**  
**Chế độ:** `AUDIT ONLY — NO IMPLEMENTATION`  
**Ngày kiểm toán:** 2026-12-02  

---

## 1. Scope & Files Inspected

- **Phạm vi:** Kiểm toán toàn bộ luồng thực thi, truy cập Bukkit API, truy cập Database, truy cập Cache, `CompletableFuture`, async callback, gửi message và xử lý lỗi trong `AshenCommand.handleAdminInfo()` và các helper liên quan.
- **Tệp đã đọc trực tiếp:**
  - `src/main/java/com/ashenrealms/rpg/commands/AshenCommand.java` (lines `1–445, 595–740`)
  - `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java` (lines `103–110`)
  - `src/main/java/com/ashenrealms/rpg/stats/StatManager.java` (lines `110–122, 45–86, 189–193`)
  - `src/main/java/com/ashenrealms/rpg/resources/ResourceManager.java` (lines `332–356`)

---

## 2. Execution Flow & Thread Analysis of `AshenCommand.handleAdminInfo()`

**Caller Chain:** `AshenRPG.registerCommands()` (`AshenRPG.java:212-214`) -> Paper Command Dispatcher (`Bukkit Main Thread`) -> `AshenCommand.onCommand()` (`113-135`) -> `handleAdmin()` (`208-236`) -> `handleAdminInfo(sender, args)` (`238-278`).

| Line(s) | Operation | Thread Context | Safety Analysis |
|---|---|---|---|
| `239–247` | Validate `args.length < 2`, `targetResolver.resolve(args[1])` (`Bukkit.getPlayerExact`, `Bukkit.getOfflinePlayerIfCached`) | **Bukkit Main Thread** | An toàn. Không tra Mojang network. |
| `249` | `characterManager.findCharacter(target.uuid()).whenComplete((opt, err) -> ...)` | **Dual-thread!** Cache hit (online): **Bukkit Main Thread**. Cache miss (offline): **`ashen-db-worker`** | Nhánh lỗi/rỗng (`250–261`) dùng `runSync(...)`, an toàn. |
| `264–265` | `CharacterStats stats = statManager.getOrCalculate(data);` | **Dual-thread!** Chạy trên **`ashen-db-worker`** nếu offline/cache miss! | **LỖI TIỀM ẨN (`ADM-01`, `ADM-02`)**: Nếu `statsCache` miss (player offline), gọi `recalculate(data)` -> ghi `statsCache` vĩnh viễn + gọi `notifyListeners` trên `ashen-db-worker`. |
| `266–273` | `resourceManager.findPersistedSnapshot(data.getUuid(), stats).whenComplete(...)` | `activeEntries`/`pendingRetrySaves` hit: caller thread (`Main` hoặc `ashen-db-worker`). DB miss: `ashen-db-worker` | Callback bọc trong `runSync(...)` (`267`), nên `MessageUtils.buildProfileComponents(...).forEach(sender::sendMessage)` chạy trên **Bukkit Main Thread**. |
| `276` | `runSync(() -> sendFormattedProfile(sender, data))` | Dispatched lên **Bukkit Main Thread** | An toàn (chỉ chạy khi `statManager == null \|\| resourceManager == null`). |

---

## 3. Findings

### Finding `ADM-01`: `handleAdminInfo()` Gây Memory Leak / Stale Entry trong `StatManager.statsCache` & Chạy `notifyListeners()` Off-Main-Thread cho Offline Player
- **Severity:** `MEDIUM`
- **Status:** `VERIFIED`
- **File path:** `src/main/java/com/ashenrealms/rpg/commands/AshenCommand.java` & `StatManager.java`
- **Exact line range:** `AshenCommand.java:249, 263-266`; `StatManager.java:117-121, 82-85`
- **Relevant source excerpt:**
  ```java
  CharacterData data = opt.get();
  if (statManager != null && resourceManager != null) {
      CharacterStats stats = statManager.getOrCalculate(data);
      resourceManager.findPersistedSnapshot(data.getUuid(), stats)
  ```
- **Technical explanation (Source-confirmed fact):**
  1. Khi tra cứu `/ashen admin info <offline_player>`, `findCharacter()` miss cache và chạy `supplyAsync` trên `ashen-db-worker`.
  2. Trong `whenComplete` (`ashen-db-worker`), dòng `265` gọi `statManager.getOrCalculate(data)`. Vì player đang offline (`PlayerQuitEvent` đã `invalidate` từ trước), `statsCache.get(uuid)` trả `null`, nên `getOrCalculate` gọi `recalculate(data)` (`StatManager.java:120`).
  3. Hệ quả kép:
     - `recalculate` chèn `CharacterStats` của player offline vào `statsCache` (`StatManager.java:83`) và **không bao giờ xóa đi** (vì player đã offline nên `onPlayerQuit` không chạy cho đến khi họ đăng nhập lại và thoát, hoặc restart server).
     - `recalculate` gọi `notifyListeners(...)` **trên `ashen-db-worker`** (`StatManager.java:84`), có thể làm hỏng listener Bukkit API của M2.2 nếu listener không tự kiểm tra thread.
- **Reproduction scenario:** Admin chạy `/ashen admin info <OfflinePlayer>` có nhân vật trong SQLite -> `findCharacter` miss -> `getOrCalculate` chèn vào `statsCache` trên `ashen-db-worker` và lưu lại vĩnh viễn trong RAM.
- **Recommendation:** Thêm helper read-only không ghi cache và không phát event (ví dụ `statManager.calculatePreview(data)`) cho các lệnh tra cứu offline như `handleAdminInfo`, hoặc chỉ dùng `getStats(uuid)` cho online và tính tạm cho offline không chạm `statsCache`/`notifyListeners`.
- **Confidence level:** `HIGH`.

### Finding `ADM-02`: Exception Trong `statManager.getOrCalculate(data)` Bị Nuốt Âm Thầm Trong `whenComplete`
- **Severity:** `LOW`
- **Status:** `VERIFIED`
- **File path:** `src/main/java/com/ashenrealms/rpg/commands/AshenCommand.java`
- **Exact line range:** `249, 265`
- **Technical explanation (Source-confirmed fact):** `whenComplete` tại dòng `249` không bọc `statManager.getOrCalculate(data)` trong `try/catch`. Nếu một `StatChangeListener` ném `RuntimeException` từ `recalculate()`, `whenComplete` nuốt ngoại lệ vào future bị fail (vì không có `.exceptionally` nối sau dòng `277`), nên `sender` không nhận được thông báo lỗi và server log không ghi nhận lỗi qua `logAsyncError`.
- **Recommendation:** Bọc xử lý callback hoặc gắn `.exceptionally` cuối chuỗi future ở dòng `277`.
- **Confidence level:** `HIGH`.

### Finding `ADM-03`: Truyền `CommandSender` & Gửi Message Đều An Toàn Trên Main Thread (`runSync`)
- **Severity:** `INFO`
- **Status:** `VERIFIED`
- **File path:** `src/main/java/com/ashenrealms/rpg/commands/AshenCommand.java`
- **Exact line range:** `251, 258, 267, 276, 683–696`
- **Technical explanation (Source-confirmed fact):** Tất cả lời gọi `sender.sendMessage(...)`, `MessageUtils.buildProfileComponents(...)`, `logAsyncError(...)` đều được điều phối qua `runSync(...)` (`plugin.getServer().getScheduler().runTask(...)`). Không có lời gọi Bukkit API `Player` hoặc `DatabaseManager.executeSync` nào chạy trực tiếp trên Main Thread hay blocking future (`.get()`/`.join()`). *(Lưu ý phụ: `runSync` kiểm tra `plugin.isEnabled()`; nếu `sender` là `Player` và đã quit trước khi `runTask` chạy, Paper bỏ qua `sendMessage` an toàn, không crash).*
- **Confidence level:** `HIGH`.

---

## 4. Risk Assessment & Missing Evidence

- **Đánh giá rủi ro:** `LOW–MEDIUM`. `handleAdminInfo()` không block Main Thread và không gửi message sai thread ở M2.1. Tuy nhiên việc gọi `statManager.getOrCalculate(data)` trên `ashen-db-worker` (`ADM-01`) sẽ trở thành rủi ro thực sự ngay khi M2.2 đăng ký `StatChangeListener` (HUD/attributes) hoặc có nhiều lượt tra cứu offline admin.
- **Missing Evidence:** Chưa có `StatChangeListener` production để kiểm chứng hành vi cụ thể khi `ADM-01` kích hoạt `notifyListeners` trên `ashen-db-worker`.

## 5. Questions Requiring Owner Decisions

1. Owner có đồng ý tách một hàm `StatManager.calculateSnapshotOnly(CharacterData)` (không lưu `statsCache`, không gọi `notifyListeners`) cho `/ashen admin info <offline_player>` trong M2.2a không?
