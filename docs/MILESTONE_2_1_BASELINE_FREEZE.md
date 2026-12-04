# MILESTONE 2.1 – BASELINE FREEZE
## ASHEN REALMS: THE ETERNAL TOWER

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.1 – Stat Foundation + Resource Foundation (SQLite Schema v2, Option A)  
**Thời điểm đóng băng:** `2026-12-02` (sau phiên kiểm chứng Client TEST D/E và tắt sạch `test_runtime_server` lúc `02:48:30`)

---

## F1. Project Baseline

| Thành phần | Giá trị đóng băng |
|---|---|
| Java | Java 21 — OpenJDK `21.0.13.1+2-LTS` (Eclipse Adoptium Temurin) |
| Paper Server | `1.21.4-232-12d8fe0 (MC: 1.21.4)`, Paper API `1.21.4-R0.1-SNAPSHOT` (`provided`) |
| Build Tool | Apache Maven `3.10.2` (`pom.xml` encoding `UTF-8`, `<release>21</release>`) |
| Plugin Coordinate & Version | `com.ashenrealms:AshenRPG:1.0.0-SNAPSHOT` |
| SQLite JDBC Driver | `org.xerial:sqlite-jdbc:3.49.1.0` (shaded trong JAR, loại trừ `slf4j-api`) |
| Test Framework | JUnit Jupiter `5.11.4` |
| SQLite Schema Version | `2` (`V1InitialSchemaMigration` + `V2CharacterResourcesMigration`) |
| Maven Build Status | `mvn clean test`: `110/110 PASS`; `mvn clean package`: `BUILD SUCCESS` |

---

## F2. Code Baseline

- **Trạng thái VCS / Git:** Workspace **chưa khởi tạo kho Git** (`NO_GIT_REPO`, không tồn tại `.git`). Toàn vẹn mã nguồn được neo bằng đường dẫn, kích thước byte, timestamp (`LastWriteTime`) và SHA-256 của từng file bên dưới.
- **Xác minh tính nhất quán với JAR candidate (`2026-12-02 02:31:54`):**
  - `src/main` (`54` files, mới nhất `ResourceRecoveryLog.java` lúc `2026-12-02 02:22:03`): **0** file sửa sau thời điểm build JAR.
  - `src/test` (`14` files, mới nhất `ResourcePostPatchSafetyTest.java` lúc `2026-12-02 02:23:05`): **0** file sửa sau thời điểm build JAR.
  - `pom.xml` (`2026-12-01 12:50:52`): **0** thay đổi sau build.

### Manifest SHA-256 các module Persistence, Stats, Character, Config & Blueprint

