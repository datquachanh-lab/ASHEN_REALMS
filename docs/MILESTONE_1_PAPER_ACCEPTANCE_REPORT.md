# MILESTONE 1 – PAPER 1.21.4 ACCEPTANCE REPORT

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Server:** Paper `1.21.4-232-ver/1.21.4@12d8fe0` (Build `#232`, `STABLE`)  
**Plugin:** `AshenRPG v1.0.0-SNAPSHOT` (`server/plugins/AshenRPG.jar`)  
**Java Runtime:** Eclipse Temurin JDK `21.0.13.1+2-LTS`  
**Địa chỉ kiểm thử:** `127.0.0.1:25565` (chỉ nội bộ localhost)  
**Ngày kiểm thử:** 2026-12-01  

---

## 1. Kết quả khởi động

- **Bản sao lưu & cấu hình mạng (Checkpoint C):**
  - Đã sao lưu `server/server.properties` sang `backups/server.properties.checkpoint_c.bak` (`1,514` bytes).
  - Xác nhận `server-ip=127.0.0.1`, `server-port=25565`, `online-mode=true`, `eula.txt` (`eula=true`).
- **Lần khởi động 1 (lần đầu):**
  - Tải Vanilla `mojang_1.21.4.jar`, remap server (`4395ms`) và remap `AshenRPG.jar` (`1742ms`).
  - Tạo 3 thế giới mặc định (`world`, `world_nether`, `world_the_end`).
  - Lắng nghe tại `127.0.0.1:25565`.
  - Hoàn tất khởi động trong **`19.530s`** (`Done (19.530s)! For help, type "help"`).
  - Tắt an toàn bằng `stop` (`Command exited with code 0`).
- **Lần khởi động 3 (Checkpoint C với JDK 21 `C:\Program Files\Eclipse Adoptium\jdk-21.0.13.10002-hotspot\bin\java.exe`):**
  - Hoàn tất khởi động trong **`10.655s`** (`Done (10.655s)! For help, type "help"`).
  - Xác nhận lắng nghe thuần nội bộ `127.0.0.1:25565` (PID `8916`), không mở firewall/router.
  - Nạp lại `schema v1` idempotent, không chạy lại migration và không ghi đè database.
  - Tắt an toàn bằng `stop` (`Command exited with code 0`), lưu log tại `backups/checkpoint_c_latest.log` (`9,286` bytes, `0` lỗi/cảnh báo/exception). Hiện còn `0` tiến trình Paper đang chạy và `0` listener trên port `25565`.

---

## 2. Trạng thái plugin `AshenRPG`

- Paper nhận diện thành công: `Bukkit plugins (1): - AshenRPG (1.0.0-SNAPSHOT)`.
- **`onEnable()`**:
  - In banner `AshenRPG v1.0.0-SNAPSHOT - Starting` (`Server: 1.21.4-232-12d8fe0 (MC: 1.21.4)`, `Java: 21.0.13.1`).
  - Nạp SQLite JDBC được đóng gói trong JAR, áp dụng migration `v1`, mở thành công `server/plugins/AshenRPG/ashen_realms.db (schema v1)`.
  - Ghi log `AshenRPG v1.0.0-SNAPSHOT enabled successfully.`
- **Kiểm tra lệnh console thực tế trên Paper:**
  - `plugins` → `Bukkit Plugins: - AshenRPG`
  - `ashen` → `[AshenRPG] Lệnh AshenRPG: /ashen <profile|race|class|admin>`
  - `ashen admin help` → Hiển thị đủ 8 lệnh con quản trị (`info`, `tutorial`, `setrace`, `setclass`, `setlevel`, `openrace`, `openclass`, `reset`).
  - `ashen profile` (từ console) → `[AshenRPG] Lệnh /ashen profile chỉ dành cho người chơi trong game.`
  - `ashen admin info TestUnknown` → `[AshenRPG] Không tìm thấy người chơi: TestUnknown`
- **`onDisable()`**:
  - Ghi log `Disabling AshenRPG v1.0.0-SNAPSHOT...` và `AshenRPG v1.0.0-SNAPSHOT disabled cleanly. Resources released.` trước khi Paper đóng world.

---

## 3. Kết quả 16 Test Cases (Trung thực theo bằng chứng thực tế)

