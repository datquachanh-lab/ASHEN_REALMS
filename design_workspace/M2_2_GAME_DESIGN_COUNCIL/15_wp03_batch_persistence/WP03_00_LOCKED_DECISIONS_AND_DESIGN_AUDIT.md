# WP03_00 · Kiểm toán Thiết kế `CharacterRepository.updateBatch` & Batch Persistence Flush

**ASHEN REALMS: THE ETERNAL TOWER · Milestone 2.2 · WP-03 · 05/12/2026 · Kiểm toán trước thiết kế (`READ-ONLY`)**

Mốc nền hiện hành: **`WP06-S5 COMPLETE`** (**`640/640 PASS`**, `55` suites, **`14/14` QA PASS**, `target/AshenRPG.jar` `SHA-256: 943906976370BBEC87E2765ECBA735C30C9D67D1DF658929D620687DF6AA24DA`, Git tag `m2.2-complete` @ `f4f4e12`). Tài liệu này chỉ kiểm toán đọc mã nguồn và hồ sơ; **chưa sửa mã nguồn, chưa build, chưa chạy test hay Paper**. `Q01`–`Q10` ở mục 4 là câu hỏi quyết định trình Owner ký ở `WP03_06`.

---

## 1. Hợp đồng Kế thừa & Bất biến Đóng băng (`LOCKED`)

| Nguồn | Hợp đồng / Bất biến bắt buộc giữ nguyên |
|---|---|
| `WP01_OWNER_REVIEW_SUMMARY.md`, `WP01-OPEN-01..05`, `WP01-Q3 A` | SQLite **Schema v2** (`6` bảng, không nâng v3); Recovery **v2** (`ARCR`/`ARCS` frame `76B` theo `WP01-OPEN-04` Option B; `ARCL`/`ARLS` giữ nguyên `sequence_no` theo `WP01-OPEN-05` Option A); **Minimal Fail-Closed** + deferred close khi worker còn sống (`WP01-OPEN-02`); **0** `Statement.setQueryTimeout()` (`WP01-Q3 A`, dùng `SQLiteConnection.setBusyTimeout(2000)` trong `FINAL_PERSISTENCE` và khôi phục `5000` trong `finally`). |
| `WP02_06_OWNER_DECISION_REGISTER.md` (`WP02-D1..D4`, `WP02-OPEN-01`) | `DatabaseManager.executeSync()` giữ **`package-private`** với **`0` production callsites**; `CharacterData` giữ mô hình **Copy-on-Write** (`WP02-D3`); `SessionKey`/`SessionRegistry` kiểm epoch; không chặn Main Thread chờ DB future trong gameplay online. |
| `WP06_06_OWNER_DECISION_REGISTER.md` Rev `1.4`, `WP06_S5_PACKAGING_REPORT.md` | Bảo toàn đủ **`640/640` test** (`218` pre-WP-04 + `61` WP-04 + `311` WP-05 + `50` WP-06); Pure-Java tuyệt đối cho `database/*` & `character/recovery/*` (**0** `org.bukkit.*`, **0** `io.papermc.*`, **0** `Thread.sleep`, **0** `System.currentTimeMillis()`); quy tắc đóng gói **`WP05-S5-EX-01`** (`0` class trùng `target/test-classes`, chỉ 3 ngoại lệ `ResourceRecoveryLog$*ForTest.class`). |

---

## 2. Truy nguyên `WP01-OPEN-03` & Hiện trạng Đường Ghi Hiện Tại

### 2.1. Hiện trạng `CharacterRepository` vs `ResourceRepository`
- **`CharacterRepository.java` (314 dòng):** Hiện chỉ có các thao tác **per-row**:
  - `insert(Connection, CharacterData)` (giao dịch tường minh trên `players` + `player_floors`)
  - `update(Connection, CharacterData)` (`UPDATE_PLAYER` đơn lẻ, tự nó không mở transaction)
  - `updateUsername`, `updateRace`, `updatePlayerClass`, `updateTutorialCompleted` (giao dịch `players` + `player_floors`), `deleteByUuid`
  - **Chưa có** `updateBatch(...)` (đã được chủ động hoãn tại `WP01-OPEN-03`).
- **`ResourceRepository.java` (209 dòng):** Đã có sẵn `upsertBatch(Connection, List<StoredResources>, boolean requireExistingPlayer)` bọc trong `setAutoCommit(false)` → `addBatch()` → `executeBatch()` → `commit()` (hoặc `rollback()` trong `catch (SQLException)`).

### 2.2. Tất cả Đường Ghi `CharacterData` & `CharacterResources` Hiện Hành

