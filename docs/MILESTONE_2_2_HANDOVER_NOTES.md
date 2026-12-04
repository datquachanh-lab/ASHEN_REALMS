# MILESTONE 2.2 – HANDOVER NOTES
## ASHEN REALMS: THE ETERNAL TOWER

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Giai đoạn chuyển tiếp:** Milestone 2.1 (Stat & Resource Foundation) → Milestone 2.2+ (Combat, Skills, Dodge & Death Penalty)  
**Ngày bàn giao:** 2026-12-02  
**Nguyên tắc:** Tài liệu chuẩn bị bàn giao chỉ đọc; **chưa triển khai bất kỳ thay đổi M2.2 nào**. Mọi mục tiêu M2.2 dựa trực tiếp trên [MASTER_BLUEPRINT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/MASTER_BLUEPRINT.md) và [DEVELOPMENT_ROADMAP.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/DEVELOPMENT_ROADMAP.md).

---

## 1. M2.1 Completed Foundation

Milestone 2.1 đã hoàn tất và được kiểm chứng ở cả mức unit/integration (`110/110`), kiểm chứng OS `FileLock` 2-JVM, và Paper `1.21.4` runtime + 2 client thực (**TEST D**, **TEST E**):
- **Stat Foundation (`stats/`):** 9 chỉ số (`STR`, `INT`, `VIT`, `AGI`, `DEX`, `WIS`, `DEF`, `CRIT`, `RES`), `BaseStats`, `CharacterStats`, `StatModifier` (flat → percent, khử trùng theo ID), `RaceModifierRegistry` (`config/races.yml`), `ClassModifierRegistry` (`config/classes.yml`), `StatManager`, `StatConfig` (`config/stats.yml`).
- **Resource Foundation (`resources/`):** 4 tài nguyên (`HP`, `MP`, `STA`, `POISE`), `CharacterResources`, `ResourceManager` theo mô hình **Option A** (async dirty-state persistence, `dirty-save-interval: 30s`), chính sách `CLAMP_CURRENT` khi max resource thay đổi, chống stale-save bằng `sessionEpoch` + monotonic snapshot version.
- **Database Lifecycle Hardening (`D1`):** `DatabaseManager` quản lý single-owner `.lock` OS-level + JVM registry, `Throwable` cleanup trong `initialize()`, interrupt-safe `shutdownWithFlush()`, và deferred close an toàn khi worker đang bận.
- **Recovery Log Durability (`C1` & `C1-F2`):** `ResourceRecoveryLog` + `pendingRetrySaves` bảo đảm durability-before-eviction, checksum CRC32 từng dòng, poisoned fail-closed khi append + rollback cùng lỗi, đồng bộ 2 tầng (canonical path `ReentrantLock` + `FileChannel.tryLock()`).

---

## 2. Persistence & Core API Contracts Hiện Tại

*(Các chữ ký public trích trực tiếp từ mã nguồn baseline M2.1 — `target/AshenRPG.jar` SHA-256 `A824B8CD...34DB3E`)*

### `DatabaseManager` (`com.ashenrealms.rpg.database.DatabaseManager`)
- Lifecycle: `initialize()`, `shutdownWithFlush(BooleanSupplier preCloseFlush)`, `shutdown()`, `getAppliedSchemaVersion()`
- Execution:
  - `<T> CompletableFuture<T> supplyAsync(SqlFunction<Connection, T> work)` — chạy trên `ashen-db-worker` đơn luồng.
  - `CompletableFuture<Void> runAsync(SqlConsumer<Connection> work)`
  - `<T> T executeSync(SqlFunction<Connection, T> work)` / `executeSyncWithTimeout(work, timeoutMillis)` — chỉ dùng trong phạm vi shutdown/blocking an toàn, **không gọi trên Main Thread khi server đang hoạt động bình thường**.
- Trạng thái: `isInitialized()`, `isShuttingDown()`, `isConnectionClosed()`, `isOwnershipHeld()`, `isCloseRequested()`, `getShutdownLockTimeoutMillis()`.

### `ResourceRepository` (`com.ashenrealms.rpg.database.ResourceRepository`)
- `Optional<StoredResources> findByUuid(Connection, UUID)`
- `boolean characterExists(Connection, UUID)`
- `void upsert(Connection, StoredResources)`
- `int upsertBatch(Connection, Collection<StoredResources>)`
- `boolean deleteByUuid(Connection, UUID)`

