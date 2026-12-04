# MILESTONE 2.1 – STAT FOUNDATION ARCHITECTURE & DESIGN

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Phạm vi:** Milestone 2.1 – Stat & Resource Foundation + Option A SQLite Resource Persistence  
**Trạng thái Schema SQLite:** `version 2` (migration `v1 -> v2` bổ sung bảng `character_resources`, giữ nguyên dữ liệu M1)  

---

## 1. Phase 1 – Tóm tắt Audit kiến trúc trước triển khai

- **Hệ thống Milestone 1 đang hoạt động (`16/16` Paper Acceptance PASS):**
  - `DatabaseManager` (`ashen-db-worker`), `MigrationRunner`, `V1InitialSchemaMigration`, `CharacterRepository`, `CharacterData`, `CharacterManager`, `Race` (7 chủng tộc), `PlayerClass` (4 Class), `GuiManager`, `RaceSelectionGui`, `ClassSelectionGui`, `GuiListener`, `PlayerConnectionListener`, `AshenCommand`.
- **Tái sử dụng:** Giữ nguyên toàn bộ `CharacterData`, `CharacterRepository`, `Race`, `PlayerClass` và `BasicStats` (lùi về làm fallback nhẹ trong `AshenCommand` khi không truyền `StatManager`). Không tạo nguồn dữ liệu nhân vật thứ hai.
- **Tác động Database (Option A – Official Decision):** Áp dụng migration schema **v2** (`V2CharacterResourcesMigration`) bổ sung bảng `character_resources` lưu `current_hp`, `current_mp`, `current_sta`, `current_poise` và `updated_at` theo khóa chính `uuid` (`FOREIGN KEY (uuid) REFERENCES players(uuid) ON DELETE CASCADE`). Không xóa, reset hoặc sửa các bảng/bản ghi Milestone 1. Toàn bộ 9 chỉ số và Max Resource vẫn được tính tất định từ `CharacterData` + YAML configs (`config/stats.yml`, `config/races.yml`, `config/classes.yml`) + runtime modifiers.
- **Khoảng trống trong `MASTER_BLUEPRINT.md` được đánh dấu `TODO/UNCONFIGURED`:**
  1. Giá trị nền cấp 1 của 9 chỉ số (`STR..RES`) và 4 tài nguyên (`HP..Poise`), cùng hệ số tăng theo cấp (`per-level-stat-growth`) và scale từ chỉ số sang tài nguyên (`vit-to-hp`, `wis-to-mp`, `agi-to-sta`, `def-to-poise`).
  2. Tập hợp cụ thể cho nội tại Human `+3% chỉ số phụ` (hiện cấu hình tạm là `DEF, CRIT, RES` trong `config/races.yml`, cần xác nhận).
  3. Hệ số số học cộng thêm của 4 Class (`Vanguard`, `Arcanist`, `Ranger`, `Warden`) — Blueprint mới nêu nhóm chỉ số chính chứ chưa nêu con số, nên giữ `0.0` trong `config/classes.yml`.
  4. Nội tại chiến đấu/di chuyển ngoài 9 chỉ số chính (`Dwarf` tốc chạy, `Drakari` +4% Fire DMG / -3% Frost RES, `Beastfolk` +4% Move Speed, `Umbrakin` +4% Dodge / -3% Healing Received, `Seraphim` -3% CRIT DMG) — ghi chú để dùng ở M2.2+.

---

## 2. Cấu trúc Package & Danh sách File

### File cấu hình mới
- `src/main/resources/config/stats.yml`
- `src/main/resources/config/races.yml`
- `src/main/resources/config/classes.yml`

### Package mới: `com.ashenrealms.rpg.stats`
- `StatType.java` — Enum 9 chỉ số (`STR`, `INT`, `VIT`, `AGI`, `DEX`, `WIS`, `DEF`, `CRIT`, `RES`) kèm biên hợp lệ (`CRIT` giới hạn `[0, 100]`).
- `ModifierOperation.java` — `FLAT`, `PERCENT`.
- `StatModifierSource.java` — `BASE`, `RACE`, `CLASS`, `EQUIPMENT`, `BUFF`, `DEBUFF`, `ADMIN`.
- `StatModifier.java` — Record bất biến `(id, source, statType, operation, value)` kiểm tra `Double.isFinite`.
- `BaseStats.java` — Container bất biến cho 9 chỉ số nền.
- `CharacterStats.java` — Snapshot kết quả tính chỉ số nền, danh sách modifier đã khử trùng, 9 chỉ số cuối và Max Resource của 4 tài nguyên.
- `StatConfig.java` — Đọc & validate `config/stats.yml`, fallback an toàn khi cấu hình lỗi.
- `RaceModifierRegistry.java` — Đọc & validate `config/races.yml`, quản lý tập trung modifier của 7 Race.
- `ClassModifierRegistry.java` — Đọc & validate `config/classes.yml`, quản lý tập trung modifier của 4 Class.
- `StatModifierProvider.java` — Interface mở rộng cho Equipment / Buff / Debuff ở Milestone sau.
- `StatChangeListener.java` — Observer read-only cho HUD / ASHEN GUARD.
- `StatManager.java` — Đầu mối tính toán, cache và quản lý modifier theo `UUID` (thread-safe, không gọi Bukkit API).

