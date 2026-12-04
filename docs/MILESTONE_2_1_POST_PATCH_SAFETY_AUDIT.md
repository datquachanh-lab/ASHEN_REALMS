# MILESTONE 2.1 – POST-PATCH SAFETY AUDIT (D1 + C1)

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.1 – Stat Foundation + Resource Foundation (SQLite Schema v2, Option A)  
**Loại kiểm tra:** READ-ONLY CODE REVIEW (Post Stability Patch D1 + A1 + A2 + B1 + C1)  
**Ngày kiểm tra:** 2026-12-02  
**Phạm vi:** D1 (`DatabaseManager`, `AshenRPG`, `CharacterManager`) & C1 (`ResourceRecoveryLog`, `ResourceManager`)  

---

## A. Kết luận D1 – SQLite Connection & Database Worker khi Plugin Disable nhưng Paper JVM vẫn tiếp tục chạy

### 1. Phân biệt 3 tình huống vòng đời (không tương đương)

| Tình huống | Điều kiện thực tế | Hệ quả đối với `ashen-db-worker`, `Connection` và `PluginClassLoader` |
|---|---|---|
| **1. Plugin disable (Paper JVM vẫn tiếp tục chạy)** | `/reload`, disable/re-enable plugin qua plugin manager, hoặc self-disable. `AshenRPG.onDisable()` trả về nhưng tiến trình JVM vẫn sống lâu dài. | Daemon thread không tự chết. Mọi `Connection` không được `close()`, thread còn sống, hoặc `DriverManager` chưa giải phóng sẽ tồn tại dai dẳng và có thể đụng độ trực tiếp với lần `onEnable()` kế tiếp. |
| **2. Paper server shutdown (`/stop`)** | `AshenRPG.onDisable()` chạy trong chuỗi tắt các plugin trước khi server lưu world và dừng JVM. | Vẫn có khoảng trễ vài giây đến vài chục giây trước khi JVM thoát; trong khoảng này nếu worker còn chạy vẫn có thể ghi SQLite muộn hoặc giữ lock trong lúc plugin khác/shutdown hooks hoạt động. |
| **3. JVM termination** | Tiến trình OS thoát hoàn toàn. | JVM cắt ngang mọi daemon thread (`ashen-db-worker`), OS thu hồi file descriptor (`ashen_realms.db`, `-wal`, `-shm`) và khóa file. Nếu `connection.close()` bị bỏ qua, WAL không được checkpoint sạch và SQLite sẽ phải tự phục hồi từ `-wal` ở lần mở tiếp theo. |

### 2. Kết quả kiểm tra từng hạng mục (truy vết mã nguồn thực tế)

1. **Database worker có còn sống sau shutdown timeout hay không?**
   - **CÓ.** `DatabaseManager.java:114-118` tạo `Executors.newSingleThreadExecutor` với thread daemon tên `ashen-db-worker`.
   - Trong `DatabaseManager.shutdownWithFlush()` (`DatabaseManager.java:304-341`), plugin gọi `dbExecutor.shutdown()`, chờ `workerDrainTimeoutMs` (`5_000 ms`), sau đó gọi `dbExecutor.shutdownNow()` (chỉ gửi `Thread.interrupt()`) và chờ thêm `forceDrainTimeoutMs` (`2_000 ms`).
   - Nếu `ashen-db-worker` đang bị kẹt trong native SQLite/JNI, I/O đĩa treo, hoặc `PRAGMA busy_timeout = 5000` (`DatabaseManager.java:467`) không phản hồi `interrupt()`, thread **`ashen-db-worker` vẫn tiếp tục sống** sau khi `onDisable()` kết thúc.

