# MILESTONE 1 – FINAL AUDIT REPORT

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Plugin lõi:** `AshenRPG` (`1.0.0-SNAPSHOT`)  
**Workspace:** `C:\Users\Admin\Desktop\ASHEN_REALMS`  
**Ngày kiểm tra:** 2026-12-01  

---

## 1. Tình trạng ban đầu

- Đã hoàn thành khung Maven (`pom.xml`), Java 21 (`Eclipse Temurin JDK 21.0.13.1`), Apache Maven `3.10.2`, Paper API `1.21.4-R0.1-SNAPSHOT` (`provided`), SQLite JDBC `3.49.1.0` (`shaded`), và JUnit 5 (`5.11.4`).
- Tài liệu gốc `MASTER_BLUEPRINT.md` (27,974 bytes) nguyên vẹn.
- Thư mục `server/` và `plugins/` đều trống; chưa có `paper-1.21.4.jar` để chạy kiểm thử thực tế trên server Paper.
- Trước audit có 22 file nguồn chính, 5 file test (`14/14` unit/integration tests pass), chưa có kiểm tra chuyên sâu cho concurrency khi disconnect, shutdown ordering, click-type exploit GUI, migration rollback và xác nhận xóa nhân vật.

---

## 2. Các file đã kiểm tra

- Tài liệu thiết kế & kế hoạch:
  - `MASTER_BLUEPRINT.md`
  - `docs/DEVELOPMENT_ROADMAP.md`
  - `docs/MILESTONE_1_TESTING.md`
  - `pom.xml`, `src/main/resources/plugin.yml`, `src/main/resources/config.yml`
- Toàn bộ mã nguồn Milestone 1 (22 file):
  - `AshenRPG.java`
  - `database/`: `DatabaseManager.java`, `CharacterRepository.java`, `MigrationRunner.java`, `V1InitialSchemaMigration.java`, `DatabaseMigration.java`
  - `character/`: `CharacterData.java`, `CharacterManager.java`, `BasicStats.java`, `ProgressionRuleConfig.java`, `SelectionResult.java`
  - `race/`: `Race.java`
  - `classes/`: `PlayerClass.java`
  - `gui/`: `AshenGuiHolder.java`, `RaceSelectionGui.java`, `ClassSelectionGui.java`, `GuiManager.java`
  - `listeners/`: `GuiListener.java`, `PlayerConnectionListener.java`
  - `commands/`: `AshenCommand.java`
  - `utils/`: `ItemBuilder.java`, `MessageUtils.java`

---

## 3. Các lỗi phát hiện

1. **Thứ tự shutdown & nguy cơ mất dữ liệu đang chờ ghi (`AshenRPG.onDisable()`, `DatabaseManager`)**:
   - `AshenRPG.onDisable()` gọi `characterManager.saveAllBlocking()` *trước* `databaseManager.shutdown()`, và hủy Bukkit scheduler *sau* khi đóng DB. Nếu có tác vụ `selectRace`/`selectClass`/`unloadPlayer` đang nằm trên hàng đợi `ashen-db-worker`, có nguy cơ ghi đè hoặc mất dữ liệu.
   - `DatabaseManager.initialize()` không đóng `Connection` vừa mở nếu `configurePragmas()` hoặc `MigrationRunner` ném `SQLException`.
   - `DatabaseManager.supplyAsync()` có thể ném `RejectedExecutionException` không bắt nếu gọi trong lúc đang tắt plugin.

2. **Race condition khi người chơi thoát giữa chừng tác vụ bất đồng bộ (`CharacterManager`)**:
   - `unloadPlayer(uuid)` xóa cache trên Main Thread rồi đưa `repository.update()` vào `dbExecutor`. Khi test thực tế với `disconnectMidAsyncWriteAndShutdownFlushDoNotLoseData`, phát hiện nếu `selectClass` chạy khi `onlineSessions` vừa bị xóa trước đó, `selectClass` cập nhật SQLite thành `RANGER` nhưng không cập nhật object cũ còn nằm trong `cache`, dẫn đến `unloadPlayer` ngay sau đó ghi đè `player_class` về `NULL` trong SQLite!
   - Thiếu theo dõi `loadingPlayers` nên các lệnh `/ashen profile|race|class` chạy ngay khi vừa vào server chưa phân biệt được đang tải với chưa có nhân vật.