### Package `com.ashenrealms.rpg.database` & `com.ashenrealms.rpg.resources` (bổ sung Option A)
- `V2CharacterResourcesMigration.java` — Migration v2 tạo `character_resources` an toàn với `CREATE TABLE IF NOT EXISTS`.
- `ResourceRepository.java` — DAO JDBC dùng `PreparedStatement` + transaction rõ ràng (`findByUuid`, `characterExists`, `upsert`, `upsertBatch`, `deleteByUuid`), đọc cột an toàn chống `NULL`/text corrupt.
- `StoredResources.java` — Record bất biến đại diện dòng dữ liệu SQLite `(uuid, currentHp, currentMp, currentSta, currentPoise, updatedAt)`.
- `ResourceType.java` — Enum 4 tài nguyên (`HP`, `MP`, `STA`, `POISE`).
- `ResourceOperationResult.java` — `SUCCESS`, `INSUFFICIENT_RESOURCE`, `INVALID_AMOUNT`, `RESOURCE_NOT_FOUND`, `ALREADY_FULL`.
- `ResourceMaxChangePolicy.java` — `CLAMP_CURRENT` (mặc định) và `PRESERVE_RATIO`.
- `ResourceModifier.java` — Record bất biến cho modifier tác động Max Resource.
- `ResourceSnapshot.java` — Snapshot read-only `(current, max)` cho 4 tài nguyên.
- `CharacterResources.java` — Container thread-safe cho 4 tài nguyên của một nhân vật (`0 <= current <= max`), có `fromStored(...)` sanitize giá trị lỗi/âm/vô cực/`NaN`.
- `ResourceChangeListener.java` — Observer read-only (`onResourceConsumed`, `onResourceRestored`, `onResourceMaxUpdated`) sẵn sàng cho ASHEN GUARD.
- `ResourceManager.java` — Quản lý vòng đời tài nguyên, tải/lưu bất đồng bộ trên `ashen-db-worker`, theo dõi dirty-state, lưu định kỳ không block Main Thread, retry khi DB lỗi và chống ghi đè stale snapshot.

### File hiện có được cập nhật tích hợp
- `DatabaseManager.java` — Cung cấp `defaultMigrations()` gồm `v1` + `v2`.
- `StatConfig.java` & `config/stats.yml` — Thêm `resource-persistence.dirty-save-interval-seconds` (mặc định `30s`, biên `[5..3600]`, giữ tương thích ngược khi key chưa có trong file server).
- `AshenRPG.java` — Khởi tạo `ResourceRepository` & `ResourceManager`, đặt lịch flush dirty định kỳ mỗi `dirty-save-interval-seconds`, flush đồng bộ khi `onDisable()`.
- `PlayerConnectionListener.java` — Chain `loadPlayer` -> tính `CharacterStats` -> `loadOrInitializeAsync` trước khi về Main Thread; khi quit gọi `unloadAndSaveAsync`.
- `GuiManager.java` — Gọi `markPersistedAndSaveAsync` ngay sau khi người chơi chọn Race lần đầu; sync & lưu nếu bị clamp khi chọn Class.
- `AshenCommand.java` & `MessageUtils.java` — `/ashen admin info` đọc thêm snapshot SQLite cho nhân vật offline; thêm lệnh test `/ashen admin resource <player> <consume|restore> <hp|mp|sta|poise> <amount>` (quyền `ashenrpg.admin`).

---

## 3. Schema v2, Vòng đời & Đảm bảo Bền vững Tài nguyên (Option A)

### Schema SQLite v2 (`character_resources`)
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