2. **Worker có thể tiếp tục giữ SQLite `Connection` sau khi `onDisable()` kết thúc hay không?**
   - **CÓ — và `Connection` có nguy cơ không bao giờ được `close()` ngay cả khi worker thoát kẹt về sau.**
   - Tại `DatabaseManager.java:361-383`, khi `workerTimedOutDuringShutdown && connectionLock.isLocked() && !connectionLock.isHeldByCurrentThread()`, Main Thread đặt `initialized = false` (dòng 377) và **bỏ qua hoàn toàn `connection.close()`**, giữ nguyên tham chiếu `this.connection != null` ở trạng thái mở.
   - Trong `executeWithConnection()` (`DatabaseManager.java:442-452`), khối `finally` chỉ gọi `connectionLock.unlock()` mà **không có cơ chế deferred close** nếu plugin đã tắt trong lúc worker chạy.
   - Hệ quả kép: (a) trong lúc còn sống sau `onDisable()`, worker vẫn đang giữ `Connection` mở và có thể hoàn tất ghi SQLite muộn (stale write); (b) sau khi worker xong tác vụ và nhả `connectionLock`, không còn ai gọi `connection.close()`, khiến `Connection` rò rỉ ở trạng thái mở cho tới khi GC/finalizer chạy (không tất định) hoặc JVM tắt.

3. **Connection có thể tiếp tục giữ file lock hoặc tài nguyên SQLite hay không?**
   - **CÓ.** `sqlite-jdbc 3.49.1.0` (`pom.xml:20`) giữ native `sqlite3*` connection handle cùng các file handle tới `ashen_realms.db`, `-wal`, và `-shm` (`PRAGMA journal_mode = WAL`, `DatabaseManager.java:469`).
   - Nếu worker kẹt trong transaction (`ResourceRepository.upsert()` tại dòng 76 hoặc `upsertBatch()` tại dòng 115 bật `setAutoCommit(false)`), nó giữ **WAL write lock** (SQLite WAL chỉ cho phép 1 writer tại một thời điểm), khiến kết nối mới bị `SQLITE_BUSY` sau khi hết `busy_timeout = 5000ms`. Trên Windows, file handle mở cũng khóa thao tác xóa/di chuyển file DB hoặc WAL checkpoint.

4. **Executor có thể giữ `PluginClassLoader` sau khi plugin disable hay không?**
   - **CÓ.** Chừng nào thread `ashen-db-worker` còn sống, bản thân `Thread` đang chạy là GC root giữ trực tiếp stack frame, lambda/task đang thực thi, tham chiếu `DatabaseManager` → `PluginClassLoader` cũ và toàn bộ đồ thị class đã nạp.
   - Ngay cả khi `AshenRPG.onDisable()` chạy xong: dòng 158 chỉ gán `instance = null`, các field `databaseManager`, `characterManager`, `statManager`, `resourceManager`, `guiManager` trên object `AshenRPG` không bị xóa; khi `!resourceFlushSucceeded` (dòng 154-156), `resourceManager.clearAll()` cũng bị bỏ qua để giữ snapshot trong RAM.
   - Ngoài ra, `sqlite-jdbc` được shade vào `AshenRPG.jar` không relocate (`pom.xml:40-52, 100-128`), và `Class.forName("org.sqlite.JDBC")` (`DatabaseManager.java:141`) đăng ký driver thuộc `PluginClassLoader` vào danh sách tĩnh `java.sql.DriverManager` nhưng `onDisable()` không deregister driver đó khi disable.

5. **Nếu Paper JVM vẫn chạy, tài nguyên của plugin cũ được giải phóng bằng cơ chế nào?**
   - **Không có cơ chế giải phóng tất định (deterministic) khi worker timeout.**
   - Nếu worker kẹt vĩnh viễn: thread, native `sqlite3*`, file lock và `PluginClassLoader` bị rò rỉ cho tới khi JVM tắt.
   - Nếu worker thoát kẹt muộn sau `onDisable()`: thread tự kết thúc khi pool rỗng, nhưng `this.connection` không được `close()` tường minh — hoàn toàn phụ thuộc `Cleaner`/GC của JVM.

