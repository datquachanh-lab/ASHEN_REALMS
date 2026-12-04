# MILESTONE 2.1 – TEST C: RESTART PERSISTENCE ACCEPTANCE REPORT

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.1 – Stat Foundation + Option A SQLite Resource Persistence (`Schema v2`)  
**Ngày kiểm thử:** 2026-12-01  
**Phạm vi:** TEST ONLY – Chu kỳ Shutdown & Restart trên Paper 1.21.4 + Minecraft Client thực tế  

---

## 1. Trạng thái trước khi Restart (Sau TEST B)

- **Nhân vật:** `Admin` (UUID `40c73079-eb42-3445-9f3c-c31a5964a44a`, Race `high_elf`, Class `arcanist`, Level `1`, `tutorial_completed = 1`)
- **Trạng thái kết nối:** Offline (`There are 0 of a max of 10 players online`)
- **Schema SQLite:** `version 2`, `PRAGMA integrity_check = ok`
- **Giá trị trong bảng `character_resources` trước restart:**
  - `current_hp = 80.0` (max `98`)
  - `current_mp = 40.0` (max `52.5`, hiển thị `53`)
  - `current_sta = 75.0` (max `100`)
  - `current_poise = 40.0` (max `50`)
  - `updated_at = 1796140630694`

---

## 2. Quá trình Shutdown, Backup & Restart Paper 1.21.4

### 2.1 Dừng Paper an toàn & Backup
- **Lệnh console:** `stop` lúc `23:04:05` (`PID 31940`), thoát sạch với **`Command exited with code 0`**.
- **Bằng chứng log shutdown (`backups/test_c_pre_restart/pre_restart_latest.log`):**
  ```text
  [23:04:05 INFO]: [AshenRPG] Disabling AshenRPG v1.0.0-SNAPSHOT
  [23:04:05 INFO]: [AshenRPG] Disabling AshenRPG v1.0.0-SNAPSHOT...
  [23:04:05 INFO]: [AshenRPG] AshenRPG v1.0.0-SNAPSHOT disabled cleanly. Resources released.
  ```
- **Xác minh hậu shutdown:** `PAPER_PROCS = 0`, `PORT_25565_LISTEN = 0`, `0` exception/lỗi persistence.
- **Backup tại `backups/test_c_pre_restart/ashen_realms.db`:**
  - Kích thước: `61,440` bytes
  - SHA-256 (khớp 100% file DB đã đóng): `2A38EF970ED66F45813F216D72117A55BA68E6A7212786AD9F147B8E0609BBC6`
  - `PRAGMA integrity_check = ok`, `BACKUP_SCHEMA = 2`, giữ nguyên bản ghi `(80.0, 40.0, 75.0, 40.0, 1796140630694)`.

### 2.2 Khởi động lại Paper 1.21.4
- **Lệnh khởi chạy:** `C:\Program Files\Eclipse Adoptium\jdk-21.0.13.10002-hotspot\bin\java.exe -Xms1G -Xmx2G -jar paper-1.21.4.jar --nogui`
- **Thông số runtime:** `PID 7704`, WorkingSet `1,341,501,440` bytes (`~1,279.4 MB`), lắng nghe `127.0.0.1:25565`.
- **Thời gian khởi động:** `Done (10.359s)!` (từ `23:04:47` đến `23:04:57`).
- **Log Paper sau restart (`server/logs/latest.log`):**
  ```text
  [23:04:56] [Server thread/INFO]: [AshenRPG] Enabling AshenRPG v1.0.0-SNAPSHOT
  [23:04:57] [Server thread/INFO]: [AshenRPG] SQLite database ready at C:\Users\Admin\Desktop\ASHEN_REALMS\server\plugins\AshenRPG\ashen_realms.db (schema v2).
  [23:04:57] [Server thread/INFO]: [AshenRPG] Stat & Resource Foundation initialized (policy: CLAMP_CURRENT, dirty-save-interval: 30s).
  [23:04:57] [Server thread/INFO]: [AshenRPG] AshenRPG v1.0.0-SNAPSHOT enabled successfully.
  [23:04:57] [Server thread/INFO]: Done (10.359s)! For help, type "help"
  [23:05:34] [User Authenticator #0/INFO]: UUID of player Admin is 40c73079-eb42-3445-9f3c-c31a5964a44a
  [23:05:35] [Server thread/INFO]: Admin joined the game
  [23:05:38] [Server thread/INFO]: Admin issued server command: /ashen profile
  ```