### `ResourceManager` (`com.ashenrealms.rpg.resources.ResourceManager`)
- Session & Load: `loadOrInitializeAsync(UUID, CharacterStats, ...)` / `initializeOrSync(UUID, CharacterStats)` / `markPersistedAndSaveAsync(UUID, CharacterStats)` / `syncMaxResources(UUID, CharacterStats)` / `unloadAndSaveAsync(UUID)`
- Runtime Resource Operations (in-memory, thread-safe trên `ManagedEntry`):
  - `double getCurrent(UUID, ResourceType)`, `double getMax(UUID, ResourceType)`
  - `ResourceOperationResult consume(UUID, ResourceType, double amount)`
  - `ResourceOperationResult restore(UUID, ResourceType, double amount)`
  - `ResourceOperationResult setMax(UUID, ResourceType, double newMax)`
  - `Optional<ResourceSnapshot> getSnapshot(UUID)`, `Optional<CharacterResources> getResources(UUID)`
  - `void registerListener(ResourceChangeListener listener)` *(gọi SAU khi thoát `synchronized (ManagedEntry)`)*
- Persistence & Retry State:
  - `CompletableFuture<Boolean> savePlayerAsync(UUID)` / `CompletableFuture<Integer> flushDirtyAsync()` / `boolean saveAllBlocking()`
  - `boolean isDirty(UUID)`, `boolean hasPendingRetry(UUID)`, `boolean isPendingRetryExhausted(UUID)`, `Optional<PendingRetryRecord> getPendingRetry(UUID)`

### `ResourceRecoveryLog` (`com.ashenrealms.rpg.resources.ResourceRecoveryLog`)
- `boolean recordFailure(...)`, `boolean verifyAndClearPoisonIfFileIntact()`, `static boolean verifyRecordLine(String)`
- `boolean isPoisoned()`, `String getPoisonReason()`, `String getCanonicalPathKey()`, `Path getRecoveryFile()`

### `StatManager` (`com.ashenrealms.rpg.stats.StatManager`)
- `CharacterStats recalculate(CharacterData)`, `CharacterStats getOrCalculate(CharacterData)`, `Optional<CharacterStats> getStats(UUID)`
- `void addCustomModifier(UUID, StatModifier)`, `boolean removeCustomModifier(UUID, String modifierId)`
- `void addCustomResourceModifier(UUID, ResourceModifier)`, `boolean removeCustomResourceModifier(UUID, String modifierId)`
- `void registerProvider(StatModifierProvider)`, `void registerListener(StatChangeListener)`, `void invalidate(UUID)`

### `CharacterManager` (`com.ashenrealms.rpg.character.CharacterManager`)
- `CompletableFuture<Optional<CharacterData>> loadPlayer(UUID, String username)` / `unloadPlayer(UUID)`
- `Optional<CharacterData> getCached(UUID)` / `CompletableFuture<Optional<CharacterData>> findCharacter(UUID)`
- `selectRace(...)`, `selectClass(...)`, `setTutorialCompleted(...)`, `adminSetRace(...)`, `adminSetClass(...)`, `adminSetLevel(...)`, `adminResetCharacter(...)`, `saveAllBlocking()`, `computeBasicStats(CharacterData)`

---

## 3. Database Schema v2

Database hiện tại (`ashen_realms.db`) gồm **6 bảng** với `schema_version = 2`:
1. `schema_migrations` (`version`, `description`, `applied_at`) — đã áp dụng `v1` và `v2`.
2. `players` (`uuid` PK, `username`, `race`, `player_class`, `level`, `xp`, `current_floor`, `gold`, `guild_id`, `tutorial_completed`, `created_at`, `updated_at`) + `idx_players_username`.
3. `player_floors` (`uuid` PK FK→`players.uuid`, `unlocked_floors`, `obtained_seals`, `completed_quests`, `faction_rep`).
4. `character_resources` (thêm tại `V2CharacterResourcesMigration`):
   ```sql
   CREATE TABLE IF NOT EXISTS character_resources (
       uuid TEXT PRIMARY KEY NOT NULL,
       current_hp REAL NOT NULL,
       current_mp REAL NOT NULL,
       current_sta REAL NOT NULL,
       current_poise REAL NOT NULL,
       updated_at INTEGER NOT NULL,
       FOREIGN KEY (uuid) REFERENCES players(uuid) ON DELETE CASCADE
   )
   ```
5. `item_instances` (`instance_id` PK, `owner_uuid`, `template_id`, `rarity`, `enhancement_level`, `unlocked_sockets`, `broken_sockets`, `socketed_runes`) + `idx_item_instances_owner`.
6. `auction_listings` (`listing_id` PK, `seller_uuid`, `item_instance_id`, `price`, `created_at`) + `idx_auction_seller`.

---

## 4. Resource Lifecycle Assumptions

