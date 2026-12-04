# SOURCE AUDIT PHASE 1 – SUMMARY & CROSS-CHECK REPORT (`SOURCE_AUDIT_PHASE_1_SUMMARY.md`)

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Môi trường đối chiếu:** Minecraft Paper `1.21.4` | Java `21` | SQLite Schema `v2`  
**Chế độ:** `AUDIT ONLY — NO IMPLEMENTATION — NO BUILD — NO DEPLOY`  
**Ngày hoàn thành:** 2026-12-02  

---

## 1. Scope & Files Inspected

Tổng hợp kết quả của 4 báo cáo chuyên sâu thuộc Phase 1:
1. [CHARACTER_MANAGER_CACHE_AUDIT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/CHARACTER_MANAGER_CACHE_AUDIT.md) (Task A)
2. [EXECUTE_SYNC_CALLSITE_AUDIT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/EXECUTE_SYNC_CALLSITE_AUDIT.md) (Task B)
3. [STAT_MANAGER_LISTENER_AUDIT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/STAT_MANAGER_LISTENER_AUDIT.md) (Task C)
4. [ASHEN_COMMAND_THREAD_SAFETY_AUDIT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/ASHEN_COMMAND_THREAD_SAFETY_AUDIT.md) (Task D)

---

## 2. Cross-Check Previous Findings (`C1–C7` & `D1–D3`)

| Finding ID | Previous Status | Current Evidence | Current Status | Notes |
|---|---|---|---|---|
| **C1** | `notifyListeners` không cô lập exception | `StatManager.java:189-193`: vòng `for (StatChangeListener listener : listeners)` gọi thẳng `listener.onStatsRecalculated(...)` không có `try/catch` | `VERIFIED` | Hiện có 0 listener production, nhưng là rủi ro `HIGH` ngay khi M2.2 gắn HUD/telemetry listener (`STAT-01`). |
| **C2** | Đề xuất XP penalty (`Read DB -> New CharacterData -> Apply -> Write DB -> Replace cache`), `PROPOSED` | `CharacterManager.java`: chỉ có `adminSetLevel` (`298-316`), không có API XP hoặc `applyDeathXpPenaltyAsync` | `PROPOSED` *(chưa triển khai)* | Khớp với bối cảnh M2.1 baseline freeze; chờ M2.2a triển khai sau khi Owner chốt `D1`. |
| **C3** | `player.isOnline()` gọi trong async callback | `PlayerConnectionListener.java:74` truyền `() -> plugin.isEnabled() && player.isOnline()` vào `completeJoinAsync`; được gọi ở `138` và `153` trên `ashen-db-worker` | `VERIFIED` | Về kỹ thuật gọi Bukkit `Player.isOnline()` từ non-main thread. Dù Paper thường đọc flag `volatile`/entity state không crash ngay, vẫn vi phạm nguyên tắc tránh Bukkit API trên async thread; có thể thay bằng `onlineSessions.contains(uuid)` hoặc check trên Main Thread. |
| **C4** | Nguy cơ stale `statsCache` nếu player quit giữa session check và `recalculate` | `PlayerConnectionListener.java:138-149` vs `onPlayerQuit:191-194`; nhánh `SESSION_INVALIDATED` tại `153-159` chỉ unload `ResourceManager`, không gọi lại `statManager.invalidate(uuid)` | `VERIFIED` *(Static race window)* | Nếu quit xảy ra giữa dòng `138` và `148-149`, `recalculate` ghi vào `statsCache` sau `onPlayerQuit.invalidate(uuid)` (`CM-03`). |
| **C5** | `StatManager` cache miss có thể gọi `recalculate` và `notifyListeners` | `StatManager.java:117-121` (`getOrCalculate` gọi `recalculate(data)` -> `notifyListeners` tại `84`) | `VERIFIED` | Đang được gọi từ `AshenCommand.handleAdminInfo:265` (có thể chạy trên `ashen-db-worker`!) và `sendFormattedProfile:636` (Main Thread), gây leak `statsCache` offline (`ADM-01`). |
| **C6** | `DatabaseManager.executeSync()` là `public` | `DatabaseManager.java:296-299` (`public`, dùng `connectionLock.lock()` không timeout). Quét toàn `src/main/java` cho thấy **0 callsites** production | `VERIFIED` *(0 runtime blocking callsites)* | `executeSyncWithTimeout()` chỉ có 2 callsites ở `onDisable()` (`CharacterManager:379`, `ResourceManager:632`) với timeout `2000ms` (`SYNC-01`, `SYNC-02`). |
| **C7** | Single-thread DB executor không bảo đảm mọi cache mutation và future continuation đều tuần tự hóa | `CharacterManager.java:232-236` (`setTutorialCompleted` mutate `CharacterData` in-place trên `ashen-db-worker` trong khi Main Thread gọi `copy()`), `findCharacter:105-108` (`completedFuture` chạy continuation trên caller thread vs `supplyAsync` trên `ashen-db-worker`), `saveAllBlocking:363-400` chạy trên Main Thread | `VERIFIED` | Mọi ghi DB trong `CharacterManager` đều tuần tự trên `ashen-db-worker`, nhưng continuation downstream (`whenComplete`) và in-place mutation (`CM-01`, `CM-02`) không nằm cùng một thread model. |
| **D1** | XP semantics chưa được Owner xác nhận | `src/` chưa có XP logic; trong thiết kế M2.2 đã đề xuất `100 * L^1.65` và các quy tắc XP penalty dưới nhãn `PENDING_OWNER` (`BASE-06`, `BASE-07`) | `PENDING` | Chờ Project Owner phê duyệt trước khi mở M2.2a. |
| **D2** | `applyDeathXpPenaltyAsync` cần xử lý future thất bại khi `DatabaseManager` shutdown | `CharacterManager.java`: chưa có method; `DatabaseManager.supplyAsync` (`254-256, 268-270`) trả `CompletableFuture.failedFuture(IllegalStateException)` khi shutdown | `PROPOSED` / `MISSING` | Khi viết `applyDeathXpPenaltyAsync` ở M2.2a phải gắn `.exceptionally`/`.whenComplete` xử lý `IllegalStateException` shutdown cleanly. |
| **D3** | SQLite `WAL` + `synchronous=NORMAL` không bảo đảm durability tuyệt đối khi OS crash / mất điện | `DatabaseManager.java:819-820`: `stmt.execute("PRAGMA journal_mode = WAL");` và `stmt.execute("PRAGMA synchronous = NORMAL");` | `VERIFIED` | Đúng theo thiết kế SQLite: `WAL + NORMAL` chống hỏng cấu trúc DB nhưng các giao dịch vừa commit chưa `fsync`/checkpoint có thể mất nếu mất điện đột ngột / OS crash. Đã có `ResourceRecoveryLog` hỗ trợ phục hồi snapshot tài nguyên nếu lỗi ghi lúc shutdown. |