6. **Có khả năng reload plugin rồi tạo hai `DatabaseManager` cùng truy cập một database hay không?**
   - **CÓ (100% xảy ra nếu `/reload` hoặc disable→enable trong lúc worker cũ chưa thoát).**
   - `AshenRPG.onEnable()` (`AshenRPG.java:74-87`) luôn khởi tạo `new DatabaseManager(dbFile, getLogger())` và gọi `DriverManager.getConnection(jdbcUrl)` (`DatabaseManager.java:148`) mà **không có khóa sở hữu (ownership guard) theo file DB ở cấp JVM hoặc OS**.
   - Nếu instance cũ vẫn còn `ashen-db-worker` chạy dở:
     - Hai `Connection` trỏ vào cùng `ashen_realms.db` hoạt động song song.
     - Worker cũ có thể commit snapshot cũ ghi đè lên thay đổi mới của instance mới (vì `lastCommittedVersionByUuid` chỉ là map trong RAM của từng `ResourceManager`, không chia sẻ qua DB).
     - WAL write lock bị giữ bởi worker cũ có thể làm `initialize()` (chạy migration/PRAGMA) hoặc các lượt lưu mới của instance mới dính `SQLITE_BUSY`.
   - *Ghi nhận phụ:* `CharacterManager.saveAllBlocking()` (`CharacterManager.java:386`) vẫn hardcode `DatabaseManager.DEFAULT_LOCK_TIMEOUT_MS` thay vì `databaseManager.getShutdownLockTimeoutMillis()`.

7. **Có cách nào xử lý worker bị treo mà không block Main Thread và không tạo thêm thao tác database cạnh tranh hay không?**
   - **CÓ**, qua 3 biện pháp phối hợp không chặn Main Thread:
     1. **Deferred close-on-exit** trong `DatabaseManager.executeWithConnection()`: khi shutdown timeout không lấy được lock, đặt cờ `volatile boolean closeRequested = true`; ngay khi worker thoát tác vụ trong khối `finally` (trước `unlock()`), tự động gọi `connection.close()`, đặt `connection = null`, và nhả quyền sở hữu DB.
     2. **Cooperative cancel (bổ trợ):** lưu tham chiếu câu lệnh SQL đang chạy để gọi `Statement.cancel()` (hoặc `sqlite3_interrupt` non-blocking từ ngoài worker) khi `shutdownNow()` kích hoạt, giúp rút ngắn thời gian kẹt của truy vấn SQL dài.
     3. **JVM-wide DB ownership guard:** dùng `FileChannel.tryLock()` trên file `<db>.lock` hoặc cờ `AtomicBoolean` thuần JDK lưu theo canonical path trong `System.getProperties()` (tránh giữ reference tới `PluginClassLoader`). Nếu chủ sở hữu cũ chưa đóng xong `Connection`, `initialize()` của instance mới phải **fail-fast** (`SQLException`) thay vì mở `DatabaseManager` thứ hai cạnh tranh.

**Kết luận riêng D1:** **Chưa an toàn** cho kịch bản plugin disable/reload khi Paper JVM vẫn chạy dưới sự cố worker timeout.

---

## B. Kết luận C1 – `ResourceRecoveryLog` (5 MB cap) & khả năng bảo toàn snapshot

### 1. Phân tích hành vi theo từng tình huống (`ResourceRecoveryLog.java` & `ResourceManager.java`)

1. **Cách kiểm tra giới hạn 5 MB (`ResourceRecoveryLog.java:22, 36, 87`):**
   - Trần mặc định `DEFAULT_MAX_FILE_BYTES = 5L * 1024L * 1024L` (`5,242,880` bytes), tối thiểu `1024L` (dòng 36).
   - Hàm `recordFailure(...)` kiểm tra điều kiện tại dòng 87:
     `if (Files.exists(recoveryFile) && Files.size(recoveryFile) >= maxFileBytes)`
   - Phép kiểm tra chỉ nhìn **kích thước file hiện có trước khi ghi**, **không** tính kích thước byte UTF-8 của dòng `line` sắp append, **không** cắt ngắn trường `reason`, và `Files.writeString(..., CREATE, APPEND)` (dòng 96-102) **không** ép đồng bộ đĩa (`SYNC`/`DSYNC`/`FileChannel.force(true)`).