| Đường ghi | Callsite thực tế | Cơ chế hiện tại | Ghi chú kiến trúc cho `WP-03` |
|---|---|---|---|
| **Periodic dirty-save timer (`30s`)** | `AshenRPG.onEnable()` (`L134–L144`) | Chỉ gọi `resourceManager.flushDirtyAsync()` (dùng `ResourceRepository.upsertBatch`). `CharacterManager` **không** có dirty timer định kỳ. | Mọi đột biến `CharacterData` hiện tại (`selectRace`, `selectClass`, `setTutorialCompleted`, `addXpAsync`/`applyDeathXpPenaltyAsync`, `admin*`) đều **write-through** trực tiếp trên `ashen-db-worker`. |
| **Player quit / unload** | `PlayerConnectionListener.onPlayerQuit()` → `CharacterManager.unloadPlayer(UUID, epoch)` (`L535–L559`) | Đẩy task lên `ashen-db-worker`, xóa `cache` dưới `synchronized (sessions)`, đọc lại `repository.findByUuid` (tránh ghi đè XP vừa commit lúc offline), cập nhật `updated_at` và gọi `repository.update(conn, snapshot)`. | Nếu giữ write-through ở runtime, `unloadPlayer` chỉ cần flush 1 row; nếu có dirty cache phải cẩn trọng tránh race với `persistXp`. |
| **Plugin shutdown (`FINAL_PERSISTENCE`)** | `AshenRPG.onDisable()` → `PluginShutdown.stop()` → `DatabaseManager.shutdownWithRecoveryFlush()` → `ResourceManager.flushForShutdown()` + `CharacterManager.flushForShutdown()` (`L571–L612`) | `CharacterManager.flushForShutdown()` sao chép **toàn bộ** `cache.values()` (sắp theo `UUID`, gán `updatedAt = now`), gọi `databaseManager.executeSyncWithTimeout(...)` và chạy **vòng lặp per-row** `for (CharacterData s : snapshots) if (!repository.update(conn, s)) throw SQLException`. | Hiện tại `connection.getAutoCommit()` là `true` nên `N` nhân vật tạo **`N` transaction SQLite riêng lẻ**. Khi lỗi ở nhân vật thứ `k`, `1..k-1` đã commit còn toàn bộ `snapshots` được export sang `CharacterRecoveryLog` (đối chiếu ở `Wp01S4WiringTest.t36_a_partialRowsReplayOnlyC`). |

### 2.3. Ràng buộc SQLite JDBC trong `DatabaseManager.java` (919 dòng)
- **Kết nối & PRAGMA (`L731–L737`, `L910–L918`):** `SQLiteConfig.setBusyTimeout(5000)` (`NORMAL_BUSY_MS`), `PRAGMA foreign_keys = ON`, `PRAGMA journal_mode = WAL`, `PRAGMA synchronous = NORMAL`, `autoCommit = true` mặc định.
- **Điều phối luồng:** Mọi tác vụ async chạy trên executor đơn luồng `ashen-db-worker`; `executeSyncWithTimeout` khóa `ReentrantLock connectionLock` trong `lockTimeoutMs` (`2000 ms` mặc định).
- **Shutdown:** Khi `dbExecutor` không dừng kịp trong `5000 + 2000 ms`, `DatabaseManager` chuyển `SHUTDOWN_INCOMPLETE`, bỏ qua `FINAL_PERSISTENCE` và nhường quyền `Connection.close()` cho worker còn sống (`WP01-OPEN-02`). Khi worker dừng sạch, `flushWithScopedTimeout` hạ `busy_timeout` xuống `2000 ms` (`FINAL_BUSY_MS`) rồi khôi phục `5000 ms` trong `finally`.

---

## 3. Phân tích Rủi ro Cốt lõi của `updateBatch` trên SQLite + Recovery v2

