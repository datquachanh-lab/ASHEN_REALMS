# EXECUTE SYNC & SYNCHRONOUS DB CALLSITE AUDIT (`EXECUTE_SYNC_CALLSITE_AUDIT.md`)

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Giai đoạn:** Source Audit Phase 1 — **TASK B**  
**Chế độ:** `AUDIT ONLY — NO IMPLEMENTATION`  
**Ngày kiểm toán:** 2026-12-02  

---

## 1. Scope & Files Inspected

- **Phạm vi:** Tìm kiếm và kiểm toán toàn bộ định nghĩa cùng mọi callsites của `executeSync()`, `executeSyncWithTimeout()`, `executeWithConnection()`, `getAppliedSchemaVersion()`, `initialize()`, `shutdownWithFlush()` và các API DB đồng bộ khác trong `src/main/java`.
- **Tệp đã đọc trực tiếp:**
  - `src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java` (lines `40–100, 140–565, 810–824`)
  - `src/main/java/com/ashenrealms/rpg/AshenRPG.java` (lines `1–216`)
  - `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java` (lines `357–400`)
  - `src/main/java/com/ashenrealms/rpg/resources/ResourceManager.java` (lines `607–657`)

---

## 2. Inventory: Synchronous Database Definitions & Production Callsites

### 2.1. Định nghĩa trong `DatabaseManager.java`
1. `public <T> T executeSync(SqlFunction<Connection, T> work)` (`296–299`) -> gọi `executeWithConnection(work)` (`536–573`, dùng `connectionLock.lock()` **không có timeout**).
2. `public <T> T executeSyncWithTimeout(SqlFunction<Connection, T> work, long timeoutMillis)` (`306–333`) -> dùng `connectionLock.tryLock(waitMs, TimeUnit.MILLISECONDS)`, ném `SQLException` nếu timeout hoặc nếu `workerTimedOutDuringShutdown && connectionLock.isLocked() && !connectionLock.isHeldByCurrentThread()`.
3. `public void initialize()` (`162–243`) -> `connectionLock.lock()` (không timeout), mở kết nối, chạy PRAGMA & migrations.
4. `public int getAppliedSchemaVersion()` (`341–343`) -> gọi `executeWithConnection(migrationRunner::getCurrentVersion)`.
5. `public ShutdownResult shutdownWithFlush(...)` (`349–491`) -> chờ `dbExecutor.awaitTermination(5000ms)` + `forceDrain(2000ms)`, chạy `preCloseFlush`, rồi đóng kết nối (`lockMs = 2000ms`).

### 2.2. Bảng Callsites trong `src/main/java`

| # | API Called | File & Line | Containing Method | Caller Chain | Bukkit Main Thread? | Blocking DB I/O? | Timeout & Behavior | Deadlock Risk | Classification |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `executeSync()` | *(0 callsites trong `src/main/java`)* | — | Chỉ có trong `src/test/java` | N/A | Có nếu gọi | Không timeout (`connectionLock.lock()`) | Có nếu gọi từ Main Thread khi worker giữ lock | `POTENTIALLY BLOCKING` *(Dormant public API)* |
| 2 | `executeSyncWithTimeout()` | `CharacterManager.java:379` | `saveAllBlocking()` | `AshenRPG.onDisable():146` -> `shutdownWithFlush()` | **Có** (lúc tắt server) | **Có** (`repository.update` vòng lặp `cache.values()`) | `lockTimeoutMs` (`2000ms`) cho lock; ném `SQLException`, trả `false` nếu timeout/lỗi. I/O SQLite dùng `busy_timeout=5000ms` | Thấp (chạy sau `dbExecutor` drain; fail-closed nếu worker stuck) | `POTENTIALLY BLOCKING` *(Bounded shutdown flush)* |
| 3 | `executeSyncWithTimeout()` | `ResourceManager.java:632` | `saveAllBlocking(long)` | `AshenRPG.onDisable():144` -> `shutdownWithFlush()` | **Có** (lúc tắt server) | **Có** (`repository.upsertBatch`) | `lockTimeoutMs` (`2000ms`) cho lock; lỗi -> `exportAllShutdownFailures` vào `resource_recovery.log` | Thấp (fail-closed nếu worker stuck) | `POTENTIALLY BLOCKING` *(Bounded shutdown flush)* |
| 4 | `initialize()` | `AshenRPG.java:79` | `onEnable()` | Paper Plugin Loader -> `onEnable()` | **Có** (lúc khởi động) | **Có** (mở file, OS FileLock, PRAGMA, migrations) | Không timeout cho `connectionLock.lock()`; SQLite `busy_timeout=5000ms`. Lỗi -> `disablePlugin(this)` | Rất thấp (chưa có worker tasks lúc init) | `POTENTIALLY BLOCKING` *(Startup only)* |
| 5 | `getAppliedSchemaVersion()` | `AshenRPG.java:80` | `onEnable()` | Paper Plugin Loader -> `onEnable()` | **Có** (lúc khởi động) | **Có** (`SELECT` `schema_migrations`) | Không timeout cho `connectionLock.lock()` | Rất thấp | `POTENTIALLY BLOCKING` *(Startup only)* |
| 6 | `shutdownWithFlush()` | `AshenRPG.java:143` | `onDisable()` | Paper Plugin Unloader -> `onDisable()` | **Có** (lúc tắt server) | **Có** (drain + flush + close) | Bounded: `5000ms` drain + `2000ms` force + `2000ms` lock | Thấp (đã có `workerTimedOutDuringShutdown` guard) | `POTENTIALLY BLOCKING` *(Bounded shutdown)* |

