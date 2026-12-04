# MILESTONE 2.1 – FINAL CODE REVIEW REPORT
## Resource Persistence Option A – Concurrency, Retry & Shutdown Safety

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.1 – Stat Foundation + Resource Foundation (`Option A – SQLite Schema v2`)  
**Ngày review:** 2026-12-01  
**Phạm vi:** READ-ONLY CODE REVIEW + TEST VERIFICATION (không sửa code, cấu hình, schema hay database)  

---

## A. Executive Summary

| Chỉ số tổng hợp | Giá trị |
|---|---|
| **Tổng số hạng mục review (REVIEW A – G)** | **7** |
| **PASS** | **1** (`REVIEW F`) |
| **FAIL** | **1** (`REVIEW D`) |
| **NEEDS IMPROVEMENT** | **5** (`REVIEW A`, `REVIEW B`, `REVIEW C`, `REVIEW E`, `REVIEW G`) |
| **NOT TESTED (trong phạm vi review code)** | **0** *(lưu ý: `TEST D` & `TEST E` trên Minecraft Client vẫn đang `NOT TESTED` ở phần Test Coverage Gap)* |

### Bảng tổng hợp Findings theo Mức độ nghiêm trọng

| Mức độ | Số lượng | Mã Finding |
|---|---|---|
| **CRITICAL** | **0** | — |
| **HIGH** | **1** | `D1` (Shutdown timeout, `connectionLock` deadlock/block trên Main Thread, nuốt lỗi `saveAllBlocking` khi đóng plugin) |
| **MEDIUM** | **4** | `A1` (TOCTOU `isSessionEpochCurrent` -> `activeEntries.put`), `A2` (fallback `syncStatsAndResources` gán `persistedCharacter=false`), `B1` (non-atomic `consume`/`restore`/`setMax` vs `snapshotIfDirty`), `C1` (`pendingRetrySaves` thiếu retry cap/backoff/eviction) |
| **LOW** | **6** | `A3` (`handleClassClick` gọi dư save & dead code), `B2` (`commitBatchLatest` đánh dấu commit kể cả row bị skip & `lastCommittedVersionByUuid` không bounded), `E1` (`flushDirtyAsync` thiếu coalescing guard), `E2` (`StatConfig.readIntervalSeconds` int overflow), `G1` (`StatManager` gọi trên worker), `G2` (`setAutoCommit` trong `finally` có thể che primary `SQLException`) |

> [!CAUTION]
> Hệ thống chạy **ổn định trong điều kiện bình thường** (đã xác minh qua 51/51 tests + Paper TEST A/B/C), nhưng **chưa an toàn tuyệt đối dưới kịch bản lỗi shutdown/timeout hoặc race logout-trong-khi-load**. Theo nguyên tắc nghiệm thu, còn **1 lỗi HIGH (`D1`)** nên không đề xuất đóng M2.1 trước khi vá dứt điểm.

---

## B. Detailed Findings (REVIEW A – G)

### REVIEW A – Session Epoch (`NEEDS IMPROVEMENT`)

**Luồng thực thi đã truy vết:**
- Khi join (`PlayerConnectionListener.onPlayerJoin` `L63-79`), `characterManager.loadPlayer` xong mới gọi `resourceManager.loadOrInitializeAsync(uuid, stats, data != null)`.
- `loadOrInitializeAsync` (`ResourceManager.java` `L158-224`) tăng `epochGenerator`, ghi vào `activeSessionEpochs.put(uuid, epoch)`, kiểm tra `isSessionEpochCurrent(uuid, epoch)` trên `ashen-db-worker`, rồi `activeEntries.put(...)`.
- Khi quit (`PlayerConnectionListener.onPlayerQuit` `L126-136`), Main Thread gọi `resourceManager.unloadAndSaveAsync(uuid)` (`L455-456`) xóa `activeSessionEpochs` và `activeEntries`.

1. **Finding `A1` — TOCTOU giữa kiểm tra `isSessionEpochCurrent` và `activeEntries.put`**
   - **Severity:** `MEDIUM`
   - **Status:** `NEEDS IMPROVEMENT`
   - **File & Method:** `ResourceManager.java` — `loadOrInitializeAsync` (`L180-184`, `L193-197`, `L219-222`) vs `unloadAndSaveAsync` (`L455-456`).
   - **Bằng chứng code:**
     ```java
     // ashen-db-worker (L193-196):
     if (isSessionEpochCurrent(uuid, epoch)) { // (1) True tại T1
         // <--- Main Thread chạy PlayerQuitEvent -> unloadAndSaveAsync xóa epoch & entry tại T2
         activeEntries.put(uuid, new ManagedEntry(restored.resources(), epoch, true, ver, persistedVer)); // (2) Chèn nhầm tại T3!
     }
     ```
     Nếu người chơi thoát ngay giữa (1) và (2), `unloadAndSaveAsync` đã chạy xong `remove()`, sau đó worker vẫn chèn `ManagedEntry` mồ côi vào `activeEntries` (rò rỉ RAM và khiến `/ashen admin resource` tưởng người chơi đang online). Nếu người chơi kịp login lại cực nhanh ở T2.5 rồi quit trước T3, callback cũ còn có thể ghi đè phiên mới hơn.
   - **Tác động thực tế:** Xác suất thấp (cửa sổ nano-giây giữa 2 câu lệnh Java), nhưng nếu xảy ra khi quit ngay lúc DB load vừa xong sẽ để lại session ma hoặc ghi đè session.
   - **Khuyến nghị:** Đồng bộ hóa thao tác put theo kết quả epoch bằng một thao tác nguyên tử trên `ConcurrentHashMap`: khóa theo UUID (ví dụ `synchronized (sessionLockFor(uuid))` bọc cả cặp kiểm tra `activeSessionEpochs` + `activeEntries.put` trong worker và `remove` trong `unloadAndSaveAsync`), hoặc dùng `activeSessionEpochs.computeIfPresent(uuid, (k, cur) -> { if (cur == epoch) activeEntries.put(...); return cur; })` (với `remove` cùng tham gia lock `compute` trên `activeSessionEpochs`).