2. **Hành vi khi file đạt đúng giới hạn (`Files.size(recoveryFile) == maxFileBytes`):**
   - Điều kiện `>=` đạt → bật `sizeCapWarned = true` (dòng 89), ghi cảnh báo SEVERE đúng **1 lần duy nhất** (dòng 90-92), không append file và trả về `false` (dòng 94).
   - Không có cơ chế xoay file (rotation) hay file dự phòng; biến `sizeCapWarned` cũng không bao giờ được reset ngay cả khi quản trị viên xóa/dọn bớt `resource_recovery.log` về sau.

3. **Hành vi khi một record mới vượt quá giới hạn (`size < maxFileBytes` nhưng `size + lineBytes > maxFileBytes`):**
   - Do không cộng độ dài `line.getBytes(UTF_8).length` trước khi ghi, record đó **vẫn được append trọn vẹn**, làm `resource_recovery.log` **vượt quá 5 MB** một lượng bằng tối đa kích thước của 1 record (đặc biệt lớn nếu `reason` dài). Record tiếp theo mới bị chặn.

4. **Hành vi khi append thất bại do `IOException`:**
   - Lỗi được bắt tại `ResourceRecoveryLog.java:104-110`, ghi SEVERE log `"(snapshot still logged above)"` và trả về `false` (không làm lộ ngoại lệ).
   - Nếu `IOException` xảy ra giữa lúc ghi (ví dụ hết dung lượng giữa chừng), file có thể chứa **một dòng bị cắt cụt (partial line)**.
   - Quan trọng nhất: **mọi caller trong `ResourceManager` đều bỏ qua giá trị `boolean` trả về** (`recordFailureForSave` dòng 901, `unloadAndSaveAsync` dòng 558, `exportAllShutdownFailures` dòng 920).

5. **Hành vi khi ổ đĩa hết dung lượng (`ENOSPC` / Disk Full):**
   - Xảy ra chuỗi sự cố đồng thời trên cùng filesystem:
     1. SQLite ghi thất bại (`SQLITE_FULL`) → đẩy tới hết `maxAttempts` hoặc lỗi lúc shutdown.
     2. `logger.severe(...)` (`ResourceRecoveryLog.java:74`) ghi vào `logs/latest.log` của Paper trên **cùng ổ đĩa đang đầy** → server log cũng có thể mất/không ghi được.
     3. `Files.writeString` ném `IOException` → `recordFailure` trả `false`.
     4. `ResourceManager` bỏ qua `false` và đã/đang xóa bản ghi khỏi `pendingRetrySaves`.
   - **Kết quả:** snapshot biến mất khỏi cả SQLite, `resource_recovery.log`, server log và bộ nhớ RAM.