3. **Callback Main Thread không kiểm tra `plugin.isEnabled()` (`GuiManager`, `PlayerConnectionListener`, `AshenCommand`)**:
   - Các callback async gọi `getScheduler().runTask(plugin, ...)` mà không kiểm tra `plugin.isEnabled()`, dễ gây `IllegalPluginAccessException` khi server tắt giữa chừng.
   - Các lệnh async trong `AshenCommand` (`info`, `tutorial`, `setrace`, `setclass`, `setlevel`, `reset`) thiếu xử lý lỗi `.whenComplete(...)`.

4. **Lỗ hổng bảo mật GUI & kiểm tra phía server (`GuiListener`, `GuiManager`, `RaceSelectionGui`, `ClassSelectionGui`)**:
   - `GuiListener` dùng `ignoreCancelled = true` và không giới hạn `ClickType` (chưa chặn rõ ràng `SHIFT_LEFT`, `SHIFT_RIGHT`, `DOUBLE_CLICK`, `NUMBER_KEY`, `SWAP_OFFHAND`, `DROP`, `CONTROL_DROP`).
   - `GuiManager` chỉ đọc `PersistentDataContainer` trên item mà chưa đối chiếu chéo với slot hợp lệ phía server (`getRaceForSlot` / `getClassForSlot`) và trạng thái GUI đang mở (`openGuis`).

5. **Ràng buộc & an toàn lệnh quản trị (`AshenCommand`, `CharacterManager`, `CharacterRepository`)**:
   - `/ashen admin reset <player>` xóa ngay lập tức mà không có bước xác nhận `confirm`.
   - `/ashen admin setclass` chưa kiểm tra nhân vật đã có `Race` hay chưa.
   - `/ashen admin openrace` / `openclass` dùng `adminOverride = true`, cho phép bỏ qua quy tắc progression / trùng lựa chọn.
   - `/ashen admin setlevel` chưa giới hạn cận trên hợp lý.
   - `CharacterRepository.updateTutorialCompleted` ghi đè `player_floors.completed_quests` thay vì bảo toàn các quest ID khác.

---

## 4. Các lỗi đã sửa

1. **Database & Shutdown**:
   - Thêm `DatabaseManager.shutdownWithFlush(Runnable preCloseFlush)`: khóa nhận tác vụ mới (`shuttingDown = true`), chờ `ashen-db-worker` xử lý hết hàng đợi (tối đa 5 giây), chạy `preCloseFlush` khi connection còn mở, rồi mới đóng kết nối SQLite.
   - `AshenRPG.onDisable()` hủy Bukkit tasks trước, sau đó gọi `databaseManager.shutdownWithFlush(characterManager::saveAllBlocking)`.
   - `DatabaseManager.initialize()` đóng kết nối an toàn nếu PRAGMA hoặc migration lỗi; `supplyAsync` trả `CompletableFuture.failedFuture(...)` nếu đang shutdown.
   - `CharacterRepository.updateTutorialCompleted` đọc và bảo toàn mảng `completed_quests` hiện có trong `player_floors`.
2. **Async Session & Race Condition**:
   - Bổ sung `onlineSessions` và `loadingPlayers` trong `CharacterManager`.
   - `unloadPlayer(uuid)` chỉ đánh dấu offline trên caller thread và thực thi việc xóa cache + flush trong `dbExecutor` theo đúng thứ tự FIFO sau mọi `selectRace`/`selectClass` đã xếp hàng.
   - `selectRace`, `selectClass`, `adminSetRace`, `adminSetClass`, `adminSetLevel` cập nhật lại entry đang có trong `cache` (`onlineSessions.contains(uuid) || cache.containsKey(uuid)`) để `unloadPlayer` không bao giờ ghi đè snapshot cũ lên DB.
3. **GUI Security & Main Thread Safety**:
   - Thêm `RaceSelectionGui.getRaceForSlot(int)` và `ClassSelectionGui.getClassForSlot(int)`.
   - `GuiListener` dùng `ignoreCancelled = false`, hủy mọi click/drag trên `AshenGuiHolder`, và chỉ cho phép `ClickType.LEFT` / `ClickType.RIGHT` qua `isAllowedSelectionClick(ClickType)`.
   - `GuiManager` theo dõi `openGuis`, đối chiếu slot server-side + PDC tag + holder + điều kiện progression, bỏ `adminOverride` bypass, và kiểm tra `plugin.isEnabled()` trước khi `runTask`.
