# MILESTONE 2.1 – TEST REPORT

**Ngày chạy:** 2026-12-01  
**JDK:** Eclipse Temurin JDK `21.0.13.1`  
**Maven:** Apache Maven `3.10.2`  

---

## 1. Kết quả `mvn clean package` (Option A – Schema v2)

- **`mvn clean package`**: **BUILD SUCCESS** (`8.953 s`) — `Tests run: 51, Failures: 0, Errors: 0, Skipped: 0` (`45` main source files, `11` test source files, Java release `21`)

| Test Suite | Số test | Kết quả | Thời gian | Nội dung kiểm chứng chính |
|---|---|---|---|---|
| `AshenCommandTest` | 5 | PASS | 0.626 s | Phân quyền `/ashen admin`, `/ashen admin resource <consume\|restore>`, reset 2 bước, profile formatting |
| `AshenRPGTest` | 3 | PASS | 0.014 s | `JavaPlugin`, `plugin.yml`, `org.sqlite.JDBC` |
| `CharacterManagerProgressionTest` | 5 | PASS | 0.156 s | Vòng đời M1, async worker, 2 players song song, 10 spam clicks, shutdown flush |
| `DatabaseAndRepositoryTest` | 5 | PASS | 0.164 s | Migration v1+v2 idempotent (`character_resources`), rollback lỗi migration, giữ quest, chống trùng UUID, lỗi DB path |
| `GuiSecurityTest` | 3 | PASS | 0.009 s | Slot mapping Race/Class GUI, click-type filter |
| `Milestone21IntegrationTest` | 1 | PASS | 0.064 s | Migration v1→v2 giữ nguyên `Admin` M1, tiêu hao MP, thoát/reopen DB thật giữ `40.0/52.5`, profile `HP 98/98 \| MP 40/53`, shutdown sạch |
| `RaceAndClassModifierTest` | 3 | PASS | 0.007 s | Đủ 7 Race & 4 Class modifiers theo Blueprint, không cộng dồn khi tính lại, null Race/Class an toàn |
| `RaceAndClassTest` | 4 | PASS | 0.004 s | Đủ 7 Race, 4 Class, từ chối ID sai |
| `ResourceFoundationTest` | 4 | PASS | 0.009 s | 4 tài nguyên, consume/restore, chặn âm/vượt max/thiếu tài nguyên, chính sách `CLAMP_CURRENT` & `PRESERVE_RATIO`, observer hooks |
| `ResourcePersistenceTest` | 12 | PASS | 0.421 s | Toàn bộ 12 kịch bản Option A trên SQLite thật (khởi tạo lần đầu, save/load 4 tài nguyên, logout/relogin, restart DB, tăng/giảm max, dữ liệu hỏng NaN/âm/vô cực, trigger lỗi ghi DB & retry, bỏ qua clean & chống ghi đè stale trên `ashen-db-worker`, 10 người chơi đồng thời, migration v1→v2 bảo toàn `Admin` & `Test1`) |
| `StatFoundationTest` | 6 | PASS | 0.080 s | 9 chỉ số, base update, thứ tự flat→percent, khử trùng modifier, missing Race/Class, NaN/Infinity/overflow, YAML fallback |
| **Tổng cộng** | **51** | **PASS** | — | **24 test M1 + 14 test M2.1 Stat/Resource + 13 test Persistence/Command mới đều PASS (`0` skipped)** |

---

## 2. Kiểm tra Artifact `target/AshenRPG.jar`

- **Đường dẫn:** `C:\Users\Admin\Desktop\ASHEN_REALMS\target\AshenRPG.jar`
- **Kích thước:** `14,473,968` bytes (`SHA-256: 00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`)
- **Kiểm tra thành phần bên trong JAR:**
  - Tổng số `.class` plugin (`com/ashenrealms/rpg/`): `59`
  - Bao gồm các class mới Option A: `V2CharacterResourcesMigration.class`, `ResourceRepository.class`, `StoredResources.class`
  - SQLite JDBC shaded: `org/sqlite/JDBC.class` (`True`)
  - Paper/Bukkit/Kyori API bị đóng gói nhầm: `0`

---

## 3. Kiểm thử trên Paper 1.21.4 Server thực tế (Option A)

- **Boot 1 (`13.113s`, PID `11436`, WorkingSet `1.30 GB`):** Migration `v1 -> v2` áp dụng sạch trên `server/plugins/AshenRPG/ashen_realms.db` (`schema v2`), `Stat & Resource Foundation initialized (policy: CLAMP_CURRENT, dirty-save-interval: 30s)`, `plugins` & `ashen admin info Admin`/`Test1` hoạt động đúng, tắt sạch `code 0`.
- **Boot 2 (`10.400s`):** Khởi động lại idempotent ở `schema v2` (không chạy lại v2), `0` exception/YAML warning, `PRAGMA integrity_check = ok`, dữ liệu `Admin` & `Test1` và `player_floors` bảo toàn 100%, tắt sạch `code 0`.
- **Chưa kiểm thử trực tiếp trên Minecraft Client (đánh dấu `NOT TESTED` ở Acceptance Report):** Phiên người chơi thật vào server tiêu hao bằng `/ashen admin resource`, logout/restart và xem lại `/ashen profile` trực tiếp trên client.