6. **Hành vi khi dead-letter record đã bị loại khỏi `pendingRetrySaves` nhưng chưa được lưu bền vững (LỖ HỔNG NGHIÊM TRỌNG NHẤT):**
   - **Tại `ResourceManager.recordFailureForSave()` (`ResourceManager.java:880-910`):**
     - Bên trong `pendingRetrySaves.compute(save.uuid(), ...)` (dòng 886-890), ngay khi `nextAttempt >= retryPolicy.maxAttempts()`, lambda tạo `deadLettered` và **`return null` — xóa ngay record khỏi `pendingRetrySaves` TRƯỚC KHI gọi `recoveryLog.recordFailure(...)`** ở dòng 901.
     - Ngoài khối `compute`, dòng 900-909 gọi `recoveryLog.recordFailure(...)` và **hoàn toàn bỏ qua kết quả `boolean` trả về** (cũng xóa âm thầm ngay cả khi `recoveryLog == null`).
   - **Tại `ResourceManager.unloadAndSaveAsync()` (`ResourceManager.java:548-572`):**
     - Dòng 556-562 gọi `recoveryLog.recordFailure("LOGOUT_RETRY_EXHAUSTED", ...)` **ngay bên trong lambda `pendingRetrySaves.compute(...)`** (gây disk I/O trong khi đang giữ bin lock của `ConcurrentHashMap`), **bỏ qua giá trị `boolean` trả về**, rồi vẫn `return null` (dòng 561) để xóa khỏi `pendingRetrySaves`.
   - **Hệ quả trực tiếp:**
     - **Đối với người chơi offline:** Snapshot mới nhất bị xóa vĩnh viễn khỏi RAM khi file recovery đầy hoặc lỗi `IOException`. Nếu người chơi đăng nhập lại **ngay trước khi server restart**, `loadOrInitializeAsync()` (`ResourceManager.java:212`) kiểm tra `pendingRetrySaves.get(uuid)` thấy `null`, nên đọc lại **bản cũ trong SQLite** → **rollback tài nguyên âm thầm**. Khi server shutdown, `saveAllBlocking()` cũng không còn bản ghi đó để thử ghi lại hay xuất `SHUTDOWN_FAILURE`.
     - **Đối với người chơi online (lỗi khuếch đại vòng lặp):** Khi `recordFailureForSave` xóa `pendingRetrySaves` ở lần thứ 10, `ManagedEntry` trong `activeEntries` vẫn có `isDirty() == true` (`mutationVersion > persistedVersion`). Ở ngay lần `flushDirtyAsync()` kế tiếp, `collectDirtySaves(false)` (`ResourceManager.java:766-778`) thấy `pendingRetrySaves.get(uuid) == null` nên lập tức đưa người chơi đó vào batch lại với `attemptCount = 1` → tạo ra **vòng lặp vô hạn retry 10 lần → dead-letter → reset về 1**, đốt sạch trần 5 MB của `resource_recovery.log` nhanh hơn rất nhiều nếu DB lỗi kéo dài!
   - **Tại `exportAllShutdownFailures()` (`ResourceManager.java:913-932`):** cũng bỏ qua `boolean` trả về; nếu recovery log đầy/lỗi lúc shutdown, các snapshot chỉ còn trong RAM sẽ mất ngay khi JVM thoát.

7. **Có thể phục hồi snapshot sau restart hay không? Đánh giá server log (`logger.severe`):**
   - **Phục hồi tự động sau restart:** **KHÔNG.** Hiện tại không có bất kỳ cơ chế nào đọc lại `resource_recovery.log` để tự động đồng bộ vào SQLite khi khởi động; việc phục hồi hoàn toàn là thủ công và chỉ khả thi nếu file recovery được ghi thành công.
   - **Server log (`logger.severe`) có đủ để bảo toàn & phục hồi snapshot không?** **KHÔNG.** Việc gọi `logger.severe(...)` **không đồng nghĩa** dữ liệu đã được bảo toàn vì 4 lý do:
     1. **Cùng miền lỗi đĩa (shared failure domain):** `logs/latest.log` nằm cùng ổ đĩa/thư mục plugin; khi đĩa đầy (`ENOSPC`) hoặc read-only, server log cũng mất.
     2. **Không có bảo đảm bền vững (durability contract):** `java.util.logging.Logger` / Log4j2 dùng buffering/async appender, trả `void`, không `fsync`, không báo lỗi lại cho caller nếu ghi đĩa thất bại.
     3. **Log rotation / nén / xóa log cũ:** `latest.log` bị xoay theo ngày hoặc kích thước, rất dễ bị xóa hoặc ghi đè trước khi admin phát hiện.
     4. **Không có cấu trúc phục hồi tin cậy:** Dữ liệu bị trộn lẫn trong log vận hành chung, không có checksum hay transaction marker, không chống được cắt cụt khi crash.

**Kết luận riêng C1:** **Chưa an toàn.** Hệ thống chủ động xóa bản ghi khỏi `pendingRetrySaves` ngay cả khi ghi `resource_recovery.log` thất bại (đạt trần 5 MB, `IOException`, đầy đĩa), dẫn đến mất dữ liệu âm thầm và rollback tài nguyên khi người chơi kết nối lại.

---

## C. Các tình huống chưa an toàn