2. **Finding `A2` — Fallback trong `PlayerConnectionListener.onPlayerJoin` có thể tạo session `persistedCharacter = false`**
   - **Severity:** `MEDIUM`
   - **Status:** `NEEDS IMPROVEMENT`
   - **File & Method:** `PlayerConnectionListener.java` — `onPlayerJoin` (`L97-99`), `syncStatsAndResources` (`L138-149`); `ResourceManager.java` — `initializeOrSync` (`L124-143`).
   - **Bằng chứng code:** Sau `loadOrInitializeAsync`, Main Thread kiểm tra:
     `if (statManager != null && resourceManager != null && resourceManager.getResources(uuid).isEmpty()) { syncStatsAndResources(uuid, dataOpt.orElse(null)); }`
     Nếu `loadOrInitializeAsync` trả về sớm (`null` do race hoặc DB lỗi tạm khiến entry không vào `activeEntries`), nhánh này gọi `initializeOrSync(uuid, stats)` (`L133`), tạo `ManagedEntry(..., false, ver, ver)` với **full Max Resource** và `persistedCharacter = false` — mọi thay đổi tài nguyên trong phiên đó sẽ **không được lưu khi logout hoặc flush**!
   - **Tác động thực tế:** Chỉ kích hoạt nếu `loadOrInitializeAsync` gặp exception hoặc race, nhưng hệ quả là hồi đầy tài nguyên giả trong RAM và mất lưu cả phiên.
   - **Khuyến nghị:** Xóa nhánh fallback gọi `initializeOrSync` khi `dataOpt.isPresent()`, và hủy hoàn toàn (hoặc từ chối cập nhật `activeEntries`) nếu `loadOrInitializeAsync` thất bại thay vì âm thầm tạo entry đầy bình ở chế độ `persistedCharacter = false`.

3. **Finding `A3` — `GuiManager.handleClassClick` gọi dư save & để lại dead code**
   - **Severity:** `LOW`
   - **Status:** `NEEDS IMPROVEMENT`
   - **File & Method:** `GuiManager.java` — `handleClassClick` (`L227`), `recalculateAndSyncResources` (`L267-280`).
   - **Bằng chứng code:** `handleClassClick` gọi `recalculateAndSavePersistedResources(uuid)` (`L227`), luôn đánh dấu dirty và ghi SQLite ngay cả khi `Class` không làm thay đổi `current` nào, trong khi `recalculateAndSyncResources` (`L267`) không còn ai gọi.
   - **Tác động thực tế:** Phát sinh 1 lần ghi SQLite thừa khi chọn Class (không sai dữ liệu).
   - **Khuyến nghị:** Đổi `handleClassClick` (`L227`) dùng `recalculateAndSyncResources(uuid)` (chỉ `savePlayerAsync` khi `CLAMP_CURRENT` thực sự cắt giảm `current`).

---

### REVIEW B – Global Version Clock & Stale Save Protection (`NEEDS IMPROVEMENT`)

**Điểm đạt yêu cầu:**
- `globalVersionClock` là `AtomicLong` (`ResourceManager.java` `L102`), đơn điệu nghiêm ngặt suốt vòng đời JVM, không trùng version giữa các đột biến.
- `ManagedEntry.markPersistedUpTo(long version)` (`L84-88`) chỉ nâng `persistedVersion` lên `version` vừa commit: nếu trong lúc đang ghi `v5`, người chơi tiếp tục đột biến lên `v6`, thì sau khi `v5` commit xong, `mutationVersion (6) > persistedVersion (5)` vẫn đúng nên dirty flag của `v6` **không bao giờ bị xóa nhầm**.
- Nhờ `DatabaseManager.dbExecutor` là `Executors.newSingleThreadExecutor` (`DatabaseManager.java` `L101`) kết hợp `synchronized (connectionLock)` (`L288`), các tác vụ `upsert` thực tế chạy tuần tự trên một luồng duy nhất `ashen-db-worker`; kết hợp `commitSingleIfLatest` (`L561-562`: `if (save.version() <= committed) return false;`) nên save cũ không bao giờ ghi đè save mới hơn.