| Mã | Mức | Rủi ro khi áp dụng `CharacterRepository.updateBatch` | Hệ quả nếu không kiểm soát & Yêu cầu thiết kế |
|---|---|---|---|
| **`WP03-R01`** | **P0** | **All-or-Nothing Rollback vs `WP01-T36` Partial Recovery** | Nếu bọc cả `N` row trong 1 transaction `executeBatch()` và row `k` lỗi (`SQLException` / trigger / `SQLITE_BUSY`), `rollback()` hủy cả `1..k-1`. Cần quyết định rõ: (A) export trọn chunk sang `CharacterRecoveryLog` khi rollback, hoặc (B) rollback chunk rồi fallback per-row để cứu các row hợp lệ (giữ nguyên hành vi `WP01-T36` trong `Wp01S4WiringTest`). |
| **`WP03-R02`** | **P0** | **`executeBatch()` trả `0` (missing row) nhưng không ném `SQLException`** | `PreparedStatement.executeBatch()` trả `int[]` update counts. Nếu 1 UUID đã bị xóa (`adminResetCharacter`) hoặc thiếu trong `players`, SQLite trả `0` cho phần tử đó mà không throw. Phải kiểm tra `int[]` (`count == 0` hoặc `Statement.EXECUTE_FAILED`) và xử lý nhất quán (ném lỗi hoặc bỏ qua có chủ đích). |
| **`WP03-R03`** | **P0** | **Stale Snapshot / Concurrent Dirty Race (Copy-on-Write & Epoch)** | Nếu mở periodic dirty-save cho `CharacterData` ngoài shutdown, snapshot chụp trước một `persistXp` hoặc đổi epoch (`loadPlayer`/`unloadPlayer`) có thể ghi đè dữ liệu mới hơn hoặc xóa nhầm cờ `dirty`. Cần gắn monotonic revision/version + kiểm `SessionRegistry` tương tự `ResourceManager.VersionedSave`, hoặc giới hạn `updateBatch` ở `FINAL_PERSISTENCE` (nơi worker đã drain xong). |
| **`WP03-R04`** | **P1** | **Kích thước Chunk & Ngân sách Shutdown (`2000 ms` `FINAL_BUSY_MS`)** | Batch quá lớn (hàng trăm/nghìn row) giữ transaction WAL lâu hơn khi shutdown; cần chia chunk hữu hạn (ví dụ `50` hoặc `100` rows/chunk) để cân bằng hiệu năng và độ trễ đóng kết nối. |
| **`WP03-R05`** | **P1** | **Ghi dư thừa nhân vật chưa từng thay đổi lúc Shutdown** | Hiện `CharacterManager.flushForShutdown()` ghi lại toàn bộ `cache.values()` dù các mutation đã write-through. Dùng batch hợp nhất giúp giảm từ `N` transaction xuống `ceil(N / chunkSize)` transaction, hoặc có thể kết hợp dirty tracking nếu được Owner duyệt. |
| **`WP03-R06`** | **P1** | **Bảo toàn thứ tự `XP` & `DeathClaims` (`WP-04` Oracle `#6/#7`)** | `CharacterManager.persistXp` đọc trực tiếp DB và cập nhật `players` + `cache` tuần tự trên `ashen-db-worker`. Tuyệt đối không chuyển `addXpAsync`/`applyDeathXpPenaltyAsync` sang trì hoãn mất tính tuần tự giao dịch. |

---

## 4. Danh mục Câu hỏi Quyết định cho `WP03_06` (`Q01`–`Q10` · `PENDING_OWNER`)

