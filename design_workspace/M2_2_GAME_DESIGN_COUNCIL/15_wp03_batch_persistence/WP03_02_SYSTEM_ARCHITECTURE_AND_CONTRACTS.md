# WP03_02 · Kiến trúc Hệ thống và Hợp đồng Tích hợp

**ASHEN REALMS: THE ETERNAL TOWER · Milestone 2.2 · WP-03 · Revision 1.0 · 06/12/2026 · Hồ sơ thiết kế**

**LOCKED** — SQLite Schema v2, Recovery v2, `WP01-OPEN-02` Minimal Fail-Closed, `WP01-Q3 A` (0 `setQueryTimeout()`), `DatabaseManager.executeSync()` `package-private` (`0` prod callsites), Pure-Java cho `database/*` và `character/recovery/*` (**0** import Bukkit/Paper, **0** `Thread.sleep`, **0** `System.currentTimeMillis()`). **PENDING_OWNER** — `Q01`–`Q10`. [Kiểm toán WP03_00](WP03_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md) · [Phạm vi WP03_01](WP03_01_SCOPE_AND_REQUIREMENTS.md).

---

## 1. Luồng Dữ liệu & Biên Phụ thuộc

```text
AshenRPG.onDisable()
  └─ HUD.close() → skills.close() → combat.close() → PluginShutdown.stop(...)
       └─ DatabaseManager.shutdownWithRecoveryFlush(...)
            ├─ drain ashen-db-worker (5000ms + 2000ms force; nếu timeout → SHUTDOWN_INCOMPLETE / deferred close)
            └─ FINAL_PERSISTENCE (busy_timeout = 2000ms)
                 ├─ ResourceManager.flushForShutdown() → ResourceRepository.upsertBatch(...)
                 └─ CharacterManager.flushForShutdown() → CharacterRepository.updateBatch(...)
                      ├─ Chunk commit thành công → hoàn tất (xóa cache nếu sạch)
                      └─ Chunk/row lỗi hoặc hết budget → CharacterRecoveryLog.export(...) (v2 CRC32)
```

---

## 2. Hợp đồng API `CharacterRepository.updateBatch` (`WP03-FR-01`)

- **Bảo toàn API cũ:** Giữ nguyên `public boolean update(Connection, CharacterData)` để `unloadPlayer`, `persistXp`, `adminSetLevel` và toàn bộ `640/640` test hiện hành hoạt động không đổi.
- **Kiểu kết quả đề xuất (bất biến, thuần Java):**
  - `public record BatchFailure(CharacterData snapshot, Reason reason, SQLException error)` với `enum Reason { MISSING_ROW, SQL_ERROR }`.
  - `public record BatchUpdateResult(int committedCount, List<CharacterData> committedSnapshots, List<BatchFailure> failures)`.
- **Chữ ký đề xuất:**
  - `public BatchUpdateResult updateBatch(Connection connection, List<CharacterData> snapshots, int chunkSize, boolean skipMissing)` (hoặc overload mặc định dùng `chunkSize` theo `Q05` và `skipMissing` theo `Q04`).
- **Kiểm tra `int[]` từ `PreparedStatement.executeBatch()` (`Q04`):**
  - Duyệt từng phần tử `counts[i]` tương ứng `chunk.get(i)`:
    - `counts[i] > 0` hoặc `counts[i] == Statement.SUCCESS_NO_INFO`: coi là cập nhật thành công.
    - `counts[i] == 0`: missing row (`players` không còn dòng `uuid`) → xử lý theo `Q04` (`Option A`: ném `SQLException` để rollback chunk và export recovery; `Option B`: ghi nhận skip/missing tùy cờ `skipMissing`).
    - `counts[i] == Statement.EXECUTE_FAILED`: thất bại thực thi → xử lý như lỗi SQL trên chunk.

---

## 3. Máy Trạng thái Transaction, `autoCommit` & Fallback (`WP03-FR-02`, `Q03`)

Mỗi chunk (`<= chunkSize` rows, `Q05`) thực hiện theo thứ tự chặt:

1. `boolean prevAutoCommit = connection.getAutoCommit();`
2. `connection.setAutoCommit(false);`
3. Trong `try`:
   - `PreparedStatement stmt = connection.prepareStatement(UPDATE_PLAYER);`
   - Bind 11 tham số cho từng `CharacterData` trong chunk → `stmt.addBatch();`
   - `int[] counts = stmt.executeBatch();`
   - Kiểm tra `counts` theo `Q04`. Nếu toàn chunk hợp lệ → `connection.commit();` và cộng vào `committedSnapshots`.