1. **Finding `B1` — Đột biến `CharacterResources` và cập nhật `mutationVersion` chưa nguyên tử chung một lock**
   - **Severity:** `MEDIUM`
   - **Status:** `NEEDS IMPROVEMENT`
   - **File & Method:** `ResourceManager.java` — `consume` (`L343-345`), `restore` (`L361-363`), `setMax` (`L380-385`), `syncMaxResources` (`L263-279`) vs `ManagedEntry.snapshotIfDirty` (`L73-82`).
   - **Bằng chứng code:**
     ```java
     // Thread A (tương lai / caller đa luồng):
     ResourceOperationResult result = entry.resources.consume(type, amount); // (1) HP giảm 100 -> 80
     // <--- Thread B (periodic flush hoặc caller khác) gọi snapshotIfDirty(): đọc HP=80 nhưng mutationVersion vẫn là V_cũ!
     // Nếu V_cũ đã flush trước đó -> snapshotIfDirty trả null! Hoặc Thread B commit snapshot với V_cũ và nâng persistedVersion = V_cũ
     if (result.isSuccess()) {
         entry.markMutated(globalVersionClock.incrementAndGet()); // (2) cập nhật V_mới sau
     }
     ```
     Trong M2.1 hiện tại Paper gọi `consume`/`restore` từ Main Thread; nhưng một tình huống thực sự đã có là `flushDirtyAsync()` chạy từ Bukkit Task trên Main Thread trong khi `CharacterResources` tuyên bố thread-safe, hoặc trong M2.2+ khi combat/async tick hoặc admin/API gọi đồng thời. Nghiêm trọng hơn: giữa lúc `entry.resources.consume` (`synchronized` trên `CharacterResources`) xong và `entry.markMutated` (`synchronized` trên `ManagedEntry`), hai lock khác nhau tạo ra cửa sổ mà `snapshotIfDirty` có thể chụp giá trị **mới** nhưng gắn nhầm với `mutationVersion` **cũ**!
   - **Tác động thực tế:** Không xảy ra khi mọi đột biến + `flushDirtyAsync` đều chạy nối tiếp trên Paper Main Thread, nhưng phá vỡ tính nguyên tử nếu M2.2+ có luồng phụ đọc/ghi `ResourceManager`.
   - **Khuyến nghị:** Thực hiện toàn bộ cặp `(mutate CharacterResources, lấy version từ globalVersionClock, markMutated, hoặc lấy snapshot)` bên trong cùng một block `synchronized (entry)` (cả trong `consume`, `restore`, `setMax`, `syncMaxResources`, `snapshotIfDirty`).

2. **Finding `B2` — `commitBatchLatest` đánh dấu `markCommitSuccess` kể cả với player bị skip & `lastCommittedVersionByUuid` không dọn khi `clearAll`**
   - **Severity:** `LOW`
   - **Status:** `NEEDS IMPROVEMENT`
   - **File & Method:** `ResourceManager.java` — `commitBatchLatest` (`L590-593`), `lastCommittedVersionByUuid` (`L99`, `L530-534`).
   - **Bằng chứng code:**
     - `int written = repository.upsertBatch(conn, records, true);` nếu một UUID trong batch không tồn tại trong bảng `players` (vì bị admin reset ngay lúc batch vừa gửi), `upsertBatch` bỏ qua UUID đó, nhưng vòng `for (VersionedSave save : freshSaves) markCommitSuccess(save);` vẫn ghi nhận đã commit và nâng `lastCommittedVersionByUuid`.
     - `lastCommittedVersionByUuid` (`L99`) không được xóa trong `remove(uuid)` hay `clearAll()` (và trong `remove(uuid)` khi admin reset nhân vật, nên xóa cả `lastCommittedVersionByUuid` hoặc giữ monotonic? Giữ monotonic nếu UUID đó được tạo lại nhân vật mới cùng server session là có ích, nhưng trên server chạy dài ngày map tăng tuyến tính theo số người chơi từng đăng nhập).
   - **Tác động thực tế:** Rất nhỏ (chỉ gặp khi race đúng khoảnh khắc admin reset hoặc server chạy hàng chục nghìn UUID khác nhau).
   - **Khuyến nghị:** Trả về danh sách `Set<UUID>` các UUID thực sự được upsert từ `ResourceRepository.upsertBatch`, chỉ gọi `markCommitSuccess` cho những UUID đã ghi thực tế (hoặc không có trong `players` thì dọn sạch retry).

---

### REVIEW C – Pending Retry Saves (`NEEDS IMPROVEMENT`)

