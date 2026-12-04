# DATABASE TIMEOUT SEMANTICS AUDIT (`DATABASE_TIMEOUT_SEMANTICS_AUDIT.md`)

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Giai đoạn:** Source Audit Phase 1 — Supplemental Verification **TASK F**  
**Chế độ:** `AUDIT ONLY — NO IMPLEMENTATION — NO BUILD — NO DEPLOY`  
**Ngày kiểm toán:** 2026-12-02  

---

## 1. Exact Implementation of `executeSyncWithTimeout()` (`DatabaseManager.java:306-333`)

```java
public <T> T executeSyncWithTimeout(SqlFunction<Connection, T> work, long timeoutMillis) throws SQLException {
    Objects.requireNonNull(work, "work must not be null");
    long waitMs = Math.max(1L, timeoutMillis);
    this.lastSyncTimeoutMillisForTest = waitMs;
    if (shuttingDown && workerTimedOutDuringShutdown
            && connectionLock.isLocked() && !connectionLock.isHeldByCurrentThread()) {
        throw new SQLException(
                "SQLite connection lock is still held by a timed-out worker thread during shutdown");
    }
    boolean acquired;
    try {
        acquired = connectionLock.tryLock(waitMs, TimeUnit.MILLISECONDS);
    } catch (InterruptedException ex) {
        Thread.currentThread().interrupt();
        throw new SQLException("Interrupted while waiting for SQLite connection lock", ex);
    }
    if (!acquired) {
        throw new SQLException("Timed out waiting for SQLite connection lock after " + waitMs + "ms");
    }
    try {
        if (!initialized || closeRequested || connection == null || connection.isClosed()) {
            throw new SQLException("DatabaseManager is not initialized or connection is closed");
        }
        return work.apply(connection);
    } finally {
        connectionLock.unlock();
    }
}
```

- **Execution thread:** Bất kỳ caller thread nào; trong `src/main/java` hiện tại chỉ được gọi từ `Bukkit Main Thread` trong `AshenRPG.onDisable()` qua `ResourceManager.saveAllBlocking()` (`632`) và `CharacterManager.saveAllBlocking()` (`379`).
- **Confidence level:** `HIGH` (Static verification).

---

## 2. Scope of `connectionLock` Timeout vs SQLite `busy_timeout` vs Query Timeout

1. **Phạm vi của `timeoutMillis` (`DatabaseManager.java:317`):**
   - `timeoutMillis` **CHỈ** giới hạn thời gian chờ chiếm giữ `ReentrantLock connectionLock` (`tryLock(waitMs, TimeUnit.MILLISECONDS)`).
   - Mặc định trong shutdown là `DEFAULT_LOCK_TIMEOUT_MS = 2_000L` (`DatabaseManager.java:45`).
2. **Cấu hình `PRAGMA busy_timeout` (`DatabaseManager.java:817`):**
   ```java
   stmt.execute("PRAGMA foreign_keys = ON");
   stmt.execute("PRAGMA busy_timeout = 5000");
   ```
   - Khi mở kết nối, SQLite được cấu hình `busy_timeout = 5000` (5,000 ms) cho mỗi lần gặp lock ở mức tệp SQLite (nếu có tiến trình khác giữ lock).
3. **Timeout cho chính lệnh SQL (`Statement.setQueryTimeout`):**
   - **KHÔNG TỒN TẠI.** Kết quả tìm kiếm toàn bộ `src/main/java` cho `setQueryTimeout` / `queryTimeout` là **0 kết quả**.
4. **`executeSyncWithTimeout()` có thể vượt quá `timeoutMillis` sau khi lấy được lock không?**
   - **CÓ — XÁC NHẬN TỪ SOURCE (`HIGH` confidence).**
   - Sau khi `connectionLock.tryLock(waitMs)` thành công tại dòng `317`, lời gọi `work.apply(connection)` tại dòng `329` **không có bất kỳ bộ đếm thời gian hay cơ chế ngắt nào**.
   - Cụ thể:
     - `CharacterManager.saveAllBlocking()` (`381-385`) duyệt từng phần tử trong `cache.values()` và gọi `repository.update(conn, snapshot)` riêng lẻ.
     - `ResourceManager.saveAllBlocking()` (`638`) gọi `repository.upsertBatch(conn, records, true)`.
     - Mỗi câu lệnh SQL có thể chờ tới `5000ms` (SQLite `busy_timeout`) hoặc treo theo I/O đĩa của hệ điều hành, khiến thời gian chạy thực tế của `executeSyncWithTimeout` vượt xa `2000ms`.