| ID | Mức độ | Tình huống lỗi cụ thể | Cơ chế dẫn đến mất dữ liệu / không an toàn |
|---|---|---|---|
| **C1-1** | **HIGH** | Dead-letter eviction xảy ra khi `recoveryLog` đạt trần 5 MB, gặp `IOException`, hết đĩa (`ENOSPC`), hoặc `recoveryLog == null` | `recordFailureForSave` (`889, 901`) và `unloadAndSaveAsync` (`558-561`) xóa khỏi `pendingRetrySaves` bất chấp `recordFailure()` trả `false` → mất dữ liệu vĩnh viễn và **rollback về SQLite cũ** ngay khi player reconnect. |
| **D1-1** | **HIGH** | Reload plugin (Paper JVM vẫn chạy) trong lúc `ashen-db-worker` cũ chưa dừng hẳn | `AshenRPG.onEnable()` mở `DatabaseManager` + `Connection` thứ hai trỏ cùng `ashen_realms.db` vì không có ownership guard → **stale write overwrite** từ worker cũ hoặc `SQLITE_BUSY` ở instance mới. |
| **D1-2** | **HIGH** | `ashen-db-worker` timeout lúc `onDisable()` rồi thoát kẹt sau đó (Paper JVM vẫn chạy) | `shutdownWithFlush()` bỏ qua `close()` (`361-382`) và `executeWithConnection()` không có deferred close (`442-452`) → **`Connection` rò rỉ ở trạng thái mở vĩnh viễn**, giữ file handle/WAL & `PluginClassLoader`. |
| **C1-2** | **MEDIUM** | Player đang **online** gặp lỗi SQLite kéo dài đến lần thứ 10 | `recordFailureForSave` xóa `pendingRetrySaves`, nhưng `activeEntries` vẫn `isDirty()`; `collectDirtySaves` (`766-778`) tự động reset chu kỳ về `attemptCount = 1` và lặp vô hạn → spam server log & đốt đầy trần 5 MB. |
| **C1-3** | **MEDIUM** | `unloadAndSaveAsync` ghi recovery file khi đĩa chậm/treo | Dòng `558` gọi `recoveryLog.recordFailure(...)` ngay bên trong `pendingRetrySaves.compute(...)` → **giữ lock bucket của `ConcurrentHashMap` suốt thời gian disk I/O**, có thể làm nghẽn thread gọi quit/join khác cho cùng hash bucket. |
| **C1-4** | **MEDIUM** | Ghi recovery gần/tại trần 5 MB hoặc `ENOSPC` giữa chừng | Dòng `87` không cộng kích thước dòng sắp ghi nên có thể vượt trần 5 MB; không có `FileChannel.force(true)` và không có rotation tối thiểu; `sizeCapWarned` (`89`) không reset khi file được dọn. |
| **D1-3** | **LOW** | Reload nhiều lần + `CharacterManager` timeout cố định | `DriverManager` giữ `org.sqlite.JDBC` thuộc `PluginClassLoader` cũ; `CharacterManager.saveAllBlocking()` (`386`) dùng `DEFAULT_LOCK_TIMEOUT_MS` cố định thay vì `getShutdownLockTimeoutMillis()`. |

---

## D. Đề xuất sửa chữa tối thiểu (ngoài phạm vi nhiệm vụ hiện tại — chưa thực hiện)

### 1. Sửa tối thiểu cho D1
1. **Deferred close-on-exit trong `DatabaseManager`:**
   - Thêm cờ `volatile boolean closeRequested`. Khi `shutdownWithFlush()` không lấy được `connectionLock` để đóng, đặt `closeRequested = true`.
   - Trong `finally` của `executeWithConnection()` (trước khi `connectionLock.unlock()`), kiểm tra `if (closeRequested && connection != null)` → đóng `connection`, gán `connection = null`, và giải phóng quyền sở hữu DB.
2. **Cooperative cancel (tùy chọn bổ trợ):**
   - Khi `shutdownNow()` kích hoạt, hỗ trợ hủy câu truy vấn dài bằng `Statement.cancel()` (lưu `volatile Statement activeStatement` khi đang thực thi nếu cần) để worker thoát khỏi JNI nhanh hơn mà không block Main Thread.