**Điểm đạt yêu cầu:**
- Khi `unloadAndSaveAsync` thất bại (`SQLException`), bản ghi `toPersist` được giữ lại an toàn trong `pendingRetrySaves` (`ResourceManager.java` `L467`, `L476`) bằng `pickNewer` nên dữ liệu không mất âm thầm và không ghi đè bản mới hơn.
- Nếu người chơi đăng nhập lại trong khi còn `pendingRetrySaves`, `loadOrInitializeAsync` (`L175-185`) ưu tiên khôi phục đúng trạng thái chưa kịp ghi từ `pendingRetrySaves` và đặt `persistedVersion = 0L` để buộc lưu lại ở lần flush kế tiếp.
- `clearRetryIfSuperseded` (`L606-611`) xóa retry khi bản cùng/mới hơn commit thành công, tránh giữ mãi trong RAM khi DB hồi phục.

1. **Finding `C1` — `pendingRetrySaves` không có giới hạn số lần thử (retry cap), backoff hay cơ chế dead-letter**
   - **Severity:** `MEDIUM`
   - **Status:** `NEEDS IMPROVEMENT`
   - **File & Method:** `ResourceManager.java` — `pendingRetrySaves` (`L98`), `flushDirtyAsync` (`L425-445`), `savePlayerAsync` (`L398-419`), `unloadAndSaveAsync` (`L451-479`).
   - **Bằng chứng code:** `VersionedSave` chỉ lưu `(uuid, version, stored)` — không có `attemptCount`, `firstFailedAt`, hay `maxRetries`. Nếu một bản ghi luôn gây lỗi (ví dụ trigger/constraint/read-only DB kéo dài hoặc đĩa đầy), cứ mỗi 30 giây `AshenRPG` scheduler lại đưa toàn bộ `pendingRetrySaves` vào batch retry vô hạn, spam stack trace `SEVERE` mỗi 30 giây và giữ vĩnh viễn các UUID offline bị lỗi trong heap (memory leak nếu hàng loạt người chơi logout khi đĩa lỗi).
   - **Tác động thực tế:** Nếu SQLite chỉ lỗi tạm thời (khóa/disk hiccup) thì retry phục hồi tốt; nếu lỗi cố định (permissions/đĩa hỏng/schema lệch), log phình to và `pendingRetrySaves` không bao giờ tự giải phóng.
   - **Khuyến nghị:** Bổ sung `retryAttempts` + `nextRetryAtMillis` (exponential backoff, tối đa N lần ví dụ 10 lần / 15 phút); khi vượt ngưỡng, ghi log `SEVERE` đầy đủ snapshot `(uuid, hp, mp, sta, poise, updatedAt)` ra file log khẩn cấp/dead-letter và loại khỏi `pendingRetrySaves` thay vì lặp vô tận.

---

### REVIEW D – Shutdown & Database Worker (`FAIL`)