---

## 3. Direct Answers to the 10 Final Summary Questions

1. **`CharacterManager` cache có thread-safe không?**
   **Tương đối an toàn cho M2.1, nhưng chưa tuyệt đối theo Java Memory Model.** `cache`, `onlineSessions`, `loadingPlayers` đều dùng `ConcurrentHashMap`, mọi API đọc ngoài (`getCached`, `findCharacter`, `loadPlayer`) đều trả `data.copy()`, và mọi DB write đều tuần tự trên `ashen-db-worker`. Tuy nhiên `setTutorialCompleted` (`232-236`) mutate trực tiếp object mutable `CharacterData` trong `cache` (các field không `volatile`) song song với lúc Main Thread gọi `.copy()` (`CM-01`).
2. **Có nguy cơ stale cache không?**
   **Có, ở hai vị trí cấp `StatManager.statsCache` (không phải `CharacterManager.cache`):**
   - Cửa sổ race lúc Quit giữa `completeJoinAsync` (`PlayerConnectionListener.java:138`) và `statManager.recalculate` (`148-149`) (`CM-03` / `C4`).
   - `/ashen admin info <offline_player>` gọi `statManager.getOrCalculate(data)` khiến `statsCache` lưu vĩnh viễn entry của người chơi offline (`ADM-01`).
3. **Có nguy cơ lost updates không?**
   **Trong `CharacterManager` hiện tại: RẤT THẤP (không thấy lost update giữa các lệnh ghi DB hiện có)** vì toàn bộ `selectRace`, `selectClass`, `setTutorialCompleted`, `adminSet*`, `unloadPlayer` đều đọc/ghi tuần tự FIFO trên single-thread `ashen-db-worker` và kiểm tra `onlineSessions` khi rejoin. Nguy cơ chỉ phát sinh nếu ở M2.2 có code mới giữ `CharacterData` từ `getCached()` rồi ghi đè mà không qua `supplyAsync` read-modify-write.
4. **`executeSync` có thể block Main Thread không?**
   **Hiện tại: KHÔNG có callsite nào trong gameplay/commands (`0` callsites của `executeSync()` trong `src/main/java`).** Hai callsite `executeSyncWithTimeout()` (`CharacterManager:379`, `ResourceManager:632`) chỉ chạy trong `AshenRPG.onDisable()` với timeout khóa `2000ms` (`POTENTIALLY BLOCKING` có kiểm soát). Tuy nhiên `executeSync()` vẫn là `public` không timeout (`SYNC-01`), cần hạn chế trước khi code M2.2.