| File | Size (Bytes) | LastWriteTime | SHA-256 |
|---|---:|---|---|
| `src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java` | 32,576 | `2026-12-02 02:10:54` | `CB854E043CC90F6784B8ABA7E24CE31B2E447268C648F82A6E210E9EACFBDD6D` |
| `src/main/java/com/ashenrealms/rpg/database/CharacterRepository.java` | 12,623 | `2026-12-01 13:06:45` | `CF033BB28F39771E11A2FCB4828D35C63FB27CE57291B69200165BFBD1CDA435` |
| `src/main/java/com/ashenrealms/rpg/database/ResourceRepository.java` | 7,416 | `2026-12-01 22:35:34` | `C1DEB2D3E66CC798665520B9B4DAD874ED941EAB80184B4755712448A912FBB9` |
| `src/main/java/com/ashenrealms/rpg/database/MigrationRunner.java` | 4,331 | `2026-12-01 12:58:53` | `22AB649367B897F2B2F921B0629EAA2F570654F2FD1558E7ACC09F2958DDE906` |
| `src/main/java/com/ashenrealms/rpg/database/DatabaseMigration.java` | 760 | `2026-12-01 12:58:51` | `6241184A257564EB4FD78D0F3AF28AFC34DD67E28A4E52FB078EAACC223338C9` |
| `src/main/java/com/ashenrealms/rpg/database/ShutdownResult.java` | 749 | `2026-12-01 23:28:36` | `100CB9C138E61114E0A9AAA71B09AE23BA5F1A0EE26757CAAA3AB761AAE6CBF2` |
| `src/main/java/com/ashenrealms/rpg/database/V1InitialSchemaMigration.java` | 3,458 | `2026-12-01 12:58:52` | `3171D1D183A5D88CC9AB1B53E592FD3A71902E9DD05CDFC2122307357C1D3FDA` |
| `src/main/java/com/ashenrealms/rpg/database/V2CharacterResourcesMigration.java` | 1,415 | `2026-12-01 22:35:30` | `0CBEE2B2B54FC2C047AD41BF0A16C9624625BCBF10F2578A1DC78E335B573E85` |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceRecoveryLog.java` | 20,196 | `2026-12-02 02:22:03` | `7E46B0103D633994626157CD8EC10140DEFCF1CF9150429C4C3EC6D9B550CB06` |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceManager.java` | 47,486 | `2026-12-02 01:53:48` | `82F3E2943C6C76F74C974592EF9EBA9C3A1BE0C41F58631544FC622031D03F50` |
| `src/main/java/com/ashenrealms/rpg/resources/CharacterResources.java` | 8,683 | `2026-12-01 22:36:35` | `F6797F86C2C751E2D2E0794F15922D9E30B525193A2C5F8DACD055A98ADB470F` |
| `src/main/java/com/ashenrealms/rpg/resources/PendingRetryRecord.java` | 719 | `2026-12-01 23:30:51` | `0FA0F3D2A3F6BD41A8258E1E5FF896EBEF78BC7B12542189A08C659DC5C04D30` |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceChangeListener.java` | 631 | `2026-12-01 21:43:13` | `0F1E8301A154F13AC355449208CC5F134841715D5008515B9131611B244E6447` |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceMaxChangePolicy.java` | 1,112 | `2026-12-01 21:41:24` | `9E36810A57703A5031D4994C2FEDEE92B9D53FA8C55BB21E94F222B8BA06AA1E` |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceModifier.java` | 988 | `2026-12-01 21:41:30` | `5DD2A9F422D8CA85CBDB40ED6D6D87AA52DDB10AA2E35DDD5FC3C74CC00E767A` |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceOperationResult.java` | 741 | `2026-12-01 21:41:23` | `1CD4280BCD70160574893269AD23DF18576CA1161248F66FF6C933042C37E38D` |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceSnapshot.java` | 1,526 | `2026-12-01 21:43:11` | `E60A2AA77638A9C7AE20DDF8DE8397CFE046CBF6CF4A888119167AA39E259A54` |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceType.java` | 1,625 | `2026-12-01 21:41:22` | `91574DCC0D53599C26B4945683B476CCD801792004586A0707CEDAFC08ABE488` |
| `src/main/java/com/ashenrealms/rpg/resources/RetryPolicy.java` | 1,645 | `2026-12-01 23:30:50` | `FA3A322D28C4F5F23A0885DD7F2C08B44511B80A7DFC1A62C50DA57C7D9933A0` |
| `src/main/java/com/ashenrealms/rpg/resources/StoredResources.java` | 1,450 | `2026-12-01 22:35:32` | `40003F4F032FF0162EF280072F41099702DBA934475F8E40AADB0FCA64B540F6` |
| `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java` | 16,618 | `2026-12-02 01:52:29` | `84E59162A6BAFA523262B7E8019DA63584A33DD364B4CADFEBFE4829B9348883` |
| `src/main/java/com/ashenrealms/rpg/character/BasicStats.java` | 2,854 | `2026-12-01 12:59:30` | `45C0B35E28CFA887220FECCE8400568003E6D081164E1E95D1A309F24534C71C` |
| `src/main/java/com/ashenrealms/rpg/character/CharacterData.java` | 4,923 | `2026-12-01 12:58:55` | `51FC5F9BF9FD9A014455804943D0F3C5246E18FC1E1FA245125A0F8F0ABB5AD5` |
| `src/main/java/com/ashenrealms/rpg/character/ProgressionRuleConfig.java` | 2,348 | `2026-12-01 12:58:57` | `2BAA6AF7B2B9534067522CD7A433EBD084336FE96FA4B2773988C2ADAFA40367` |
| `src/main/java/com/ashenrealms/rpg/character/SelectionResult.java` | 1,173 | `2026-12-01 12:59:32` | `0E1F2F6539FDDF7754CE7DA9EE08CF355120EDE1439DD3969689E3E6B55B74DB` |
| `src/main/java/com/ashenrealms/rpg/stats/StatManager.java` | 7,662 | `2026-12-01 21:42:43` | `243CF16DCDBA589C26D6683CD4EDBE7AE90D116A92B046C5F0F5C529ABE70C50` |
| `src/main/java/com/ashenrealms/rpg/stats/StatConfig.java` | 9,786 | `2026-12-01 22:37:19` | `2C9929038D1527C5634B6EA34992DCDA3BF59D2445E8482563CAFCFA98375006` |
| `src/main/java/com/ashenrealms/rpg/stats/CharacterStats.java` | 8,209 | `2026-12-01 21:42:03` | `CC8AED5548E4990053A839EEDDE70B82DC006A74D0C418778FEEEFEFD77F118F` |
| `src/main/java/com/ashenrealms/rpg/stats/BaseStats.java` | 2,320 | `2026-12-01 21:42:01` | `AEA22EFAC8805FFB80BE63A84B76C53E2D497A976C20441EE14627D7BEB76C13` |
| `src/main/java/com/ashenrealms/rpg/stats/RaceModifierRegistry.java` | 8,582 | `2026-12-01 21:42:41` | `DADA5F7CD32FE558C8D3E524263C5589B204F343A87A5E5F84B5E78171D814A1` |
| `src/main/java/com/ashenrealms/rpg/stats/ClassModifierRegistry.java` | 7,622 | `2026-12-01 21:42:42` | `4C2B95C307F17CC2F2B55C6B031B862692D3283426EC48C462F40AAD5F9475B6` |
| `src/main/resources/config.yml` | 496 | — | `7EB684D82CA5E1E3C99C95394A96E4896C392D8D2B59E1811E7CA7CE41D26516` |
| `src/main/resources/plugin.yml` | 820 | — | `ACF568B373D5C151AE3050B068BA4005CB125CED9A2AC21D7181684828BECDBE` |
| `src/main/resources/config/stats.yml` | 1,482 | — | `D45107C64124F0F20E40AE157F69C55F50F20D8F0CE8F97F003DDBE82C9267B0` |
| `src/main/resources/config/races.yml` | 1,661 | — | `17CBE4B4CB29E243FAE371E270C678000110887B2E7221C9172D43998B58E00F` |
| `src/main/resources/config/classes.yml` | 1,170 | — | `B8A42BD58815F1015E4A2802F1E65ED98E1437E5C09F860A84FDF83351B3A96E` |
| `MASTER_BLUEPRINT.md` | 27,974 | — | `34DE40C1DD923F154863854E2E143FFF7B7A4DA93CC143FD54E246029C1E9AE1` |