> **Nguyên tắc phân loại:** Chỉ đánh dấu `PASS` cho những mục đã chạy và quan sát trực tiếp trên Paper 1.21.4 Server thật. Các mục cần **Minecraft 1.21.4 Client** thật đăng nhập và thao tác GUI chưa thực hiện được trong phiên dòng lệnh, nên được đánh dấu **`NOT TESTED`** (chờ người dùng test trực tiếp từ client).

| Test Case | Mô tả | Trạng thái trên Paper 1.21.4 | Bằng chứng / Ghi chú |
|---|---|---|---|
| **TEST 01** | Server startup | **PASS** | Khởi động lần 1 `19.530s`, lần 2 `10.346s`, bind `127.0.0.1:25565`, tắt `exit code 0`. |
| **TEST 02** | AshenRPG plugin loading | **PASS** | `PluginInitializerManager` & `plugins` nhận `AshenRPG (1.0.0-SNAPSHOT)`, `enabled successfully`, zero `NoClassDefFoundError` / `InvalidPluginException`. |
| **TEST 03** | SQLite initialization | **PASS** | Tự tạo `ashen_realms.db` (`53,248` bytes sau tắt) với đủ 5 bảng: `players`, `player_floors`, `item_instances`, `auction_listings`, `schema_migrations` (`v1`). |
| **TEST 04** | New player joins | **PASS** | `Admin` (UUID `40c73079-eb42-3445-9f3c-c31a5964a44a`) đăng nhập thành công lúc `20:45:10` (`online-mode=false` cục bộ trên `127.0.0.1:25565`). |
| **TEST 05** | Race Selection GUI | **PASS** | GUI **`AshenRPG - Chọn Chủng Tộc`** tự động mở ngay sau khi vào server (ảnh chụp Client `1.21.4`). |
| **TEST 06** | Hiển thị đủ 7 Race | **PASS** | Hiển thị đủ 7 icon tại slots `10..16`: `IRON_SWORD`, `AMETHYST_SHARD`, `ANVIL`, `BLAZE_POWDER`, `RABBIT_FOOT`, `ENDER_PEARL`, `FEATHER`. |
| **TEST 07** | Chọn Race | **PASS** | `8/8` tiêu chí **PASS** (chọn `High Elf`, đóng GUI, chat đúng `Tầng 2 - Sylvaris`, lưu SQLite chuẩn, `/ashen race` lần 2 bị từ chối). |
| **TEST 08** | Class Selection progression | **PASS** | Khi `tutorial_completed = 0`, chạy `/ashen class` (`20:52:39`) bị chặn với `[AshenRPG] Bạn phải hoàn thành hướng dẫn tại Tầng 1 (Valthera) trước khi chọn Class.` |
| **TEST 09** | Hoàn thành tutorial Tầng 1 | **PASS** | `ashen admin tutorial Admin true` (`20:55:35`) đặt `tutorial_completed = 1` và `completed_quests = '["floor_01_tutorial"]'`. |
| **TEST 10** | Chọn Class | **PASS** | Class GUI hiển thị đủ 4 Class (`SHIELD`, `BLAZE_ROD`, `BOW`, `TOTEM_OF_UNDYING`), chọn `Arcanist` (`arcanist`), GUI đóng, chat báo đúng `DPS phép / Khống chế`. |
| **TEST 11** | `/ashen profile` | **PASS** | Đã xác minh cả trước & sau khi chọn Class: `High Elf`, `Arcanist (DPS phép / Khống chế)`, `Hướng dẫn Tầng 1: Đã hoàn thành`, `HP 98 \| MP 53`. |
| **TEST 12** | `/ashen race` và `/ashen class` | **PASS** | Cả 2 lệnh đều từ chối chọn lại sau khi đã hoàn tất: `Bạn đã chọn Chủng tộc (High Elf) trước đó.` và `Bạn đã hoàn thành lựa chọn này trước đó.` |
| **TEST 13** | Permission `/ashen admin` | **PASS** | Console quản trị chạy được `ashen admin help`/`tutorial`/`info`; tài khoản thường `Admin` lúc `21:00:49` bị từ chối với `[AshenRPG] Bạn không có quyền quản trị (ashenrpg.admin) để dùng lệnh này.` |
| **TEST 14** | Player disconnect/reconnect | **PASS** | Xác minh qua 2 lần thoát & kết nối lại (`20:48:04`, `20:49:45`): không mở lại Race GUI, hiện `[AshenRPG] Chào mừng trở lại, Admin! [Race: High Elf | Class: Chưa chọn | Level 1]`. |
| **TEST 15** | Server restart và kiểm tra persistence | **PASS** | Sau `stop` (`21:02:09`) và restart (`21:02:49`), `Admin` đăng nhập lại (`21:06:31`) không phải tạo lại nhân vật; giữ nguyên `High Elf`, `Arcanist`, `Level 1`, `tutorial = Đã hoàn thành` qua `/ashen profile`. |
| **TEST 16** | Hai người chơi tạo nhân vật đồng thời | **PASS** | `Admin` và `Test1` (`4ce4a7ff-f9e7-32af-9c15-ad176dbecf5a`) online đồng thời lúc `21:26:33`; `Test1` chọn `Drakari (Tầng 4 - Drak'Thar)`, SQLite lưu đúng 2 dòng UUID riêng biệt (`players_count = 2`), `0` lỗi. |