4. **Commands & Admin Safety**:
   - `/ashen admin reset <player>` yêu cầu bước xác nhận `/ashen admin reset <player> confirm` trong vòng 30 giây.
   - `adminSetClass` bắt buộc nhân vật đã tồn tại và đã có `Race`.
   - Giới hạn `/ashen admin setlevel` trong khoảng `1..1000`.
   - Bổ sung xử lý lỗi `.whenComplete(...)` cho toàn bộ lệnh async và kiểm tra `isLoading(uuid)` cho `/ashen profile|race|class`.

---

## 5. Những file đã thay đổi

- Mã nguồn chính:
  - `src/main/java/com/ashenrealms/rpg/AshenRPG.java`
  - `src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java`
  - `src/main/java/com/ashenrealms/rpg/database/CharacterRepository.java`
  - `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java`
  - `src/main/java/com/ashenrealms/rpg/gui/RaceSelectionGui.java`
  - `src/main/java/com/ashenrealms/rpg/gui/ClassSelectionGui.java`
  - `src/main/java/com/ashenrealms/rpg/gui/GuiManager.java`
  - `src/main/java/com/ashenrealms/rpg/listeners/GuiListener.java`
  - `src/main/java/com/ashenrealms/rpg/listeners/PlayerConnectionListener.java`
  - `src/main/java/com/ashenrealms/rpg/commands/AshenCommand.java`
- Test & tài liệu:
  - `src/test/java/com/ashenrealms/rpg/DatabaseAndRepositoryTest.java` (mở rộng)
  - `src/test/java/com/ashenrealms/rpg/CharacterManagerProgressionTest.java` (mở rộng)
  - `src/test/java/com/ashenrealms/rpg/AshenCommandTest.java` (mở rộng)
  - `src/test/java/com/ashenrealms/rpg/GuiSecurityTest.java` (tạo mới)
  - `docs/MILESTONE_1_TESTING.md` (cập nhật 16 test cases & nguồn tải Paper)
  - `docs/MILESTONE_1_FINAL_AUDIT.md` (tài liệu này)

*(Không sửa đổi `MASTER_BLUEPRINT.md`, `pom.xml`, `plugin.yml`, `config.yml`, và không tự ý copy file vào `plugins/` hay `server/`.)*

---

## 6. Kết quả kiểm thử Database

- **Trạng thái:** **PASS** (qua SQLite thật trên `@TempDir` trong `DatabaseAndRepositoryTest` và `CharacterManagerProgressionTest`).
- Đã kiểm chứng:
  - Khởi tạo bảng `schema_migrations`, `players`, `player_floors`, `item_instances`, `auction_listings`; chạy lại idempotent không ghi đè dữ liệu.
  - Rollback transaction khi migration v2 giả lập thất bại (không để sót bảng dở dang và tự đóng kết nối lỗi).
  - Khóa chính `uuid` chặn chèn trùng nhân vật.
  - `updateTutorialCompleted` giữ nguyên quest khác trong `player_floors.completed_quests`.
  - Đóng/mở lại file `.db` giữ nguyên Race, Class, Level, Tutorial.
  - Đường dẫn DB lỗi (trỏ vào thư mục) ném `SQLException` sạch sẽ, không rò rỉ connection.

---

## 7. Kết quả kiểm thử Async / Thread Safety

- **Trạng thái:** **PASS** ở tầng `DatabaseManager` & `CharacterManager`; **NOT TESTED** ở vòng đời Bukkit scheduler thật.
- Đã kiểm chứng tự động:
  - Toàn bộ tác vụ DB chạy trên thread `ashen-db-worker`, không chạy trên thread gọi.
  - 2 người chơi tạo nhân vật đồng thời (`TEST 13`): cả 2 thành công, đúng 2 dòng UUID riêng biệt.
  - 10 lần gọi `selectRace` liên tiếp đồng thời cho cùng UUID (`TEST 14`): chỉ đúng 1 `SUCCESS`, 9 `ALREADY_SELECTED`, 1 dòng duy nhất trong SQLite.
  - Ngắt kết nối ngay sau khi gửi lệnh chọn Class bất đồng bộ và tắt DB (`TEST 16`): `shutdownWithFlush` chờ hoàn tất tác vụ, dữ liệu `RANGER` vẫn được giữ nguyên trong SQLite và không rò rỉ cache offline.
  - Gọi `supplyAsync` sau khi shutdown trả `CompletableFuture` lỗi an toàn, không làm crash thread gọi.

---

## 8. Kết quả kiểm thử GUI