---

## F3. Artifact Baseline

- **Production Candidate JAR (`target/AshenRPG.jar`):**
  - **Size:** `14,509,381 bytes`
  - **Build Timestamp:** `2026-12-02 02:31:54`
  - **SHA-256:** `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E`
  - **Nội dung đóng gói:** `307` entries, `70` plugin classes (`com/ashenrealms/...`), có `org/sqlite/JDBC.class` + `55` thư viện native (`org/sqlite/native/`), `0` dependency bị shade nhầm (`io/papermc/`, `org/bukkit/`, `net/kyori/`, `com/destroystokyo/`).
  - **Bản sao tại môi trường test (`test_runtime_server/plugins/AshenRPG.jar`):** `14,509,381 bytes`, SHA-256 `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` (khớp tuyệt đối).
- **Live JAR Reference (`server/plugins/AshenRPG.jar` — chưa thay thế):**
  - **Size:** `14,473,968 bytes`
  - **LastWriteTime:** `2026-12-01 22:40:11`
  - **SHA-256:** `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`

---

## F4. Test Baseline

- **Automated Unit & Integration Suite:** **`110/110`** PASS (`mvn clean test`, `mvn clean package`) qua `13` test classes (bao gồm `33/33` trong `ResourcePostPatchSafetyTest` + helper 2-JVM `RecoveryLockHelperMain.java`).
- **Flakiness Verification:** **`3/3`** lượt chạy lặp liên tiếp (`-Dtest=ResourcePostPatchSafetyTest,ResourcePersistenceStabilityTest test`) đạt PASS.
- **OS FileLock Contention Tests:** Same-JVM `OverlappingFileLockException` và cross-process 2-JVM `tryLock() == null` đều PASS fail-closed.
- **Paper 1.21.4 Runtime Test:** **`3/3`** chu kỳ startup/shutdown độc lập trên `test_runtime_server` (`127.0.0.1:25566`) đạt PASS (`0` exception, `0` leak).
- **Client TEST D (Resource Restore):** PASS với client `Admin` (`40c73079-eb42-3445-9f3c-c31a5964a44a`), khôi phục chính xác qua consume/restore, logout/reconnect và graceful restart.
- **Client TEST E (Multi-player Isolation):** PASS đồng thời với `Admin` (`40c73079...`) và `Test1` (`4ce4a7ff...`), `0` cross-player contamination qua thay đổi độc lập, logout/reconnect khi client kia online và graceful restart.