- **Dirty-state periodic flush (Option A):** Mọi thay đổi `consume`/`restore` cập nhật trong RAM ngay lập tức và đánh dấu dirty; scheduler Paper chạy `flushDirtyAsync()` mỗi `30s` (`dirty-save-interval-seconds` trong `config/stats.yml`). Không ghi SQLite theo từng tick.
- **`CLAMP_CURRENT` mặc định:** Khi tăng `max` (hoặc recalculate khi login/reload), `current` được giữ nguyên và chỉ clamp xuống `newMax` nếu `newMax` giảm — **không auto-heal đầy HP/MP/STA/Poise**.
- **Chưa có vòng lặp hồi phục thụ động (Regeneration):** M2.1 chưa triển khai task hồi phục `HP`, `MP`, `STA`, `Poise` theo thời gian.
- **Retry & Dead-letter:** Khi lưu SQLite lỗi, snapshot giữ trong `pendingRetrySaves`; chỉ sau khi cạn retry và ghi đĩa `resource_recovery.log` + `force(true)` thành công mới evict khỏi RAM.
- **Chưa có auto-replay `resource_recovery.log` khi startup:** Bản ghi dead-letter có CRC32 nhưng vẫn cần replay/kiểm tra thủ công; không tự động ghi đè SQLite khi khởi động.

---

## 5. Modules Affected by Milestone 2.2

Theo [MASTER_BLUEPRINT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/MASTER_BLUEPRINT.md) (Phần II.2–II.5, Phần VI, Phần VIII – Milestone 2) và [DEVELOPMENT_ROADMAP.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/docs/DEVELOPMENT_ROADMAP.md), phạm vi M2.2 gồm:
1. **`stats/DamageCalculator.java` (Mới):** Tính sát thương RPG độc lập với Minecraft Vanilla theo công thức `Damage = B × (1 + S × R) × M × C` (`B`: sát thương cơ bản kỹ năng; `S`: chỉ số nhân vật; `R`: hệ số scale theo chỉ số; `M`: hệ số kỹ năng; `C`: hệ số giảm trừ bởi `DEF` hoặc `RES`).
2. **Package `combat/` (Mới theo Phần VI):**
   - `Skill.java`, `SkillManager.java`, `SkillExecutor.java`, `CooldownManager.java` (Hotbar 1–7: Slot 1 vũ khí chính chuột trái, Slots 2–5 Skill 1–4, Slot 6 Kỹ năng chủng tộc, Slot 7 Ultimate; hỗ trợ 4 Class và 7 chủng tộc).
   - `DodgeListener.java` (Shift / F, lướt theo hướng nhìn, tiêu hao `STA`, `0.4s` i-frames, cooldown chống spam).
   - `DeathPenaltyListener.java` (mất `10%` XP cấp hiện tại, không tụt cấp, giảm độ bền trang bị, hồi sinh tại Sanctuary tầng hiện tại).
3. **Cấu hình mới (theo Phần IX.2):** `src/main/resources/config/skills.yml` (và bổ sung thông số cho `stats.yml` nếu được phê duyệt).
4. **Điểm tích hợp vào M2.1 hiện có:** `AshenRPG.java`, `StatManager.java`, `ResourceManager.java` (gọi `consume`/`restore` cho HP/MP/STA/Poise), `CharacterManager.java` (trừ 10% XP hiện tại và lưu bền vững), `PlayerConnectionListener.java` / `AshenCommand.java`.

---

## 6. Compatibility Constraints

1. **Giữ tương thích SQLite Schema v2:** Không phá vỡ dữ liệu `players`, `player_floors`, `character_resources` đã tạo ở M1/M2.1. Nếu M2.2 phát sinh dữ liệu lưu mới (ví dụ slot kỹ năng hoặc trạng thái cần persist), phải có `V3...Migration` idempotent và kế hoạch rollback.
2. **Không I/O SQLite nặng trên Main Thread:** `DamageCalculator`, `SkillExecutor`, `DodgeListener`, `DeathPenaltyListener` chỉ đọc từ cache RAM (`StatManager`, `ResourceManager`, `CharacterManager`); mọi ghi DB phải đi qua async worker hoặc dirty flush.
3. **Giữ nguyên Lock Ordering DAG:** Tuyệt đối không tạo chu trình khóa mới lồng `ResourceChangeListener` hay Bukkit API vào bên trong `DatabaseManager.connectionLock`, `ResourceManager.deadLetterExportLock`, hoặc `ResourceRecoveryLog.pathLock`.
4. **Tách biệt thuần Java cho tầng Persistence:** Không import `org.bukkit` / `io.papermc` vào `database/` hoặc `resources/`.
5. **Định danh theo UUID:** Toàn bộ combat/cooldown/dodge/death penalty phải keyed theo `UUID` và xử lý sạch khi player disconnect (`unloadPlayer` / `unloadAndSaveAsync`) để tránh memory leak và cross-player contamination.