1. **Finding `D1` — Xử lý timeout/gián đoạn tắt `ashen-db-worker`, nguy cơ block Main Thread trên `connectionLock` và báo shutdown sạch sai sự thật khi `saveAllBlocking()` lỗi**
   - **Severity:** `HIGH`
   - **Status:** `FAIL`
   - **File & Method:**
     - `DatabaseManager.java` — `shutdownWithFlush` (`L228-270`), `executeWithConnection` (`L287-294`), `configurePragmas` (`L299`)
     - `ResourceManager.java` — `saveAllBlocking` (`L485-503`)
     - `AshenRPG.java` — `onDisable` (`L119-148`)
   - **Bằng chứng code & truy vết thực tế:**
     1. **Bỏ qua kết quả `awaitTermination(2, TimeUnit.SECONDS)` & không chờ khi bị interrupt (`DatabaseManager.java` `L232-242`):**
        ```java
        if (!dbExecutor.awaitTermination(5, TimeUnit.SECONDS)) {
            logger.warning("Timed out waiting for pending async SQLite tasks; forcing worker stop.");
            dbExecutor.shutdownNow();
            dbExecutor.awaitTermination(2, TimeUnit.SECONDS); // <-- giá trị trả về boolean bị BỎ QUA!
        }
        ```
        SQLite JDBC (`busy_timeout = 5000`, native C calls) không dừng ngay bởi `Thread.interrupt()` (`shutdownNow()`). Nếu `ashen-db-worker` vẫn đang kẹt bên trong `executeWithConnection` (đang giữ `connectionLock`) quá 7 giây:
     2. **Nguy cơ block Paper Main Thread vô thời hạn (`DatabaseManager.java` `L244-246` & `L288`):**
        Sau khi timeout ở trên hết hạn, `shutdownWithFlush` vẫn gọi `preCloseFlush.run()` → `resourceManager.saveAllBlocking()` → `databaseManager.executeSync(...)` → `synchronized (connectionLock)` (`L288`). Vì `connectionLock` không có timeout (`synchronized`), Paper Main Thread sẽ **treo/block** vô thời hạn nếu worker đang giữ `connectionLock`, hoặc `synchronized (connectionLock)` tại `L254` trước `connection.close()` cũng block Main Thread tương tự.
     3. **Nuốt lỗi và báo tắt sạch sai thực tế (`ResourceManager.java` `L498-502` & `AshenRPG.java` `L129-147`):**
        ```java
        // ResourceManager.java L498-502:
        } catch (SQLException ex) {
            logError("Failed to flush character resources during server shutdown", ex);
        }
        clearAll(); // <-- Xóa sạch activeEntries & pendingRetrySaves dù flush vừa THẤT BẠI!

        // AshenRPG.java L147:
        getLogger().info(pluginName + " v" + pluginVersion + " disabled cleanly. Resources released."); // <-- LUÔN in "disabled cleanly" dù timeout hoặc SQLException xảy ra!
        ```
        Trong luồng tắt bình thường (`ashen-db-worker` xong trước 5s và DB không lỗi), thứ tự `cancelTasks` → `shuttingDown=true` → `dbExecutor.shutdown()` → `awaitTermination` → `preCloseFlush` → `connection.close()` hoạt động đúng (đã kiểm chứng ở Paper TEST C). Tuy nhiên khi có **sự cố** (worker timeout hoặc flush `SQLException`), hệ thống không thể giữ Main Thread an toàn với timeout hữu hạn, đồng thời in thông báo `"disabled cleanly"` gây hiểu nhầm cho admin vận hành.
   - **Tác động thực tế:** Khi đĩa lỗi / I/O stall lúc shutdown: (1) có thể làm treo luồng chính Paper quá timeout `shutdownWithFlush`, (2) admin thấy log `"disabled cleanly"` dù tài nguyên của người chơi chưa kịp lưu xuống đĩa.
   - **Khuyến nghị:**
     1. Thay `Object connectionLock` bằng `ReentrantLock` để `shutdownWithFlush` và `executeSync` khi shutdown sử dụng `tryLock(timeout)` — nếu quá timeout không lấy được lock do worker đang treo native call thì ghi `SEVERE`, không block vô thời hạn.
     2. Cho `shutdownWithFlush(...)` trả về kết quả `boolean clean` / `ShutdownSummary` (kiểm tra `awaitTermination` + kết quả `preCloseFlush` + `connection.close()`).
     3. Trong `ResourceManager.saveAllBlocking()`, nếu `SQLException` xảy ra, dump chi tiết từng `(uuid, hp, mp, sta, poise, updatedAt)` chưa lưu được ra log `SEVERE` để phục hồi thủ công trước khi dọn bộ nhớ, và báo lỗi lên `AshenRPG.onDisable()` để KHÔNG in `"disabled cleanly"` khi có timeout hoặc lỗi flush.

---

### REVIEW E – Periodic Dirty Flush (`NEEDS IMPROVEMENT`)

**Điểm đạt yêu cầu:**
- Chu kỳ mặc định `30` giây (`600` ticks) trong `config/stats.yml` & `StatConfig.java` (`L18-20`), giới hạn `[5..3600]` giây; không ghi mỗi tick.
- Tương thích ngược hoàn toàn với file `config/stats.yml` cũ trên server: `!cfg.contains(path)` trả về `fallback` `30` mà không log cảnh báo (`L225-227`).
- Khi không có thay đổi, `collectDirtySaves()` rỗng và `flushDirtyAsync()` trả ngay `completedFuture(0)` không chạm SQLite (`L430-433`).
- Đột biến xảy ra giữa lúc `flushDirtyAsync()` đang ghi trên worker không bị xóa dirty flag nhờ `markPersistedUpTo(save.version())`.
- `flushDirtyAsync()` (`L430-445`) và `unloadAndSaveAsync()` (`L451-479`) dùng chung `globalVersionClock` + `lastCommittedVersionByUuid` trên single-thread worker nên không ghi đè dữ liệu mới hơn của nhau.

1. **Finding `E1` — Thiếu cơ chế coalescing (`flushInFlight`) khi I/O chậm hơn chu kỳ flush**
   - **Severity:** `LOW`
   - **Status:** `NEEDS IMPROVEMENT`
   - **File & Method:** `ResourceManager.java` — `flushDirtyAsync` (`L425-445`).
   - **Bằng chứng code:** Nếu chu kỳ cấu hình nhỏ (vd `5s`) và I/O đĩa bị nghẽn > `5s`, mỗi tick hẹn giờ vẫn gọi `collectDirtySaves()` và xếp thêm một batch job mới vào hàng đợi `dbExecutor`. Dù phiên sau vẫn an toàn nhờ version check, việc xếp chồng nhiều job flush giống nhau làm nghẽn hàng đợi `ashen-db-worker` (trì hoãn `loadPlayer` của người chơi đang join).
   - **Khuyến nghị:** Dùng `AtomicBoolean flushInFlight` để bỏ qua lượt `flushDirtyAsync()` nếu lượt trước chưa hoàn tất.

