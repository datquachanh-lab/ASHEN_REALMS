# MILESTONE 2.1 – ACCEPTANCE REPORT

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.1 – Stat Foundation & Option A SQLite Resource Persistence (`Schema v2`)  
**Ngày báo cáo:** 2026-12-01  

---

## 1. Bảng đối chiếu Acceptance Criteria (M2.1 + Option A Requirements)

| Tiêu chí | Trạng thái | Bằng chứng xác minh |
|---|---|---|
| Build thành công bằng JDK 21 | **PASS** | `mvn clean package` (`BUILD SUCCESS`, `8.953 s`, `45` source files, Java release `21`) |
| Tương thích Paper 1.21.4 (compile & packaging) | **PASS** | Compile trên `paper-api:1.21.4-R0.1-SNAPSHOT` (`provided`), `0` Paper class shaded vào JAR |
| Hệ thống quản lý 9 chỉ số (`STR..RES`) | **PASS** | `StatType`, `BaseStats`, `CharacterStats`, `StatModifier`, `StatFoundationTest` (`6/6`) |
| Hệ thống quản lý `HP`, `MP`, `STA`, `Poise` | **PASS** | `ResourceType`, `CharacterResources`, `ResourceSnapshot`, `ResourceFoundationTest` (`4/4`) |
| Schema v2 (`character_resources`) & migration an toàn | **PASS** | `V2CharacterResourcesMigration`, tạo `character_resources` không xóa/sửa dữ liệu M1 |
| Persistence qua `ashen-db-worker`, `PreparedStatement` & transaction | **PASS** | `ResourceRepository` + `ResourceManager` trên `ashen-db-worker`, không block Main Thread, không gọi Bukkit API từ worker |
| Lưu khi logout, shutdown & định kỳ dirty-state (`30s`) | **PASS** | `PlayerConnectionListener.onPlayerQuit`, `AshenRPG.onDisable` + periodic `flushDirtyAsync`, bỏ qua clean state |
| Chống stale overwrite, lỗi DB & sanitize dữ liệu hỏng | **PASS** | Monotonic `globalVersionClock` + `sessionEpoch`, `pendingRetrySaves`, `CharacterResources.fromStored`, `ResourcePersistenceTest` (`12/12`) |
| Chính sách `CLAMP_CURRENT` & không tự hồi đầy | **PASS** | Tăng max giữ `current`, giảm max kẹp về `newMax` và lưu, không tự hồi khi login/reload/restart |
| Dữ liệu Milestone 1 (`Admin` & `Test1`) được bảo toàn | **PASS** | `Milestone21IntegrationTest` + kiểm tra trực tiếp `ashen_realms.db` sau migration v2 trên Paper live |
| Unit & Integration tests (`51/51`) | **PASS** | `51/51` tests PASS (`0` failed, `0` errors, `0` skipped) |
| Các phần chưa kiểm thử trên Client live được đánh dấu `NOT TESTED` | **PASS** | Phân tách rạch ròi kết quả Paper console/DB (`PASS`) và phiên client tương tác (`NOT TESTED`) tại Mục 2 |
| Không triển khai ngoài phạm vi M2.1 | **PASS** | Không tạo `DamageCalculator`, `SkillManager`, `DodgeListener`, `RPGItem`, `Enhancement`, `Boss` |

---

## 2. Kết quả Deploy, Migration v1→v2 & Smoke Test trên Paper 1.21.4 Server thực tế

### 2.1 Thông tin môi trường & Backup

| Thành phần | Giá trị / Bằng chứng xác minh |
|---|---|
| **JAR đã deploy** | `server/plugins/AshenRPG.jar` (từ `target/AshenRPG.jar`, `14,473,968` bytes, SHA-256: `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`) |
| **Paper version** | `1.21.4-232-ver/1.21.4@12d8fe0 (2025-06-09T10:15:42Z)` (API `1.21.4-R0.1-SNAPSHOT`) |
| **Java version** | `Java 21 (OpenJDK 64-Bit Server VM 21.0.13.1+2-LTS; Eclipse Adoptium Temurin-21.0.13.1+2)` (`-Xms1G -Xmx2G`) |
| **Backup trước migration v2 (`backups/pre_v2_migration/`)** | `AshenRPG.m21_v1.jar` (`14,450,713` bytes), `ashen_realms.db` (`53,248` bytes, SHA-256: `43BA10DB...773F52A82`), `config.yml` (`496` bytes), `stats.yml` (`1,258` bytes), `races.yml` (`1,661` bytes), `classes.yml` (`1,170` bytes), `server.properties` (`1,515` bytes) — toàn bộ khớp kích thước và SHA-256 trước khi deploy |
| **Backup M1 trước đó (`backups/pre_m21_deploy/`)** | Được giữ nguyên vẹn (`AshenRPG.m1.jar`, `ashen_realms.db`, boot logs M2.1 v1) |
| **Lưu trữ log Option A v2** | `backups/pre_v2_migration/m21_v2_boot1_latest.log` (`11,805` bytes), `backups/pre_v2_migration/m21_v2_boot2_latest.log` (`10,104` bytes) |
| **Cấu hình server giữ nguyên** | `server.properties` giữ `online-mode=false`, `server-ip=127.0.0.1`, `server-port=25565` (chỉ đổi dòng comment timestamp khởi động của Paper) |
| **Tài nguyên JVM thực đo (Boot 1)** | PID `11436`, WorkingSet `1,361,981,440` bytes (`~1,298.9 MB`), lắng nghe `127.0.0.1:25565` |