---

## 3. `shutdownWithFlush()` Ordering & Worker State (`DatabaseManager.java:358-491`)

Trình tự thực thi trong `DatabaseManager.shutdownWithFlush(preCloseFlush, 5000, 2000, 2000)`:

1. **Bước 1 (`364–365`):** `shuttingDown = true; dbExecutor.shutdown();` — từ chối mọi task mới, giữ các task đang chờ trong queue.
2. **Bước 2 (`378–395`):** Chờ `dbExecutor.awaitTermination(5_000ms)`. Nếu chưa xong, ghi log cảnh báo, gọi `dbExecutor.shutdownNow()`, và chờ thêm `awaitTermination(2_000ms)`. Nếu vẫn chưa dừng, đặt `workerTimedOutDuringShutdown = true`.
3. **Bước 3 (`418–431`):** Nếu `preCloseFlush != null && initialized`, chạy `preCloseFlush.getAsBoolean()` (tức `ResourceManager.saveAllBlocking()` tại `AshenRPG.java:144` rồi `CharacterManager.saveAllBlocking()` tại `AshenRPG.java:146`).
   - **Worker executor còn hoạt động trong `preCloseFlush` không?**
     - Executor đã ở trạng thái `shutdown` (không nhận task mới).
     - Trong trường hợp bình thường (`workerTerminatedCleanly == true`), thread `ashen-db-worker` **đã kết thúc**.
     - Trong trường hợp timeout (`workerTimedOutDuringShutdown == true`), thread `ashen-db-worker` **vẫn đang chạy** song song với `preCloseFlush` trên Main Thread!
4. **Bước 4 (`439–440`):** `this.closeRequested = true; this.initialized = false;`.
5. **Bước 5 (`444–478`):** Lấy `connectionLock` (`tryLock()` ngay nếu `workerTimedOutDuringShutdown && isLocked()`, ngược lại `tryLock()` + `tryLock(2_000ms)`), rồi gọi `closeConnectionAndReleaseOwnershipLocked(failures)`. Nếu không lấy được lock, ủy thác deferred close cho worker khi thoát `executeWithConnection` (`546-548`).

---

## 4. Actual Maximum Shutdown Duration — Mathematical Provability

**Kết luận (`HIGH` confidence, Static Verification):** **KHÔNG THỂ CHỨNG MINH GIỚI HẠN TRÊN TUYỆT ĐỐI (UNBOUNDED IN WORST CASE).**

Các khoảng chờ danh nghĩa (nominal wait bounds) chỉ bao gồm:
- `dbExecutor.awaitTermination`: tối đa `5,000ms + 2,000ms = 7,000ms` (không tính thời gian chờ nếu bị `InterruptedException` trước đó).
- `ResourceManager.saveAllBlocking`: lock wait tối đa `2,000ms` (`lockTimeoutMs`).
- `CharacterManager.saveAllBlocking`: lock wait tối đa `2,000ms` (`lockTimeoutMs`).
- `shutdownWithFlush` close lock wait: tối đa `2,000ms`.
- Tổng trần *chờ khóa / chờ drain danh nghĩa*: `13,000ms` (`13s`).

**Các thao tác blocking KHÔNG có cận trên chứng minh được trong source:**
1. **`work.apply(connection)` trong `ResourceManager.saveAllBlocking` & `CharacterManager.saveAllBlocking`:** Không có `setQueryTimeout`; mỗi câu lệnh SQL chịu `PRAGMA busy_timeout = 5000` và độ trễ I/O đĩa / `fsync` của hệ điều hành không có cận trên. Số lượng bản ghi trong `CharacterManager.cache.values()` tỷ lệ thuận tuyến tính `O(N)` theo số player online chưa flush.
2. **`closeConnectionAndReleaseOwnershipLocked()` (`474`):** `Connection.close()`, `FileLock.release()`, `FileChannel.close()` là lời gọi OS I/O đồng bộ không có timeout.
3. **Logging & `ResourceRecoveryLog` fallback (`ResourceManager.java:654`):** Nếu flush lỗi, việc ghi `resource_recovery.log` là File I/O đồng bộ không có timeout.

*(Phân biệt: Cận `13,000ms` cho các bước chờ lock/drain được xác minh tĩnh từ code; hành vi thực tế của SQLite/OS I/O trong `onDisable()` chỉ có thể đo bằng runtime benchmark.)*