2. **Finding `E2` — Ép kiểu `num.intValue()` trước khi kiểm tra cận trên ở `StatConfig.readIntervalSeconds`**
   - **Severity:** `LOW`
   - **Status:** `NEEDS IMPROVEMENT`
   - **File & Method:** `StatConfig.java` — `readIntervalSeconds` (`L235-252`).
   - **Bằng chứng code:** `int val = num.intValue();` thực hiện trước khi kiểm tra `[5..3600]`. Nếu quản trị viên nhập nhầm số YAML quá lớn (`> Integer.MAX_VALUE`, ví dụ `9999999999`), `num.intValue()` tràn 32-bit thành số âm và bị kẹp về **`5` giây** thay vì **`3600` giây**.
   - **Khuyến nghị:** Dùng `rawDouble` (đã kiểm `Double.isFinite`) để kẹp trực tiếp về `[MIN, MAX]` trước khi ép `int`.

---

### REVIEW F – Resource Data Validation (`PASS`)

- **Status:** `PASS`
- **File & Method:** `CharacterResources.java` (`L28-186`), `ResourceRepository.java` (`L162-191`), `ResourceManager.java` (`L150-248`, `L336-391`).
- **Bằng chứng kiểm chứng:**
  - `CharacterResources.consume` / `restore` / `updateMax` chặn âm, chặn `consume > current`, chặn vượt `max`, chặn `NaN`, `Infinity`, và overflow.
  - `ResourceRepository.validateWritable` (`L162-173`) từ chối mọi giá trị `!Double.isFinite(val) || val < 0.0` trước khi bind `PreparedStatement`.
  - `ResourceRepository.readSafeDouble` (`L175-191`) + `CharacterResources.fromStored` (`L55-104`) chuyển `NULL` / text lỗi / `NaN` thành `validMax`, `+Infinity` / `> validMax` thành `validMax`, `-Infinity` / `< 0` thành `0.0`, log `WARNING` và đặt `repaired = true` để tự sửa xuống SQLite — không crash plugin.
  - Chính sách `CLAMP_CURRENT` giữ nguyên `current` khi `max` tăng và cắt xuống `newMax` khi `max` giảm; `initializeOrSync` / `loadOrInitializeAsync` tuyệt đối không tự hồi đầy khi login/reload/restart.
  - Người chơi chưa chọn Race (`persistedCharacter = false`) không ghi vào `character_resources` (tránh vi phạm `FOREIGN KEY (uuid) REFERENCES players(uuid)`), và `ResourceRepository.upsertBatch(..., true)` kiểm tra `characterExists` cho từng dòng.
  - `Admin` (`40c73079-eb42-3445-9f3c-c31a5964a44a`) và `Test1` (`4ce4a7ff-f9e7-32af-9c15-ad176dbecf5a`) tách biệt hoàn toàn qua UUID primary key; đã chứng minh cả ở 12 unit tests lẫn Paper client TEST A/B/C.

---

### REVIEW G – Thread Safety & SQLite (`NEEDS IMPROVEMENT`)

**Điểm đạt yêu cầu:**
- Toàn bộ JDBC / SQLite runtime chạy trên `ashen-db-worker` (`DatabaseManager.supplyAsync` / `runAsync`) trừ `saveAllBlocking` lúc `onDisable` sau khi executor đã dừng.
- Không có bất kỳ đường code nào trong `ResourceManager`, `ResourceRepository`, `CharacterManager`, hay `StatManager` gọi Bukkit API từ worker thread.
- 100% truy vấn dùng `PreparedStatement`; `upsert` và `upsertBatch` bọc transaction tường minh kèm `rollback()`.
- `PRAGMA foreign_keys = ON`, `PRAGMA busy_timeout = 5000`, `PRAGMA journal_mode = WAL`, `PRAGMA synchronous = NORMAL` được cấu hình đúng khi khởi tạo (`DatabaseManager.configurePragmas` `L296-305`).
- Một `Connection` duy nhất được bảo vệ bởi `connectionLock` (`DatabaseManager.java` `L287-294`) nên không xảy ra hai thread dùng SQLite `Connection` song song.

1. **Finding `G1` — `StatManager.recalculate` / `getOrCalculate` được gọi trên `ashen-db-worker` (bẫy thread-safety tiềm ẩn cho M2.2+)**
   - **Severity:** `LOW` *(với M2.1 hiện tại)* — **Cảnh báo `MEDIUM` cho M2.2+**
   - **Status:** `NEEDS IMPROVEMENT`
   - **File & Method:** `PlayerConnectionListener.java` — `onPlayerJoin` (`L70-72`), `AshenCommand.java` — `handleAdminInfo` (`L265`).
   - **Bằng chứng code:** Trong `onPlayerJoin`, `.thenCompose(...)` chạy trực tiếp trên `ashen-db-worker`, tại đó gọi `statManager.recalculate(data)` (`notifyListeners` + duyệt `providers`). Hiện tại trong M2.1 chưa có `StatModifierProvider` hoặc `StatChangeListener` nào đụng Bukkit API nên không lỗi; nhưng sang M2.2+ nếu provider đọc `Player#getInventory()` hay listener cập nhật BossBar/ActionBar ngay khi nhận callback, nó sẽ gọi Bukkit API từ `ashen-db-worker` và bị Paper async catcher chặn!
   - **Khuyến nghị:** Ghi rõ hợp đồng trên `StatModifierProvider` & `StatChangeListener` là không được gọi Bukkit API (hoặc chuyển bước `recalculate` + mở lại Main Thread sạch trước khi gọi listeners).