3. **JVM-wide DB ownership guard:**
   - Dùng cơ chế thuần JDK (ví dụ `ConcurrentHashMap`/`AtomicBoolean` trên `System.getProperties()` theo canonical path của `databaseFile`, kết hợp `FileChannel.tryLock()` trên file `<db>.lock` — tuyệt đối không lưu class của plugin).
   - `initialize()` từ chối mở kết nối thứ hai (ném `SQLException` rõ ràng) nếu chủ sở hữu trước chưa đóng `Connection`; chỉ nhả guard sau khi `connection.close()` hoàn tất (kể cả qua deferred close).
4. **Dọn tham chiếu khi disable sạch:**
   - `CharacterManager.saveAllBlocking()` dùng `databaseManager.getShutdownLockTimeoutMillis()`.
   - `AshenRPG.onDisable()` xóa tham chiếu các manager khi `shutdownResult.isClean()` và gỡ đăng ký driver SQLite nếu phù hợp với cách nạp driver nội bộ.

### 2. Sửa tối thiểu cho C1
1. **Durability-before-eviction trong `ResourceManager` & `ResourceRecoveryLog`:**
   - `ResourceRecoveryLog.recordFailure(...)` kiểm tra `currentSize + lineBytes.length > maxFileBytes` (và cắt gọn `reason` tối đa ~512 ký tự), ghi qua `FileChannel` với `force(true)` (đảm bảo dữ liệu thực sự xuống đĩa hoặc thất bại tường minh) và chỉ trả `true` khi ghi trọn vẹn.
   - **Chỉ evict khỏi `pendingRetrySaves` khi `recordFailure(...)` trả về `true`.** Nếu `recordFailure(...)` trả `false` (đầy trần 5 MB, `IOException`, hoặc `recoveryLog == null`), giữ lại bản ghi trong `pendingRetrySaves` ở trạng thái exhausted/paused backoff dài (tối đa theo `maxDelayMillis`, kèm giới hạn kích thước map an toàn) để ngăn rollback khi player reconnect và còn cơ hội thử lưu lại nếu DB/đĩa phục hồi.
2. **Đưa disk I/O ra khỏi `ConcurrentHashMap.compute()`:**
   - Trong `unloadAndSaveAsync()` (`ResourceManager.java:548-572`), tính toán bản ghi cần export trong `compute` nhưng thực hiện `recoveryLog.recordFailure(...)` **bên ngoài** lambda; chỉ xóa key bằng `computeIfPresent` nếu `recordFailure` trả `true` và version chưa bị snapshot mới hơn thay thế.
3. **Chặn vòng lặp vô hạn cho người chơi online:**
   - Theo dõi `lastDeadLetteredVersion` trên `ManagedEntry` để `collectDirtySaves()` không reset `attemptCount = 1` và lặp vô hạn cho cùng một `version` đã từng vượt ngưỡng retry (chỉ kích hoạt lại nếu có mutation mới làm tăng `version`).
4. **Reset cảnh báo trần log khi admin dọn file:**
   - Chỉ coi là đang chạm trần khi `currentSize + lineBytes.length > maxFileBytes`; nếu kích thước đã giảm xuống dưới ngưỡng thì reset `sizeCapWarned = false` (hoặc hỗ trợ rotation 1 file `.1` nằm trong tổng ngân sách 5 MB).

---

## E. Danh sách file cần thay đổi (nếu chủ dự án phê duyệt sửa)

1. `src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java`
2. `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java`
3. `src/main/java/com/ashenrealms/rpg/resources/ResourceRecoveryLog.java`
4. `src/main/java/com/ashenrealms/rpg/resources/ResourceManager.java`
5. `src/test/java/com/ashenrealms/rpg/ResourcePersistenceStabilityTest.java` *(hoặc tách thành `ResourcePostPatchSafetyTest.java`)*

*(Không có file nào trong danh sách trên bị sửa trong đợt kiểm tra này.)*

---

## F. Test cần bổ sung (deterministic, không dùng `Thread.sleep`)