- **Trạng thái:** **PASS** cho logic mapping slot & bộ lọc click (`GuiSecurityTest`); **BLOCKED** cho tương tác GUI trong client Minecraft thật (do thiếu server Paper 1.21.4).
- Đã kiểm chứng tự động:
  - `RaceSelectionGui.getRaceForSlot`: ánh xạ đúng slot `10..16` tới 7 Race và từ chối mọi slot viền/ngoài phạm vi.
  - `ClassSelectionGui.getClassForSlot`: ánh xạ đúng slot `10, 12, 14, 16` tới 4 Class và từ chối slot trang trí.
  - `GuiListener.isAllowedSelectionClick`: chỉ cho phép `LEFT` và `RIGHT`, chặn `SHIFT_LEFT`, `SHIFT_RIGHT`, `DOUBLE_CLICK`, `NUMBER_KEY`, `SWAP_OFFHAND`, `DROP`, `CONTROL_DROP`, `MIDDLE`, `CREATIVE`.

---

## 9. Kết quả kiểm thử Commands

- **Trạng thái:** **PASS** cho kiểm tra quyền, định dạng profile, kiểm tra tham số và xác nhận 2 bước `/ashen admin reset`; **BLOCKED** cho thực thi trên console/người chơi Paper thật.
- Đã kiểm chứng tự động (`AshenCommandTest`):
  - Người chơi không có quyền `ashenrpg.admin` bị từ chối khi gọi `/ashen admin`.
  - Admin hợp lệ xem được `/ashen admin help`.
  - `/ashen admin setrace` từ chối ID không hợp lệ (`goblin`), `/ashen admin setlevel` từ chối giá trị ngoài `1..1000` (`5000`).
  - `/ashen admin reset <player>` không xóa dữ liệu ở bước 1 và yêu cầu `/ashen admin reset <player> confirm`; gõ `confirm` trước khi khởi tạo cũng bị từ chối; sau khi xác nhận đúng thì xóa khỏi SQLite.
  - `MessageUtils.buildProfileLines` hiển thị đúng Race, Class, Level và chỉ số cơ bản.

---

## 10. Kết quả Unit Tests

- Lệnh đã chạy: `mvn clean test`
- Kết quả: **PASS — `Tests run: 24, Failures: 0, Errors: 0, Skipped: 0`** (4.544 s):
  - `AshenCommandTest`: 4/4 PASS
  - `AshenRPGTest`: 3/3 PASS
  - `CharacterManagerProgressionTest`: 5/5 PASS
  - `DatabaseAndRepositoryTest`: 5/5 PASS
  - `GuiSecurityTest`: 3/3 PASS
  - `RaceAndClassTest`: 4/4 PASS

---

## 11. Kết quả Maven Build & Kiểm tra JAR

- Lệnh đã chạy: `mvn clean package`
- Kết quả: **BUILD SUCCESS** (6.669 s), tất cả `24/24` tests pass.
- Đường dẫn JAR: `target/AshenRPG.jar` (`14,402,119` bytes).
- Kiểm tra bên trong `target/AshenRPG.jar`:
  - `30` class files thuộc `com/ashenrealms/rpg/`.
  - `plugin.yml`: có mặt (`True`), version đã resolve `'1.0.0-SNAPSHOT'`.
  - `config.yml`: có mặt (`True`).
  - SQLite JDBC: `org/sqlite/JDBC.class` (`True`), `META-INF/services/java.sql.Driver` (`True`), `24` thư viện native dưới `org/sqlite/native/`.
  - Paper/Bukkit/Kyori API không bị đóng gói: `0` entries.

---

## 12. Kết quả kiểm thử Paper 1.21.4 thực tế (TEST 01 – TEST 16)

Thư mục `C:\Users\Admin\Desktop\ASHEN_REALMS\server` hiện **trống** (chưa có `paper-1.21.4.jar`) và theo quy tắc an toàn, agent không tự tải hay chạy phần mềm thực thi khi chưa được phép. Do đó bảng dưới đây tách bạch rõ kết quả nghiệm thu trên **Paper Server thật** và phần **logic đã chứng minh bằng test tự động**:

| Mã Test | Mô tả | Kiểm thử trên Paper 1.21.4 thật | Logic cốt lõi (JUnit 5 / SQLite thật) |
|---|---|---|---|
| TEST 01 | Plugin khởi động thành công trên Paper 1.21.4 | **BLOCKED** (chưa có `paper-1.21.4.jar`) | **PASS** (`plugin.yml`, `JavaPlugin`, `sqlite-jdbc` shaded) |
| TEST 02 | Người chơi mới đăng nhập và mở Race GUI | **BLOCKED** (cần Paper runtime + client) | **PASS** (`loadPlayer` trả rỗng cho UUID mới) |
| TEST 03 | Người chơi chọn Race hợp lệ & lưu | **BLOCKED** (cần Paper GUI click thật) | **PASS** (`selectRace`, chặn chọn lại) |
| TEST 04 | Người chơi chọn Class khi đủ điều kiện | **BLOCKED** (cần Paper GUI click thật) | **PASS** (`setTutorialCompleted(true)` -> `selectClass`) |
| TEST 05 | Chưa hoàn thành hướng dẫn Tầng 1 không thể chọn Class | **BLOCKED** (cần Paper GUI click thật) | **PASS** (`TUTORIAL_NOT_COMPLETED`) |
| TEST 06 | Dữ liệu lưu chính xác vào SQLite | **BLOCKED** (chưa chạy trên server thật) | **PASS** (`players` + `player_floors` trên file `.db` thật) |
| TEST 07 | Người chơi thoát server | **BLOCKED** (cần `PlayerQuitEvent` thật) | **PASS** (`unloadPlayer` flush & dọn cache) |
| TEST 08 | Server restart | **BLOCKED** (cần Paper restart thật) | **PASS** (`shutdownWithFlush` -> `initialize` lại file `.db`) |
| TEST 09 | Người chơi đăng nhập lại & dữ liệu vẫn tồn tại | **BLOCKED** (cần Paper runtime) | **PASS** (`loadPlayer` sau mở lại DB giữ nguyên Race/Class) |
| TEST 10 | Người chơi đã có nhân vật không phải tạo lại | **BLOCKED** (cần `PlayerJoinEvent` thật) | **PASS** (`loadPlayer` trả character có sẵn, `selectRace` bị chặn) |
| TEST 11 | Người chơi thường không thể sử dụng `/ashen admin` | **BLOCKED** (cần Paper permission/LuckPerms thật) | **PASS** (`AshenCommandTest.nonAdminCannotExecuteAshenAdmin`) |
| TEST 12 | Admin sử dụng lệnh quản trị hợp lệ | **BLOCKED** (cần Paper runtime) | **PASS** (`AshenCommandTest` help, validation, reset confirm) |
| TEST 13 | Hai người chơi tạo nhân vật đồng thời | **BLOCKED** (cần 2 client trên Paper thật) | **PASS** (`CharacterManagerProgressionTest` 2 UUID song song) |
| TEST 14 | Click GUI liên tục không gây trùng dữ liệu | **BLOCKED** (cần GUI click thật) | **PASS** (`10` concurrent calls -> `1` thành công, `9` bị chặn) |
| TEST 15 | Database lỗi không khiến server crash | **BLOCKED** (cần Paper runtime) | **PASS** (DB path lỗi / post-shutdown xử lý an toàn) |
| TEST 16 | Plugin shutdown không mất dữ liệu đã xác nhận | **BLOCKED** (cần Paper `onDisable()` thật) | **PASS** (`shutdownWithFlush` giữ nguyên Class đang chờ ghi) |

---

## 13. Các vấn đề còn tồn tại

1. **Chưa có Paper 1.21.4 Server trong `server/`**: Toàn bộ các bước cần JVM của Paper Server và sự kiện Bukkit (`PlayerJoinEvent`, `InventoryClickEvent`, `InventoryDragEvent`, `onEnable`/`onDisable` trên Paper thật) đang ở trạng thái **BLOCKED**.
2. **Git chưa được cài đặt** trên máy phát triển.
3. **Chưa triển khai JAR vào `plugins/` hoặc `server/plugins/`** (chờ xác nhận từ người dùng).

---

## 14. Đánh giá mức độ sẵn sàng của Milestone 1

- **Chất lượng mã nguồn, kiến trúc, database, async thread-safety, bảo mật GUI/command và bộ unit/integration test**: **ĐẠT** (`24/24` tests PASS, `mvn clean package` BUILD SUCCESS, `AshenRPG.jar` đóng gói chuẩn Paper 1.21.4 + SQLite JDBC).
- **Nghiệm thu Milestone 1 tổng thể**: **CHƯA ĐỦ ĐIỀU KIỆN CHỐT HOÀN TẤT** cho tới khi tải Paper 1.21.4 vào thư mục `server/` và thực hiện kiểm thử thực tế TEST 01–TEST 16 theo `docs/MILESTONE_1_TESTING.md`. **Chưa chuyển sang Milestone 2** ở thời điểm hiện tại.