2. **Finding `G2` — `connection.setAutoCommit(previousAutoCommit)` trong `finally` không có lớp bảo vệ phụ**
   - **Severity:** `LOW`
   - **Status:** `NEEDS IMPROVEMENT`
   - **File & Method:** `ResourceRepository.java` — `upsert` (`L89`), `upsertBatch` (`L139`).
   - **Bằng chứng code:** Nếu SQLite connection bị hỏng ngay giữa transaction khiến `executeUpdate()` hoặc `rollback()` ném `SQLException` đầu tiên, câu `connection.setAutoCommit(previousAutoCommit);` trong khối `finally` có thể ném `SQLException` thứ hai làm **ghi đè (che mất)** exception gốc (`ex`) khiến chẩn đoán lỗi khó hơn.
   - **Khuyến nghị:** Bọc `try { connection.setAutoCommit(previousAutoCommit); } catch (SQLException ignoredOrSuppressed)` hoặc đính `addSuppressed` như `rollback()`.

---

## C. Test Coverage Gap

### 1. Tổng hợp các test hiện có đã kiểm tra
- `Maven tests`: `51/51` PASS (gồm `ResourcePersistenceTest` `12/12`, `Milestone21IntegrationTest` `1/1`, `AshenCommandTest` `5/5`, `DatabaseAndRepositoryTest` `5/5`).
- `ResourcePersistenceTest` kiểm chứng thực tế trên SQLite file `@TempDir`:
  - Khởi tạo lần đầu (`firstTimeCharacterResourceInitialization`), save/load 4 tài nguyên (`saveAllFourResources`, `loadAllFourResources`), logout->relogin ngay (`logoutAndReloginPersistence`), shutdown->reopen DB (`restartPersistenceAcrossDatabaseReopen`), tăng/giảm max (`maxResourceIncreasePreservesCurrent`, `maxResourceDecreaseClampsCurrentAndPersists`), sanitize dữ liệu hỏng (`corruptedStoredValuesAreSanitizedSafely`), lỗi UPDATE từ trigger + retry (`databaseWriteFailureKeepsDirtyStateAndRetries`), bỏ qua clean + rapid saves nối tiếp + check tên `ashen-db-worker` (`repeatedSaveOperationsSkipCleanAndPreventStaleOverwrite`), 10 player đồng thời (`concurrentPlayerSaveOperations`), migration v1→v2 bảo toàn `Admin` & `Test1` (`migrationV1ToV2PreservesExistingMilestone1Records`).
- Kiểm thử thực tế trên Paper 1.21.4 + Minecraft Client:
  - Migration `v1 → v2`: **PASS**
  - **TEST A** (Initial state trên Client + SQLite): **PASS**
  - **TEST B** (Consume 4 tài nguyên → Logout → SQLite verify → Relogin `/ashen profile`): **PASS**
  - **TEST C** (Stop Paper → Backup verify → Restart → Relogin `/ashen profile` + SQLite verify): **PASS** (`MILESTONE_2_1_TEST_C_RESTART_PERSISTENCE.md`)

### 2. Các tình huống **CHƯA ĐƯỢC TEST** (Cần bổ sung test tự động / live client)

1. **Client live TEST D (Resource Restore) & TEST E (Multi-player Isolation giữa `Admin` và `Test1`):** hiện **NOT TESTED** trên Minecraft Client thực tế.
2. **Logout đúng lúc `loadOrInitializeAsync` đang chạy trên DB worker (kịch bản REVIEW A1):** Chưa có test dùng latch chặn `ashen-db-worker` trong `loadOrInitializeAsync`, gọi `unloadAndSaveAsync` trước khi load nhả, rồi kiểm tra `activeEntries` có bị sót bản ghi mồ côi hay không.
3. **Out-of-order stale save completion (kịch bản REVIEW B):** Chưa có unit test cho trường hợp một `VersionedSave(v2)` chạy sau `VersionedSave(v5)` đã commit (do thiết kế single-thread `dbExecutor` tuần tự hóa FIFO; cần test trực tiếp `commitSingleIfLatest` / `flushDirtyAsync` sau khi `unloadAndSaveAsync` đã commit bản mới hơn).
4. **Relogin đúng lúc `pendingRetrySaves` còn tồn tại:** Trong `databaseWriteFailureKeepsDirtyStateAndRetries`, test mới gọi `flushDirtyAsync()` sau khi drop trigger, chưa test trường hợp player **đăng nhập lại trong lúc `pendingRetrySaves` vẫn đang giữ bản lỗi** (`loadOrInitializeAsync` nhánh `L175-185`).
5. **Lỗi `flushDirtyAsync()` khi người chơi còn online vs offline:** Chưa có test kích hoạt SQLite failure cho `flushDirtyAsync()` để kiểm chứng `pendingRetrySaves` và `isDirty()` hoạt động đúng khi cả player online lẫn player offline nằm chung batch.
6. **Shutdown khi `flushDirtyAsync` đang chạy / worker quá timeout 5s+2s / `saveAllBlocking()` gặp `SQLException`:** Hoàn toàn chưa có test fault-injection cho REVIEW D1.
7. **Pre-race player (`persistedCharacter = false`) ngắt kết nối & Reset khi còn `pendingRetrySaves`:** Chưa có test kiểm chứng `persistedCharacter = false` không làm nổ FK khi `flushDirtyAsync` / `unloadAndSaveAsync`, và `/ashen admin reset` xóa sạch cả `character_resources` (`ON DELETE CASCADE`) lẫn `pendingRetrySaves`.
8. **`StatConfig` đọc `dirty-save-interval-seconds`:** Chưa có unit test cho giá trị biên (`5`, `3600`), giá trị âm/quá `Integer.MAX_VALUE` (bị dính bug `E2`), và config v1 cũ thiếu key này.