---

## 4. Các lỗi phát sinh

- **Từ plugin `AshenRPG`**: **Không có lỗi nào** (`0` exception, `0` warning từ `AshenRPG` trong cả 2 lần khởi động và tắt server).
- **Từ Paper built-in `/version` command** *(không ảnh hưởng `AshenRPG`)*:
  - Khi gõ lệnh `version` trong console, `PaperVersionFetcher` của Paper 1.21.4 ghi log `[PaperVersionFetcher] Error while parsing version: java.io.FileNotFoundException: https://api.papermc.io/v2/projects/paper/versions/1.21.4` vì PaperMC đã chuyển API tra cứu build từ `v2` sang `fill.papermc.io/v3`, ngay sau đó vẫn in bình thường `This server is running Paper version 1.21.4-232-ver/1.21.4@12d8fe0 ...`.

---

## 5. Tình trạng Database

- Đường dẫn: `server/plugins/AshenRPG/ashen_realms.db` (`53,248` bytes sau khi server tắt và gộp WAL).
- Chế độ SQLite khi chạy: `WAL` (`ashen_realms.db-wal` & `ashen_realms.db-shm` tự dọn sạch khi `DatabaseManager.shutdownWithFlush` đóng kết nối).
- Các bảng hiện có: `auction_listings`, `item_instances`, `player_floors`, `players`, `schema_migrations`.
- `schema_migrations`: `[(1, 'Initial schema: players, player_floors, item_instances, auction_listings')]`.
- `players` count: `2` (`2` distinct UUIDs):
  - `40c73079-eb42-3445-9f3c-c31a5964a44a` — `Admin`, `race = 'high_elf'`, `player_class = 'arcanist'`, `level = 1`, `current_floor = 1`, `tutorial_completed = 1`
  - `4ce4a7ff-f9e7-32af-9c15-ad176dbecf5a` — `Test1`, `race = 'drakari'`, `player_class = NULL`, `level = 1`, `current_floor = 1`, `tutorial_completed = 0`
- `player_floors` count: `2` (`Admin`: `["floor_01_tutorial"]`; `Test1`: `[]`).

---

## 6. Mức sử dụng RAM & CPU (đo thực tế khi server đang chạy)

- Cấu hình JVM: `-Xms1G -Xmx2G`
- **Đo lần chạy Checkpoint C (PID `8916`):**
  - **WorkingSet RAM**: `1,296.07 MB` (~`1.27 GB`)
  - **Private Memory**: `1,381.40 MB` (~`1.35 GB`)
  - **CPU Time**: `49.44 s`
  - **RAM trống toàn hệ thống khi Paper đang chạy**: `2.55 GB / 15.82 GB`
- **Đo lần khởi động đầu sinh 3 world (PID `27848`):**
  - **WorkingSet RAM**: `1,388.59 MB` | **Private Memory**: `1,424.24 MB` | **CPU Time**: `78.78 s` | **Free RAM**: `2.77 GB / 15.82 GB`.

---

## 7. Đánh giá mức độ sẵn sàng & bước tiếp theo