4. Trong `catch (SQLException ex)`:
   - Gọi `connection.rollback();` (nếu `rollback()` ném lỗi, gắn `ex.addSuppressed(rollbackEx)`).
   - Rẽ nhánh theo **`Q03`**:
     - **`Q03 Option A`:** Đưa toàn bộ `chunk` vào `failures` (với `ex`) để `CharacterManager` export cả chunk sang `CharacterRecoveryLog`. *(Lưu ý: `Wp01S4WiringTest.t36_a_partialRowsReplayOnlyC` hiện kỳ vọng `A, B` commit được còn `C` vào recovery; nếu chọn A cần cập nhật kỳ vọng kiểm chứng tương ứng hoặc dùng fallback ở B.)*
     - **`Q03 Option B`:** Sau khi `rollback()` chunk sạch, khôi phục `autoCommit = true` (hoặc chạy mini-transaction từng row trong chunk) và gọi lại `update(connection, row)` cho từng phần tử: row nào thành công đưa vào `committedSnapshots`, row nào lỗi/missing đưa vào `failures` để export sang `CharacterRecoveryLog` — bảo toàn nguyên vẹn `WP01-T36`.
5. Trong `finally`:
   - Luôn khôi phục `connection.setAutoCommit(prevAutoCommit);` để không bao giờ rò trạng thái `autoCommit = false` sang tác vụ khác trên `ashen-db-worker`.

---

## 4. Hợp đồng Shutdown, Concurrency & Timestamp (`WP03-FR-03`, `WP03-FR-04`)

- **Thứ tự `PluginShutdown.stop` (`AshenRPG.onDisable`):**
  1. `hud.close()` → `skills.close()` → `combat.close()` → `cancelTasks.run()`.
  2. `DatabaseManager.shutdownWithRecoveryFlush`: drain `ashen-db-worker` (`5000 ms` + `2000 ms` force). Nếu worker chưa dừng → `SHUTDOWN_INCOMPLETE`, **không** chạy `FINAL_PERSISTENCE`, giữ lock cho deferred close (`WP01-OPEN-02`).
  3. Khi `FINAL_PERSISTENCE`: `ResourceManager.flushForShutdown()` → `CharacterManager.flushForShutdown()`.
- **Kiểm tra ngân sách thời gian giữa các chunk (`WP03-R05`):**
  - Trước khi chạy chunk tiếp theo trong `flushForShutdown()`, kiểm tra thời gian còn lại so với `shutdownLockTimeoutMillis` (hoặc trạng thái `shuttingDown` / interrupt); nếu không đủ ngân sách an toàn, dừng chạy thêm chunk và đẩy toàn bộ các chunk chưa commit sang `CharacterRecoveryLog.export(...)` theo Minimal Fail-Closed.
- **Chống stale snapshot & đổi phiên (`Q01`, `Q06`, `WP-04` Oracle `#6/#7`):**
  - Nếu `Q01 = Option A` (chỉ dùng `updateBatch` ở `flushForShutdown`): `ashen-db-worker` đã drain xong trước `FINAL_PERSISTENCE`, mọi `persistXp`/`unloadPlayer` đã hoàn tất nên không có race ghi đồng thời.
  - Nếu `Q01 = Option B` (thêm periodic dirty-save): mỗi entry trong `CharacterManager` phải mang monotonic `dirtyRevision` (tăng trên mỗi đột biến Copy-on-Write) + kiểm tra `SessionRegistry.isCurrent(uuid, epoch)`; worker chỉ xóa cờ `dirty` sau khi commit thành công nếu `entry.revision == capturedRevision`. `addXpAsync`/`applyDeathXpPenaltyAsync` giữ nguyên write-through tuần tự trên `ashen-db-worker`.
- **Nhãn thời gian `updated_at` & Clock (`Q07`, `WP03-R06`):**
  - Không dùng `System.currentTimeMillis()` trực tiếp (giữ sạch static scan `0` vi phạm); truyền `Clock` (mặc định `Clock.systemUTC()`, inject được trong test) để lấy `nowMillis` một lần cho cả lượt `flushForShutdown` (`Q07 Option A`) hoặc đọc từ `snapshot.getUpdatedAt()` (`Q07 Option B`).
- **Ranh giới `ResourceRepository.upsertBatch` (`Q08`):**
  - Giữ nguyên `ResourceRepository.upsertBatch` nếu `Q08 = Option A`; nếu `Q08 = Option B` thì bổ sung chunking + kiểm tra `int[]` tương ứng mà không đổi `StoredResources` hay Schema v2.