- Migration `v2` không chạy lại ngoài dự kiến; `server.properties` giữ nguyên `online-mode=false`, `server-ip=127.0.0.1`, `server-port=25565`.

---

## 3. Đối chiếu Client (`/ashen profile`) & SQLite sau đăng nhập

### 3.1 Kết quả quan sát trên Minecraft Client (`Admin`)
- Lời chào khi join: `[AshenRPG] Chào mừng trở lại, Admin! [Race: High Elf | Class: Arcanist | Level 1]`
- Hiển thị từ `/ashen profile` (xác nhận qua ảnh chụp màn hình của chủ dự án lúc `23:05:38`):
  - `Tài nguyên: HP 80/98 | MP 40/53 | STA 75/100 | Poise 40/50`
  - `Chỉ số cơ bản: STR 10 | INT 10 | VIT 10 | AGI 10 | DEX 10`
  - `Phòng thủ & Chí mạng: WIS 10 | DEF 10 | CRIT 5% | RES 10`

### 3.2 Truy vấn SQLite Read-Only sau khi Client đăng nhập
```sql
PRAGMA integrity_check;
SELECT MAX(version) FROM schema_migrations;
SELECT COUNT(*), COUNT(DISTINCT uuid) FROM players;
SELECT COUNT(*), COUNT(DISTINCT uuid) FROM character_resources;
SELECT uuid, current_hp, current_mp, current_sta, current_poise, updated_at
FROM character_resources ORDER BY uuid;
SELECT uuid, username, race, player_class, level, tutorial_completed
FROM players ORDER BY username;
```

Kết quả thực tế:
- `INTEGRITY = ok`
- `SCHEMA_VERSION = 2`
- `PLAYERS_COUNTS = (2, 2)` (không trùng UUID)
- `CHAR_RES_COUNTS = (1, 1)` (không trùng UUID)
- `CHAR_RESOURCES = [('40c73079-eb42-3445-9f3c-c31a5964a44a', 80.0, 40.0, 75.0, 40.0, 1796140630694)]`
- `PLAYERS = [('40c73079-eb42-3445-9f3c-c31a5964a44a', 'Admin', 'high_elf', 'arcanist', 1, 1), ('4ce4a7ff-f9e7-32af-9c15-ad176dbecf5a', 'Test1', 'drakari', None, 1, 0)]`

### 3.3 Bảng đối chiếu 4 tài nguyên

| Tài nguyên | Trước restart (SQLite) | Sau restart (SQLite) | Hiển thị Client (`/ashen profile`) | Tự hồi đầy? | Kết quả |
|---|---|---|---|---|---|
| **HP** | `80.0` | `80.0` | `HP 80/98` | Không | **PASS** |
| **MP** | `40.0` | `40.0` | `MP 40/53` | Không | **PASS** |
| **STA** | `75.0` | `75.0` | `STA 75/100` | Không | **PASS** |
| **Poise** | `40.0` | `40.0` | `Poise 40/50` | Không | **PASS** |

---

## 4. Kết luận TEST C

- **Trạng thái TEST C – Restart Persistence:** **`PASS`**
- Toàn bộ 4 tài nguyên đã giữ nguyên giá trị tiêu hao sau khi tắt hẳn Paper server và khởi động lại bằng JDK 21 (`-Xms1G -Xmx2G`), không tự hồi đầy, không sinh ghi đè trùng hay stale, `PRAGMA integrity_check = ok`, dữ liệu M1 (`Admin` & `Test1`) bảo toàn 100%.