### Nhóm D1 (4 test)
1. `d1WorkerUnblockingAfterTimeoutClosesConnectionDeferred` — Worker kẹt qua ngưỡng shutdown rồi được giải phóng sau khi `shutdownWithFlush` trả về → xác minh `Connection.isClosed() == true` và DB ownership guard được nhả.
2. `d1SecondDatabaseManagerRejectedWhileOldWorkerStillHoldsDb` — Mô phỏng plugin reload khi instance cũ timeout và worker cũ vẫn sống → `DatabaseManager` thứ hai gọi `initialize()` phải fail-fast với `SQLException`, không tạo kết nối song song.
3. `d1SecondDatabaseManagerAllowedAfterOldWorkerDeferredCloseCompletes` — Sau khi worker cũ hoàn tất deferred close → instance mới khởi tạo thành công.
4. `d1CharacterManagerShutdownHonorsShutdownLockTimeout` — Xác minh `CharacterManager.saveAllBlocking()` dùng `databaseManager.getShutdownLockTimeoutMillis()`.

### Nhóm C1 (6 test)
1. `c1RecoveryLogRejectsRecordThatWouldExceedMaxBytes` — File ở `maxFileBytes - 10`, record mới (~200 bytes) bị từ chối sạch; dung lượng file không vượt quá `maxFileBytes`.
2. `c1RecoveryLogExactCapDoesNotEvictPendingRetryRecord` — Recovery log chạm trần trả `false` → `pendingRetrySaves` vẫn giữ snapshot, và nếu player reconnect sẽ phục hồi snapshot mới nhất thay vì rollback về SQLite cũ.
3. `c1RecoveryLogIoExceptionPreservesPendingRetryUntilRecovery` — Recovery file gặp `IOException` (ví dụ path là thư mục) → snapshot vẫn được bảo toàn để lưu lại khi DB hoặc recovery file phục hồi.
4. `c1UnloadRetryExhaustedDoesNotPerformFileIoInsideMapCompute` — `unloadAndSaveAsync` chạm `maxAttempts` khi recovery log lỗi (`false`) vẫn giữ `pendingRetrySaves` và không gọi I/O trong lock của map.
5. `c1OnlinePlayerExhaustedVersionDoesNotLoopDeadLetterInfinitely` — Player online gặp lỗi DB liên tiếp → cùng một `version` không lặp vô hạn chu kỳ 10 lần và không tạo nhiều dòng trùng trong `resource_recovery.log`.
6. `c1RecoveryLogResetsCapWarningAfterFileCleared` — Sau khi file bị cắt ngắn/dọn về dưới trần, lần ghi tiếp theo thành công trở lại và reset cờ cảnh báo.

---

## G. Kết luận cuối cùng

### **NOT SAFE**

Đối với hai tình huống lỗi trọng tâm của đợt kiểm tra bổ sung này, hệ thống **chưa đủ điều kiện an toàn (`NOT SAFE`)**:

1. **Về C1:** Việc xóa dead-letter record khỏi `pendingRetrySaves` **trước/bất chấp** kết quả ghi `resource_recovery.log` (kết hợp với vòng lặp retry vô hạn cho player online, không `fsync`, và giả định server log thay thế được file recovery) tạo ra nguy cơ **mất dữ liệu âm thầm và rollback tài nguyên** khi recovery log đầy 5 MB, gặp `IOException`, hoặc đầy ổ đĩa.
2. **Về D1:** Khi Paper JVM vẫn tiếp tục chạy sau plugin disable/reload và `ashen-db-worker` bị timeout, `Connection` cũ không có cơ chế deferred close sau khi thoát kẹt, `PluginClassLoader` tiếp tục bị giữ, và **hai `DatabaseManager` có thể mở đồng thời trên cùng `ashen_realms.db`**.

*(Ghi chú ngữ cảnh: 77/77 unit/integration tests cho luồng thông thường và các fault test trước đó vẫn giữ nguyên trạng thái PASS, và chưa có chỉnh sửa hay deploy nào lên Paper live từ đợt kiểm tra này.)*