- **Kết quả nghiệm thu thực tế trên Paper 1.21.4 + Minecraft Client 1.21.4**: **`16/16` Test Cases đã PASS** (`TEST 01`–`TEST 16`, bao gồm khởi động, plugin, SQLite, join mới, Race GUI 7 chủng tộc, khóa chọn lại Race/Class, progression Tầng 1, Class GUI 4 Class, `/ashen profile`, kiểm tra quyền `/ashen admin`, thoát/vào lại, giữ dữ liệu qua server restart, và 2 người chơi đồng thời).
- **Trạng thái Milestone 1**: **ĐỦ ĐIỀU KIỆN NGHIỆM THU MILESTONE 1**. Khi kết thúc phiên test, dừng server an toàn bằng `stop` trước khi chuyển sang Milestone 2.

---

## TEST 03 – Race Selection

### 1. Thời gian kiểm thử
- `2026-12-01 20:45:09` đến `2026-12-01 20:50:29` (`+07:00`) trên Paper `1.21.4` Build `#232` (`127.0.0.1:25565`, `online-mode=false` theo xác nhận kiểm thử nội bộ).

### 2. Tên và UUID người chơi
- **Username**: `Admin`
- **UUID**: `40c73079-eb42-3445-9f3c-c31a5964a44a`

### 3. Race được chọn
- **Display Name**: `High Elf`
- **Database ID (`players.race`)**: `high_elf`
- **Tầng quê hương**: `Tầng 2 - Sylvaris`

### 4. Kết quả hiển thị trên Minecraft Client
- Khi mới vào server, GUI **`AshenRPG - Chọn Chủng Tộc`** tự động mở, hiển thị đủ 7 biểu tượng chủng tộc ở hàng giữa (`IRON_SWORD`, `AMETHYST_SHARD`, `ANVIL`, `BLAZE_POWDER`, `RABBIT_FOOT`, `ENDER_PEARL`, `FEATHER`).
- Sau khi chọn `High Elf`:
  - GUI đóng ngay lập tức.
  - Khung chat hiển thị chính xác 3 dòng thông báo:
    - `[AshenRPG] Đang lưu lựa chọn Chủng tộc High Elf...`
    - `[AshenRPG] Bạn đã chọn Chủng tộc High Elf (Tầng 2 - Sylvaris).`
    - `[AshenRPG] Gõ /ashen profile để xem nhân vật, hoặc /ashen class sau khi hoàn thành hướng dẫn Tầng 1.`
- Chạy `/ashen profile` hiển thị chính xác:
  - `UUID: 40c73079-eb42-3445-9f3c-c31a5964a44a`
  - `Chủng tộc (Race): High Elf`
  - `Class: Chưa chọn`
  - `Cấp độ (Level): 1 | XP: 0`
  - `Tầng hiện tại: Tầng 1 | Gold: 0`
  - `Hướng dẫn Tầng 1: Chưa hoàn thành`
  - `Tài nguyên: HP 98 | MP 53 | STA 100 | Poise 50` *(đã phản ánh đúng nội tại High Elf `-2% Max HP`, `+5% Max MP`)*
  - `Chỉ số cơ bản: STR 10 | INT 10 | VIT 10 | AGI 10 | DEX 10`
  - `Phòng thủ & Chí mạng: WIS 10 | DEF 10 | CRIT 5% | RES 10`

### 5. Kết quả thử `/ashen race` lần thứ hai
- **PASS**: Khi đăng nhập lại lúc `20:48:04` và `20:49:45`, người chơi **không** bị mở lại Race GUI và nhận đúng thông báo chào mừng `[AshenRPG] Chào mừng trở lại, Admin! [Race: High Elf | Class: Chưa chọn | Level 1]`.
- Khi chạy `/ashen race` (`20:48:21`, `20:50:12`, `20:50:29`), hệ thống từ chối mở GUI và hiển thị đúng:
  - `[AshenRPG] Bạn đã chọn Chủng tộc (High Elf) trước đó.`
- Giá trị `players.updated_at` trong SQLite giữ nguyên ở `1796132911518` (thời điểm thoát phiên thứ hai lúc `20:48:31`), chứng minh các lần `/ashen race` lúc `20:50:12` & `20:50:29` không tạo giao dịch ghi DB thừa.