---

## F5. Database Baseline

- **Schema Version:** `2` (`V1InitialSchemaMigration` + `V2CharacterResourcesMigration`).
- **Danh sách bảng (`6` tables trong `test_runtime_server/plugins/AshenRPG/ashen_realms.db`):**
  1. `players` (`2` rows)
  2. `player_floors` (`2` rows)
  3. `character_resources` (`2` rows)
  4. `item_instances` (`0` rows)
  5. `auction_listings` (`0` rows)
  6. `schema_migrations` (`2` rows: v1 & v2)
- **Integrity Status:** `PRAGMA integrity_check = ok`, `LOCK_EXISTS=False`, `WAL_EXISTS=False`, `REC_EXISTS=False`.
- **Phân biệt Snapshot Lịch Sử vs Trạng Thái Sau Client Test:**
  - *Pre-client backup (`backups/test_runtime_pre_client/ashen_realms.db` — sau 3 chu kỳ server-only, `players = 0`):* `61,440 bytes`, SHA-256 `ECE6A54551FF11C3A9236E9D04E5DADC04C8CBF2DB27CD9EAF0D33D7043930C1`.
  - *Post-TEST D/E baseline (`test_runtime_server/plugins/AshenRPG/ashen_realms.db`, `LastWriteTime = 2026-12-02 02:48:30`):* `61,440 bytes`, SHA-256 `796D227612C2B52CD464F25B75A98EAD2F4318838DDE86973D9050C78C317F0C`:
    - `Admin` (`40c73079-eb42-3445-9f3c-c31a5964a44a`, `drakari`, `class = NULL`, `level = 1`): `HP 65.0 / MP 35.0 / STA 80.0 / Poise 35.0`
    - `Test1` (`4ce4a7ff-f9e7-32af-9c15-ad176dbecf5a`, `umbrakin`, `class = NULL`, `level = 1`): `HP 45.0 / MP 20.0 / STA 55.0 / Poise 20.0`

---

## F6. Operational Restrictions

1. Candidate JAR (`target/AshenRPG.jar`, SHA-256 `A824B8CD...34DB3E`) **chưa được deploy**; mọi thao tác deploy lên `server/` đòi hỏi quy trình bảo trì và phê duyệt riêng của chủ dự án.
2. Live server (`server/`) tiếp tục vận hành trên JAR cũ (`00762C3F...24EDF2`) và live `ashen_realms.db` hiện hữu; không tự động copy, restart hoặc reload live server.
3. Tuyệt đối **không chạy migration ngoài kế hoạch** hoặc chỉnh sửa trực tiếp dữ liệu SQLite bằng tay trên môi trường live.
4. Tuyệt đối **không thay đổi schema v2** (thêm/xóa/sửa cột hoặc bảng) nếu chưa có thiết kế và phê duyệt chính thức.

---

## F7. Change Control

Mọi thay đổi phát sinh sau khi đóng băng baseline **Milestone 2.1** bắt buộc phải tuân thủ:

1. **Có task hoặc milestone riêng** được phê duyệt rõ phạm vi trước khi chỉnh sửa mã nguồn hoặc YAML config.
2. **Đầy đủ regression tests** (duy trì hoặc mở rộng từ nền `110/110` tests + kiểm chứng runtime độc lập trên `test_runtime_server`).
3. **Đánh giá tương thích schema:** Nếu giữ nguyên schema v2 phải chứng minh backward-compatible; nếu nâng lên `v3+` phải có `DatabaseMigration` idempotent (`IF NOT EXISTS` / `ALTER` an toàn, không mất dữ liệu cũ).
4. **Kế hoạch rollback rõ ràng** cho bất kỳ thay đổi nào tác động tới `database/`, `resources/`, `character/`, hoặc `ashen_realms.db` (backup DB trước khi migrate và giữ JAR baseline `A824B8CD...34DB3E` để khôi phục khi cần).