### Vòng đời Tài nguyên & Chính sách `CLAMP_CURRENT`
1. **Nhân vật chưa chọn Race:** Chưa có dòng trong `players`, `loadOrInitializeAsync(..., false)` chỉ giữ trong RAM (không upsert để tránh lỗi FK). Ngay khi chọn Race (`GuiManager` hoặc `/ashen admin setrace`), `markPersistedAndSaveAsync` lưu bản ghi đầu tiên xuống `character_resources`.
2. **Nhân vật cũ từ M1 hoặc lần đầu có bảng v2:** Nếu chưa có dòng trong `character_resources`, `loadOrInitializeAsync(..., true)` khởi tạo theo Max Resource hợp lệ và lưu bản ghi đầu xuống SQLite trên `ashen-db-worker`.
3. **Đăng nhập lại:** Nạp chính xác 4 giá trị `current` từ `character_resources` (hoặc `pendingRetrySaves` nếu lần lưu khi logout trước đó bị lỗi DB), không tự hồi đầy khi login/reload/restart.
4. **Thay đổi Maximum (`CLAMP_CURRENT`):** Tăng max giữ nguyên `current`; giảm max cắt `current = min(current, newMax)` và đánh dấu dirty để lưu.
5. **Sanitize dữ liệu hỏng:** `CharacterResources.fromStored` kẹp giá trị âm/`-Infinity` về `0.0`, vượt max/`+Infinity` về `max`, và khôi phục `NaN`/text hỏng về `max` kèm log cảnh báo + đánh dấu dirty để tự sửa trong SQLite.

### Đảm bảo Thread-safety & Chống mất/ghi đè dữ liệu
- Toàn bộ I/O SQLite chạy trên single-thread `ashen-db-worker` với `PreparedStatement` + explicit transaction; không gọi Bukkit API từ worker thread và không block Paper Main Thread (chỉ flush đồng bộ một lần trong `onDisable` sau khi worker đã drain).
- Không bao giờ ghi SQLite mỗi tick: chỉ flush theo chu kỳ `dirty-save-interval-seconds` khi có nhân vật dirty, khi logout (`unloadAndSaveAsync`), và khi shutdown (`saveAllBlocking`).
- **Chống stale overwrite:** Mỗi đột biến tăng `globalVersionClock` đơn điệu và mỗi lần nạp phiên tăng `sessionEpoch`; các bản ghi chỉ commit khi `version > lastCommittedVersionByUuid`, và nếu logout ngay trong lúc đang load (`sessionEpoch` đổi), tác vụ load tự hủy không ghi đè phiên mới.

---

## 3. Công thức tính Stat & Resource

### Thứ tự tính Stat (`CharacterStats.calculate`)
1. Khử trùng modifier theo `id` duy nhất (`putIfAbsent`), đảm bảo Race/Class/Provider/Custom modifier **không bao giờ** bị cộng dồn hai lần khi `recalculate`.
2. Với mỗi `StatType`:
   `final = clamp((base + sum(FLAT)) * max(0.0, 1.0 + sum(PERCENT)))`
3. Với mỗi `ResourceType`:
   `max = clamp((baseResource + statScaling + sum(FLAT)) * max(0.0, 1.0 + sum(PERCENT)))`

### Chính sách khi Maximum Resource thay đổi
- Mặc định: **`CLAMP_CURRENT`** (tập trung trong `ResourceMaxChangePolicy` + `CharacterResources.updateMax`):
  - Khi `newMax` tăng: giữ nguyên `current` (tuyệt đối **không** tự hồi đầy).
  - Khi `newMax` giảm: cắt `current = min(current, newMax)`.
  - Ngoài ra có sẵn lựa chọn `PRESERVE_RATIO` trong `config/stats.yml` nếu chủ dự án muốn đổi chính sách về sau tại một điểm duy nhất.

---

## 4. Tương thích ASHEN GUARD & Hạng mục cần phê duyệt

- **ASHEN GUARD readiness:** Đã có `StatChangeListener` và `ResourceChangeListener` ở mức observer nhẹ, không phát event spam và chưa triển khai bất kỳ anti-cheat check/ban nào trong M2.1.
- **Các mục `TODO/UNCONFIGURED` cần chủ dự án xác nhận trước khi sang M2.2:**
  1. Chốt bảng chỉ số nền cấp 1 (`base-stats`, `base-resources`) và hệ số tăng mỗi cấp (`per-level-stat-growth`).
  2. Chốt hệ số scale từ chỉ số sang tài nguyên (`vit-to-hp`, `wis-to-mp`, `agi-to-sta`, `def-to-poise`).
  3. Xác nhận chính thức danh sách "chỉ số phụ" cho nội tại Human (`+3%`, hiện để `DEF, CRIT, RES`).
  4. Quyết định có cộng thêm bonus chỉ số nền cho 4 Class trong `config/classes.yml` hay giữ `0.0`.
  5. Quyết định thiết kế lưu `current HP/MP/STA/Poise` xuống SQLite: **ĐÃ CHỐT OPTION A (`schema v2` - `character_resources`)**.