### 6. Kết quả truy vấn SQLite chỉ đọc
Truy vấn read-only vào `server/plugins/AshenRPG/ashen_realms.db?mode=ro`:
- `schema_migrations`: `[(1, 'Initial schema: players, player_floors, item_instances, auction_listings', 1796131291826)]`
- `players` (`COUNT(*) = 1`, `COUNT(DISTINCT uuid) = 1`):
  - `('40c73079-eb42-3445-9f3c-c31a5964a44a', 'Admin', 'high_elf', None, 1, 0, 1, 0, None, 0, 1796132726771, 1796132911518)`
- `player_floors`:
  - `('40c73079-eb42-3445-9f3c-c31a5964a44a', '[1]', '[]', '[]', '{}')`

### 7. Các dòng log quan trọng (`server/logs/latest.log`)
```text
[20:45:09] [User Authenticator #0/INFO]: UUID of player Admin is 40c73079-eb42-3445-9f3c-c31a5964a44a
[20:45:10] [Server thread/INFO]: Admin joined the game
[20:45:54] [Server thread/INFO]: Admin issued server command: /ashen profile
[20:46:25] [Server thread/INFO]: Admin left the game
[20:48:04] [Server thread/INFO]: Admin joined the game
[20:48:21] [Server thread/INFO]: Admin issued server command: /ashen race
[20:48:31] [Server thread/INFO]: Admin left the game
[20:49:45] [Server thread/INFO]: Admin joined the game
[20:50:12] [Server thread/INFO]: Admin issued server command: /ashen race
[20:50:29] [Server thread/INFO]: Admin issued server command: /ashen race
```
- Không có bất kỳ `Exception`, `SQLite error` hay `ERROR` nào liên quan đến quá trình đăng nhập, chọn Race hoặc lưu database.

### 8. Ảnh chụp màn hình người dùng cung cấp
1. `media_1796132729364_69479014.jpg`: GUI `AshenRPG - Chọn Chủng Tộc` với đủ 7 icon chủng tộc.
2. `media_1796132741836_cc503025.jpg`: Chat xác nhận chọn `High Elf (Tầng 2 - Sylvaris)` sau khi GUI đóng.
3. `media_1796132767761_abee6e04.jpg`: Output lệnh `/ashen profile` hiển thị đầy đủ chỉ số và nội tại `HP 98 | MP 53`.
4. `media_1796133024597_aced147a.jpg`: Thông báo chào mừng trở lại khi đăng nhập lại (`[Race: High Elf | Class: Chưa chọn | Level 1]`).
5. `media_1796133039210_6ae872f9.jpg`: Output từ chối khi chạy `/ashen race` lần thứ hai (`Bạn đã chọn Chủng tộc (High Elf) trước đó.`).

### 9. Bảng đánh giá tiêu chí TEST 03

| Tiêu chí | Trạng thái | Bằng chứng thực tế |
|---|---|---|
| Chọn Race | **PASS** | Chọn `High Elf` từ Race GUI thành công. |
| GUI | **PASS** | GUI đóng ngay sau khi click chọn `High Elf`. |
| Chat | **PASS** | Hiển thị 3 dòng thông báo chính xác trong ảnh chụp Client. |
| Home Floor | **PASS** | Hiển thị đúng `Tầng 2 - Sylvaris`. |
| Chọn lần hai | **PASS** | `/ashen race` bị từ chối với `Bạn đã chọn Chủng tộc (High Elf) trước đó.`, `0` ghi DB thừa. |
| SQLite | **PASS** | Lưu đúng `40c73079-eb42-3445-9f3c-c31a5964a44a`, `Admin`, `high_elf`, `player_floors` `[1]`. |
| Duplicate | **PASS** | `COUNT(*) = 1`, `COUNT(DISTINCT uuid) = 1`. |
| Log | **PASS** | `0` lỗi / exception / SQLite error trong `latest.log`. |