5. **`StatManager` listeners có exception isolation không?**
   **KHÔNG.** `StatManager.notifyListeners()` (`189-193`) không có `try/catch` (`STAT-01` / `C1`).
6. **Listener lifecycle có an toàn không?**
   **Chưa hoàn chỉnh cho M2.2.** Hiện có `0` listener đăng ký trong production nên chưa lỗi ở M2.1. Nhưng `StatManager` thiếu `unregisterListener()`, không chống đăng ký trùng lặp (`STAT-03`), và `notifyListeners()` có thể chạy trên cả `Bukkit Main Thread` lẫn `ashen-db-worker` (`STAT-02`).
7. **`AshenCommand.handleAdminInfo()` có thread-safe không?**
   **An toàn về gửi message & không block Main Thread (`runSync`), nhưng KHÔNG an toàn tuyệt đối ở bước `statManager.getOrCalculate(data)` (`265`).** Với offline player (cache miss), dòng `265` chạy trên `ashen-db-worker`, ghi `statsCache` không bao giờ dọn (`ADM-01`), kích hoạt `notifyListeners` sai thread, và không bắt lỗi nếu `getOrCalculate` ném exception (`ADM-02`).
8. **Những finding nào đã được xác minh (`VERIFIED`)?**
   - Từ audit trước: `C1`, `C3`, `C4` (static race window), `C5`, `C6`, `C7`, `D3`.
   - Phát hiện chi tiết mới trong source: `CM-01`, `CM-02`, `CM-03`, `SYNC-01`, `SYNC-02`, `STAT-01`, `STAT-02`, `STAT-03`, `ADM-01`, `ADM-02`.
   - Còn trạng thái `PROPOSED`/`PENDING`/`MISSING` trong source: `C2`, `D1`, `D2`, `CM-05`.
9. **Những finding nào cần runtime testing?**
   - `CM-03` / `C4` (stress test rapid join/quit để tái hiện race window giữa `completeJoinAsync` và `onPlayerQuit`).
   - `CM-01` (stress test concurrent `setTutorialCompleted` + `getCached` under load).
   - `SYNC-02` / shutdown batch latency khi hàng trăm `ResourceManager`/`CharacterManager` dirty entries flush trong `onDisable()`.
   - `STAT-01` / `STAT-02` / `ADM-01` sau khi triển khai ActionBar HUD listener thực tế trên Paper `1.21.4` ở M2.2.
10. **Những quyết định nào cần Owner Approval?**
    - **Chốt `D1` (XP & Death Penalty semantics):** Phê duyệt XP curve (`100 * L^1.65`) và hành vi trừ XP khi chết để triển khai `C2`/`D2` ở M2.2a.
    - **Phê duyệt gói Pre-M2.2 Hardening (4 sửa lỗi nhỏ trước khi mở rộng M2.2):**
      1. Bọc `try/catch` cô lập trong `StatManager.notifyListeners()` + thêm `unregisterListener()` (`STAT-01`, `STAT-03`).
      2. Thêm `StatManager.calculateSnapshotOnly()` cho `AshenCommand.handleAdminInfo()` + gắn `.exceptionally` (`ADM-01`, `ADM-02`).
      3. Invalidate `statManager` trong `SESSION_INVALIDATED` (`CM-03`) và thay `player.isOnline()` trong `completeJoinAsync` bằng flag an toàn thread (`C3`), kèm copy-on-write trong `setTutorialCompleted` (`CM-01`).
      4. Thu hẹp visibility `DatabaseManager.executeSync()` để chống dev gọi nhầm trên Main Thread (`SYNC-01`).
    - **Chấp nhận rủi ro `D3`:** Duy trì `WAL + synchronous=NORMAL` (hiệu năng cao + `ResourceRecoveryLog`) hay đổi sang `synchronous=FULL`?

---

## 4. Static Analysis Limitations & Safety Attestation

- **Giới hạn phân tích tĩnh:** Đợt kiểm toán này chỉ đọc và truy vết source code tĩnh; không biên dịch (`mvn`), không chạy test (`JUnit`), và không chạy live Paper server. Các điều kiện race phụ thuộc timing (`CM-01`, `CM-03`, `C4`) được xác nhận về mặt cấu trúc qua code path nhưng xác suất xảy ra phụ thuộc runtime.
- **Xác nhận An toàn (`AUDIT ONLY`):** Không có bất kỳ file Java, YAML, SQLite database, `pom.xml`, candidate JAR, hoặc live server nào bị chỉnh sửa. Toàn bộ 5 báo cáo được ghi độc lập vào `design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/`.