---

## 7. Open Decisions Required Before M2.2 Implementation

Các điểm sau **chưa được quy định chi tiết bằng con số cụ thể trong `MASTER_BLUEPRINT.md`** và cần chủ dự án chốt trước khi viết code M2.2:

1. **Phê duyệt các giá trị `TODO/UNCONFIGURED` trong YAML M2.1:**
   - `config/stats.yml`: `base-stats`, `base-resources`, và các hệ số `scaling` (`per-level-stat-growth`, `vit-to-hp`, `wis-to-mp`, `agi-to-sta`, `def-to-poise` hiện đều bằng `0.0`).
   - `config/races.yml`: Xác nhận danh sách "chỉ số phụ" cho Human (`def`, `crit`, `res` `+3%`).
   - `config/classes.yml`: Chốt modifier cụ thể cho 4 Class (`Vanguard`, `Arcanist`, `Ranger`, `Warden`, hiện đều để `{}`).
2. **Tham số công thức `DamageCalculator` (`Damage = B × (1 + S × R) × M × C`):**
   - Cách ánh xạ từng loại kỹ năng / đòn đánh với chỉ số `S` (`STR`, `INT`, `DEX`), giá trị `R`, hàm tính `C` từ `DEF` / `RES`, hệ số nhân khi nổ `CRIT`, và quy chuẩn bridge HP Vanilla ↔ RPG `HP` (hiển thị tim Vanilla hoặc ActionBar/BossBar).
3. **Tham số `DodgeListener` & Hồi phục tài nguyên:**
   - Lượng `STA` tiêu hao mỗi lần Dodge, cooldown Dodge, cường độ vận tốc dash, và tốc độ hồi thụ động (`HP`, `MP`, `STA`, `Poise`) nếu có ở M2.2.
4. **Thiết kế chi tiết 4 Class Skills, 7 Racial Skills & Ultimates (`config/skills.yml`):**
   - Cost (`MP`/`STA`), cooldown, phạm vi, sát thương `B`/`M`, hiệu ứng khống chế/giảm sát thương/hồi phục cụ thể cho từng kỹ năng (Blueprint hiện mới nêu tên và vai trò).
   - Cơ chế bảo vệ Hotbar 1–7 (lock slot vs item kích hoạt chuột phải) và tương tác với tay trái/Shift để không xung đột với Dodge (`Shift` / `F`).
5. **Xử lý phụ thuộc chéo Milestone trong `DeathPenaltyListener`:**
   - *Giảm độ bền trang bị:* `RPGItem` thuộc **Milestone 3** chưa tồn tại — M2.2 tạm áp dụng cho trang bị Vanilla hay để hook interface chờ M3?
   - *Hồi sinh tại Sanctuary của tầng hiện tại:* `FloorManager` & Sanctuary thuộc **Milestone 5** chưa tồn tại — M2.2 dùng spawn config tạm cho Tầng 1 / world spawn hay chờ định nghĩa tọa độ tạm?
   - *Trạng thái tài nguyên sau hồi sinh:* Sau khi chết, `HP/MP/STA/Poise` hồi đầy 100% hay theo tỷ lệ cấu hình?
6. **Phân tách triển khai & Rollout Live:**
   - Có deploy candidate JAR M2.1 (`A824B8CD...34DB3E`) lên live `server/` trước khi bắt đầu M2.2 không?
   - Có chia M2.2 thành các gói nhỏ (ví dụ M2.2a Damage + Dodge + Death Penalty; M2.2b Skill Hotbar & Class/Race Skills) để kiểm thử từng phần hay làm trọn gói?

---

## 8. Suggested Pre-Implementation Audit

Trước khi viết code M2.2, nên rà soát ngắn:
1. Kiểm tra đường dẫn cập nhật & lưu **XP / Level** trong `CharacterManager` và `CharacterRepository` để bảo đảm `DeathPenaltyListener` trừ đúng 10% XP cấp hiện tại không tụt cấp và đồng bộ bất đồng bộ xuống SQLite an toàn.
2. Đánh giá tần suất ghi dirty resource khi chiến đấu liên tục (HP/STA/MP thay đổi liên tục) và hiệu năng sync HUD (`ResourceChangeListener`) trên Main Thread.
3. Rà soát khả năng giải phóng `CooldownManager` / state combat trong `PlayerQuitEvent` theo đúng chuẩn lifecycle của M2.1.
4. Xem xét có cần gộp xử lý các backlog mức thấp (`B2`, `E1`, `E2`, `A3`, `G1`, `G2`) hay giữ tách biệt khỏi M2.2.