### 10. Lỗi phát hiện và hướng xử lý đề xuất
- **Lỗi thẩm mỹ nhẹ trên GUI Title**: Trong ảnh chụp Race GUI (`media_1796132729364_69479014.jpg`), chuỗi tiêu đề in đậm **`AshenRPG - Chọn Chủng Tộc`** có ký tự cuối `c` hơi chạm sát mép phải của khung tiêu đề Chest GUI (do `TextDecoration.BOLD` làm chữ rộng hơn).
  - **Hướng xử lý đề xuất (sau khi kết thúc vòng nghiệm thu)**: Bỏ `TextDecoration.BOLD` hoặc rút gọn thành `Chọn Chủng Tộc` / `AshenRPG: Chọn Chủng Tộc` ở `RaceSelectionGui.java` để căn vừa đẹp khung GUI tiếng Việt *(chưa sửa code trong lúc đang nghiệm thu)*.
- **Điểm cần hoàn tất cho TEST 03**: Không còn (đã hoàn tất `8/8 PASS`).

---

## TEST 04 – Class Selection Progression Gate

- **Thời gian kiểm thử**: `2026-12-01 20:52:39` (`+07:00`)
- **Người chơi**: `Admin` (`UUID: 40c73079-eb42-3445-9f3c-c31a5964a44a`)
- **Kết quả trên Minecraft Client** (`media_1796133169591_992d3da0.jpg`):
  - Gõ `/ashen class` khi chưa hoàn thành hướng dẫn Tầng 1 → GUI Class **không** mở; chat hiển thị chính xác:
    `[AshenRPG] Bạn phải hoàn thành hướng dẫn tại Tầng 1 (Valthera) trước khi chọn Class.`
- **SQLite chỉ đọc**: `players` giữ nguyên `player_class = None`, `tutorial_completed = 0`; `player_floors` giữ nguyên `completed_quests = '[]'`.
- **Log**: `[20:52:39] [Server thread/INFO]: Admin issued server command: /ashen class` (`0` lỗi/exception).
- **Đánh giá**: **PASS**

---

## TEST 05 & TEST 06 – Class Selection & SQLite Verification

- **Thời gian kiểm thử**: `2026-12-01 20:55:35` đến `20:57:35` (`+07:00`)
- **Người chơi**: `Admin` (`UUID: 40c73079-eb42-3445-9f3c-c31a5964a44a`)
- **Bước thực hiện & bằng chứng**:
  1. Console chạy `ashen admin tutorial Admin true` (`20:55:35`) → `[AshenRPG] Đã đặt trạng thái hoàn thành hướng dẫn Tầng 1 của Admin = true`.
  2. Client chạy `/ashen class` (`20:56:34`):
     - `media_1796133469243_ef64f304.png`: GUI **`AshenRPG - Chọn Class`** mở với đủ 4 icon (`SHIELD`, `BLAZE_ROD`, `BOW`, `TOTEM_OF_UNDYING`).
     - `media_1796133469270_2e30deb6.png`: Tooltip `Arcanist` hiển thị chính xác `Phân loại: DPS phép / Khống chế`, `Chỉ số chính: INT, WIS`, 3 vai trò và 5 kỹ năng (`Arcane Bolt`, `Flame Burst`, `Frost Nova`, `Arcane Shield`, `Ultimate: Meteor Fall`).
     - `media_1796133469288_4a7c9e53.png`: Sau khi chọn `Arcanist`, GUI đóng và chat hiển thị đúng `[AshenRPG] Đang lưu lựa chọn Class Arcanist...`, `[AshenRPG] Bạn đã gia nhập Class Arcanist (DPS phép / Khống chế).`, `[AshenRPG] Gõ /ashen profile để kiểm tra thông tin nhân vật.`
  3. Client chạy `/ashen profile` (`20:57:35`, `media_1796133471485_20639d15.jpg`): hiển thị `Chủng tộc (Race): High Elf`, `Class: Arcanist (DPS phép / Khống chế)`, `Hướng dẫn Tầng 1: Đã hoàn thành`, `HP 98 | MP 53`.
- **SQLite chỉ đọc (`TEST 06`)**:
  - `players`: `[('40c73079-eb42-3445-9f3c-c31a5964a44a', 'Admin', 'high_elf', 'arcanist', 1, 0, 1, 0, 1)]` (`COUNT(*) = 1`).
  - `player_floors`: `[('40c73079-eb42-3445-9f3c-c31a5964a44a', '[1]', '[]', '["floor_01_tutorial"]', '{}')]`.
  - `schema_migrations`: vẫn ở version `1`.
- **Log**: `0` lỗi/exception trong `latest.log`.
- **Đánh giá**: **PASS**