---

## 3. Findings

### Finding `SYNC-01`: `DatabaseManager.executeSync()` là Public API Không Timeout (Rủi ro Tiềm ẩn M2.2)
- **Severity:** `MEDIUM`
- **Status:** `VERIFIED`
- **File path:** `src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java`
- **Exact line range:** `287–299, 536–543`
- **Relevant source excerpt:**
  ```java
  public <T> T executeSync(SqlFunction<Connection, T> work) throws SQLException {
      Objects.requireNonNull(work, "work must not be null");
      return executeWithConnection(work);
  }
  ```
- **Technical explanation (Source-confirmed fact):** Javadoc ghi *"Intended only for plugin shutdown flushing and test verification"*, nhưng phương thức mang visibility `public` và dùng `connectionLock.lock()` vô thời hạn. Hiện tại **không có callsite nào trong `src/main/java`** (chỉ có trong `src/test/java`).
- **Impact:** Hiện tại an toàn (`0` active main-thread blocking bugs), nhưng ở M2.2 nếu developer gọi nhầm `executeSync()` từ listener combat/skill trên Main Thread khi `ashen-db-worker` đang bận, Main Thread sẽ bị block hoặc treo theo watchdog của Paper.
- **Recommendation:** Thu hẹp quyền truy cập (package-private hoặc đổi tên `executeSyncForTest`) hoặc chặn gọi trên Main Thread bằng cảnh báo/assert, đồng thời bắt buộc mọi tác vụ runtime đi qua `supplyAsync`/`runAsync`.
- **Confidence level:** `HIGH`.

### Finding `SYNC-02`: Không Có Callsite DB Đồng bộ Trong Gameplay / Command Runtime
- **Severity:** `INFO`
- **Status:** `VERIFIED`
- **Technical explanation:** Toàn bộ thao tác runtime trong `AshenCommand`, `PlayerConnectionListener`, `GuiManager`, `CharacterManager` (trừ `saveAllBlocking`), và `ResourceManager` (trừ `saveAllBlocking`) đều đi qua `supplyAsync` / `runAsync` trên `ashen-db-worker`. Hai callsite `executeSyncWithTimeout` duy nhất chỉ chạy trong `AshenRPG.onDisable()` với timeout khóa `2000ms`.
- **Confidence level:** `HIGH`.

---

## 4. Risk Assessment & Missing Evidence

- **Đánh giá rủi ro:** `LOW` cho baseline M2.1 hiện tại (`0` `CONFIRMED MAIN-THREAD BLOCKING` trong runtime gameplay). `MEDIUM` về mặt kiến trúc cho M2.2 nếu `executeSync()` tiếp tục để `public`.
- **Missing Evidence:** Thời gian thực tế của `repository.upsertBatch` / `repository.update` khi có hàng trăm player online trong `onDisable()` chưa được đo thực nghiệm trong đợt audit tĩnh này (chỉ thấy khóa `connectionLock` bị giới hạn `2000ms`, còn thời gian I/O SQLite bên trong `work.apply(connection)` phụ thuộc đĩa & `busy_timeout=5000ms`).

## 5. Questions Requiring Owner Decisions

1. Owner có đồng ý hạn chế/gắn annotation cảnh báo cho `DatabaseManager.executeSync()` trước khi mở code M2.2 để tránh dev gọi nhầm trên Bukkit Main Thread không?