### 2.2 Bảng kết quả Paper 1.21.4 Smoke Test (Thực tế sau Migration v2)

| Hạng mục kiểm thử | Trạng thái | Bằng chứng quan sát trực tiếp |
|---|---|---|
| **Startup & Plugin Remap** | **PASS** | Paper khởi động sạch trong `13.113s` (Boot 1, gồm remap `AshenRPG.jar` `2606ms`) và `10.400s` (Boot 2) |
| **Migration SQLite `v1 -> v2` trên DB thật** | **PASS** | Boot 1 log `Applied database migration v2: Add character_resources table for persistent current HP, MP, STA, and Poise` và `schema v2`; Boot 2 không chạy lại v2 |
| **Cấu trúc bảng `character_resources` & `PRAGMA integrity_check`** | **PASS** | Đủ 6 cột (`uuid`, `current_hp`, `current_mp`, `current_sta`, `current_poise`, `updated_at`), `PRAGMA integrity_check` = `ok`, `schema_migrations` = `[1, 2]` |
| **Plugin Enable & Config compatibility** | **PASS** | `Stat & Resource Foundation initialized (policy: CLAMP_CURRENT, dirty-save-interval: 30s).`, không cảnh báo/lỗi khi đọc `config/stats.yml` có sẵn |
| **Character Regression (Console & DB M1)** | **PASS** | `Admin` (`high_elf`, `arcanist`, `tutorial_completed=1`, `["floor_01_tutorial"]`) & `Test1` (`drakari`, `null`, `tutorial_completed=0`) còn nguyên vẹn; `ashen admin info Admin/Test1` hiển thị đúng trên Boot 1 & Boot 2 |
| **Admin Commands (`plugins`, `ashen admin help`, `ashen admin info`)** | **PASS** | Liệt kê lệnh `/ashen admin resource` trong help, tra cứu thông tin nhân vật offline không lỗi |
| **Shutdown & Restart Idempotency** | **PASS** | Boot 1 & Boot 2 đều `stop` sạch (`code 0`, `AshenRPG v1.0.0-SNAPSHOT disabled cleanly. Resources released.`); còn `0` process Paper, `0` listener cổng `25565` |
| **Log Errors / Warnings** | **PASS** | `0` exception, `0` lỗi YAML, `0` warning từ `AshenRPG` trên cả 2 lần boot |
| **Live Client Session Persistence (`/ashen admin resource` consume/relog/restart trên Client thật)** | **NOT TESTED** | Chưa kết nối Minecraft Client sau khi nâng cấp v2 để người chơi đăng nhập khởi tạo dòng `character_resources` thật, dùng `/ashen admin resource consume`, thoát/restart và xem lại `/ashen profile` trong game (12 kịch bản persistence đã PASS qua `ResourcePersistenceTest` trên SQLite thật; kiểm thử tương tác client đang chờ phiên chơi trực tiếp) |

---

## 3. Giới hạn còn lại & Kết luận

- **Giới hạn `TODO/UNCONFIGURED` giữ nguyên theo Blueprint:** Hệ số tăng chỉ số/tài nguyên theo cấp và stat scaling vẫn đặt `0.0` cho đến khi chủ dự án phê duyệt trước M2.2; chưa triển khai `DamageCalculator` hay cơ chế combat/hồi phục M2.2.
- **Tình trạng nghiệm thu hiện tại:**
  - Bộ test tự động (`51/51`) **PASS**, bao gồm toàn bộ 12 test Option A persistence trên file SQLite thật (`@TempDir`).
  - Triển khai & migration `v1 -> v2` trên Paper `1.21.4` cục bộ **PASS** toàn bộ hạng mục server/console/restart/DB integrity.
  - Hạng mục tương tác trực tiếp từ **Minecraft Client** cho chu kỳ `join -> /ashen admin resource consume -> logout -> restart -> relogin` hiện được đánh dấu trung thực là **`NOT TESTED`** (chờ người dùng vào test hoặc xác nhận).
- **Trạng thái server:** Đã dừng sạch (`0` process, cổng `25565` đóng), chờ xác nhận của chủ dự án.