---

## TEST 12 & TEST 13 – Re-Selection Lock & Admin Permission

- **Thời gian kiểm thử**: `2026-12-01 21:00:19 – 21:01:10` (`+07:00`)
- **Người chơi**: `Admin` (`UUID: 40c73079-eb42-3445-9f3c-c31a5964a44a`, không phải OP)
- **Bằng chứng trên Minecraft Client**:
  1. `media_1796133628232_77a3a4ab.jpg`: Chạy `/ashen class` lần thứ hai (`21:00:19`) → GUI không mở, chat báo `[AshenRPG] Bạn đã hoàn thành lựa chọn này trước đó.`
  2. `media_1796133660136_b8e205db.jpg`: Chạy `/ashen admin help` (`21:00:49`) → bị từ chối với `[AshenRPG] Bạn không có quyền quản trị (ashenrpg.admin) để dùng lệnh này.`
- **Log**: `Admin issued server command: /ashen class` (`21:00:19`), `Admin issued server command: /ashen admin help` (`21:00:49`), `Admin left the game` (`21:01:10`), `0` lỗi/exception.
- **Đánh giá**: **PASS** *(cả `TEST 12` và `TEST 13`)*

---

## TEST 15 – Server Restart Persistence

- **Thời gian kiểm thử**: `2026-12-01 21:02:09` (stop) → `2026-12-01 21:02:49` (restart) → `2026-12-01 21:06:48` (client verify) (`+07:00`)
- **Người chơi**: `Admin` (`UUID: 40c73079-eb42-3445-9f3c-c31a5964a44a`)
- **Bằng chứng trên Minecraft Client**:
  1. `media_1796133998953_09ee54c8.jpg`: Đăng nhập lại sau khi restart server (`21:06:31`) → không bị mở lại Race GUI, hiển thị đúng `[AshenRPG] Chào mừng trở lại, Admin! [Race: High Elf | Class: Arcanist | Level 1]`.
  2. `media_1796134026914_63279c5d.jpg`: Chạy `/ashen profile` (`21:06:48`) → hiển thị nguyên vẹn `High Elf`, `Arcanist (DPS phép / Khống chế)`, `Level 1`, `Hướng dẫn Tầng 1: Đã hoàn thành`, `HP 98 | MP 53 | STA 100 | Poise 50`.
- **Log**: `0` lỗi/exception trong [latest.log](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/server/logs/latest.log).
- **Đánh giá**: **PASS**

---

## TEST 16 – Multi-Player Concurrent Session

- **Thời gian kiểm thử**: `2026-12-01 21:26:32` đến `2026-12-01 21:27:47` (`+07:00`)
- **Hai người chơi online đồng thời**:
  - `Admin` (`UUID: 40c73079-eb42-3445-9f3c-c31a5964a44a`, đã có `High Elf` / `Arcanist`)
  - `Test1` (`UUID: 4ce4a7ff-f9e7-32af-9c15-ad176dbecf5a`, tài khoản mới đăng nhập lúc `21:26:33`)
- **Bằng chứng trên Minecraft Client** (`media_1796135247478_f9f62af0.jpg`):
  - Danh sách Tab hiển thị đồng thời cả `Admin` và `Test1`.
  - `Test1` mở Race GUI và chọn **`Drakari`**, nhận đúng thông báo:
    - `[AshenRPG] Đang lưu lựa chọn Chủng tộc Drakari...`
    - `[AshenRPG] Bạn đã chọn Chủng tộc Drakari (Tầng 4 - Drak'Thar).`
- **SQLite chỉ đọc**:
  - `players` (`COUNT(*) = 2`, `COUNT(DISTINCT uuid) = 2`): lưu tách biệt `Admin` (`high_elf`, `arcanist`, `tutorial_completed = 1`) và `Test1` (`drakari`, `player_class = None`, `tutorial_completed = 0`).
  - `player_floors`: 2 bản ghi độc lập tương ứng 2 UUID.
- **Log**: `Test1 joined the game` (`21:26:33`), `Test1 left the game` (`21:27:47`), `0` lỗi/exception.
- **Đánh giá**: **PASS** *(Hoàn tất `16/16` Test Cases trong báo cáo nghiệm thu Paper 1.21.4 + Client 1.21.4)*.