| Mã | Chủ đề | Option A | Option B | Tác động kỹ thuật |
|---|---|---|---|---|
| **`Q01`** | Phạm vi gọi `CharacterRepository.updateBatch` | Chỉ dùng cho **`CharacterManager.flushForShutdown()`** (`FINAL_PERSISTENCE`), giữ runtime write-through hiện hữu. | Dùng cho **cả shutdown flush lẫn periodic dirty-save timer** cho `CharacterData`. | A giữ nguyên mô hình write-through đơn giản, ít rủi ro `WP03-R03`/`R06`; B cần thêm dirty tracking + revision fence trên `CharacterManager`. |
| **`Q02`** | Tập nhân vật flush khi shutdown | Giữ hành vi hiện tại: flush toàn bộ `cache.values()` theo `updateBatch` (hoặc chunk). | Chỉ flush các nhân vật được đánh dấu dirty (nếu không còn dirty vì write-through thì skip ghi DB). | A bảo đảm `updated_at` shutdown đồng bộ như test `Wp01S4WiringTest` hiện có; B giảm I/O shutdown xuống `0` khi không có thay đổi chưa lưu. |
| **`Q03`** | Chính sách Transaction & Failure Fallback | **1 transaction nguyên tử / chunk:** nếu `executeBatch` lỗi thì rollback trọn chunk và export toàn bộ chunk đó sang `CharacterRecoveryLog`. | **Rollback chunk + fallback per-row:** khi chunk lỗi thì rollback rồi thử `repository.update` từng row để cứu row hợp lệ, chỉ export các row còn lại / bộ ảnh cần thiết sang `CharacterRecoveryLog`. | Ảnh hưởng trực tiếp tương thích với oracle `WP01-T36` (`A, B` commit còn `C` vào recovery) và độ phức tạp rollback. |
| **`Q04`** | Xử lý phần tử trả `updateCount == 0` trong `executeBatch` | Coi `count == 0` là lỗi thiếu nhân vật (`SQLException`), rollback chunk và kích hoạt luồng recovery/báo lỗi (giống `flushForShutdown` hiện nay). | Cho phép cờ `skipMissing` (hoặc bỏ qua nếu đã xóa bởi `adminReset`) và trả về số row thực sự cập nhật. | Quyết định hợp đồng trả về (`int` hoặc `int[]`) của `CharacterRepository.updateBatch`. |
| **`Q05`** | Kích thước Chunk (`batchSize`) | Cố định hằng số an toàn trong mã nguồn (ví dụ **`50` rows/chunk**). | Cấu hình hóa qua `config.yml` (có clamp an toàn `[1..500]`, mặc định `50`). | Giới hạn thời gian giữ WAL transaction và tương thích `FINAL_BUSY_MS = 2000 ms`. |
| **`Q06`** | Bảo vệ Stale Snapshot & Epoch | Giữ mọi đột biến runtime write-through trên `ashen-db-worker`; `updateBatch` chỉ chạy sau khi worker đã drain xong (`FINAL_PERSISTENCE`). | Thêm monotonic `revision` trên entry của `CharacterManager` + kiểm tra `SessionRegistry` để chỉ clear `dirty` khi revision khớp (bắt buộc nếu chọn `Q01 = B`). | Ràng buộc bắt buộc để đóng `WP03-R03` nếu có async batch ngoài shutdown. |
| **`Q07`** | Nhãn thời gian `updated_at` trong `updateBatch` | Dùng 1 mốc `now` chung cho lượt `flushForShutdown` (khớp hành vi hiện tại & `verifyMatchingSnapshot` trong `Wp01S4WiringTest`). | Giữ `updated_at` riêng của từng lần đột biến gần nhất trên mỗi `CharacterData`. | Liên quan trực tiếp canonical payload `CRC32` khi đối chiếu `CharacterRecoveryLog` với SQLite. |
| **`Q08`** | Phạm vi đối với `ResourceRepository.upsertBatch` | Giữ nguyên `ResourceRepository.upsertBatch` hiện có (chỉ triển khai `CharacterRepository.updateBatch` đúng tên `WP01-OPEN-03`). | Bổ sung cùng chuẩn chunking & kiểm tra `int[]` count cho `ResourceRepository.upsertBatch` để đồng bộ cả 2 repository. | Xác định phạm vi tệp chạm trong `database/`. |
| **`Q09`** | Tiêu chí Benchmark SQLite (`WP-03`) | Chạy benchmark tự động trên temp SQLite DB với các mốc **`1`, `10`, `50`, `200` dirty characters**, so sánh thời gian per-row vs `updateBatch` và kiểm chứng `0` regression `640/640`. | Chỉ cần unit/integration test đúng sai chức năng (`0` regression `640/640`), không bắt buộc báo cáo benchmark định lượng. | A cung cấp bằng chứng định lượng hiệu năng thực tế của `updateBatch`. |
| **`Q10`** | Mức kiểm chứng cuối cho `WP-03` | Pure-Java JUnit 5 + temp SQLite DB + 1 vòng headless Paper 1.21.4 trên sandbox cô lập (`0` đụng `server/` & `test_runtime_server/`). | Chỉ Pure-Java JUnit 5 + temp SQLite DB (`mvn clean package`, `0` mở Paper sandbox). | Xác định có cần cấp quyền sandbox Paper cho `WP-03` hay không. |

---

## 5. Chỉ mục Nguồn Đã Kiểm Toán (Read-Only)

- **Tài liệu nền & WP-01/02/06:** [MILESTONE_2_1_BASELINE_FREEZE.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_BASELINE_FREEZE.md), [MILESTONE_2_2_HANDOVER_NOTES.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_2_HANDOVER_NOTES.md), [WP01_OWNER_REVIEW_SUMMARY.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/09_wp01_database_shutdown/WP01_OWNER_REVIEW_SUMMARY.md), [WP02_06_OWNER_DECISION_REGISTER.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/11_wp02_pre_m22_hardening/WP02_06_OWNER_DECISION_REGISTER.md), [WP06_06_OWNER_DECISION_REGISTER.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/14_wp06_hud_and_runtime_verification/WP06_06_OWNER_DECISION_REGISTER.md), [WP06_S5_PACKAGING_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/14_wp06_hud_and_runtime_verification/WP06_S5_PACKAGING_REPORT.md).
- **Mã nguồn & Test đã đọc:** [DatabaseManager.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java), [CharacterRepository.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/CharacterRepository.java), [ResourceRepository.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/ResourceRepository.java), [PluginShutdown.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/PluginShutdown.java), [CharacterManager.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/character/CharacterManager.java), [CharacterData.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/character/CharacterData.java), [CharacterRecoveryLog.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/character/recovery/CharacterRecoveryLog.java), [AppliedRecoveryLedger.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/character/recovery/AppliedRecoveryLedger.java), [ResourceManager.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/resources/ResourceManager.java), [Wp01S4WiringTest.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/test/java/com/ashenrealms/rpg/Wp01S4WiringTest.java).