---

## D. Data Safety Assessment

| Rủi ro | Mức rủi ro (Điều kiện bình thường) | Mức rủi ro (Khi gặp lỗi / Race biên) | Đánh giá chi tiết |
|---|---|---|---|
| **Data loss (Mất tài nguyên)** | Thấp | **Trung bình – Cao** | Điều kiện thường: logout, periodic 30s và shutdown hoạt động chuẩn xác (đã qua TEST A/B/C). Khi lỗi DB lúc `onDisable` (`D1`) hoặc crash đột ngột giữa 2 chu kỳ `30s`: có nguy cơ mất tối đa 30s thay đổi hoặc mất phần `saveAllBlocking` lỗi không được xuất dead-letter. |
| **Stale overwrite (Ghi đè dữ liệu cũ)** | Rất thấp | Thấp | Đơn điệu `globalVersionClock` + `lastCommittedVersionByUuid` + single-thread `ashen-db-worker` ngăn chặn rất tốt. Điểm hở duy nhất còn lại là cửa sổ TOCTOU tại `A1` và non-atomic mutation `B1` nếu gọi đa luồng. |
| **Duplicate save / Duplicate row** | Không | Thấp | Khóa chính `uuid` + `ON CONFLICT(uuid) DO UPDATE` ngăn trùng dòng tuyệt đối. Không ghi nếu clean; chỉ có thừa khi periodic flush xếp chồng lúc I/O treo (`E1`) hoặc `handleClassClick` (`A3`). |
| **Thread race** | Thấp | **Trung bình** | Paper hiện chạy game logic trên Main Thread nên hầu hết luồng an toàn; nhưng cặp lock tách biệt ở `A1`, `B1` và việc gọi `StatManager` trên `ashen-db-worker` (`G1`) là rủi ro rõ ràng khi mở rộng sang M2.2. |
| **Shutdown data loss** | Thấp | **Cao (`D1`)** | `awaitTermination` bỏ qua kết quả lần chờ 2s, `connectionLock` không `tryLock` timeout, và `saveAllBlocking()` xóa sạch state khi `SQLException` trong khi vẫn in `"disabled cleanly"`. |
| **Retry data loss** | Thấp | **Trung bình** | `pendingRetrySaves` giữ được snapshot khi logout lỗi, nhưng thiếu retry cap/backoff (`C1`) nên lỗi cố định sẽ giữ mãi hoặc bị `saveAllBlocking` vứt bỏ lúc tắt server (`D1`). |

---

## E. Final Recommendation

### **`BLOCKED – FIX REQUIRED`**

**Lý do bắt buộc:**
1. Có **1 finding mức `HIGH` (`D1`)** trong phần ưu tiên cao nhất (**REVIEW D – Shutdown & Database Worker**): xử lý timeout `shutdownWithFlush`, nguy cơ treo `connectionLock`, xóa state và báo `"disabled cleanly"` ngay cả khi `saveAllBlocking()` ném `SQLException`.
2. Có **4 findings mức `MEDIUM`** về độ an toàn đồng thời (`A1` TOCTOU `sessionEpoch`, `A2` fallback `persistedCharacter=false`, `B1` non-atomic mutation vs version, `C1` `pendingRetrySaves` thiếu retry cap/dead-letter).
3. Về kiểm thử thực tế trên Client: **TEST A, B, C đã PASS**, nhưng **TEST D (Resource Restore)** và **TEST E (Multi-player Isolation)** vẫn đang **`NOT TESTED`**.

> [!IMPORTANT]
> Theo đúng quy tắc READ-ONLY REVIEW, chưa chỉnh sửa bất kỳ dòng mã nguồn, cấu hình, schema hay database nào. Sau khi bạn xem xét và phê duyệt, nên xử lý gói vá nhỏ cho `D1`, `A1`, `A2`, `B1`, `C1` (cùng các gap test đi kèm), rồi hoàn tất **TEST D & E** trước khi chính thức đóng Milestone 2.1 và chuyển sang Milestone 2.2.
