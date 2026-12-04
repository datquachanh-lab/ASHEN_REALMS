# 11 – BÁO CÁO TÍNH KHẢ THI KỸ THUẬT (PAPER 1.21.4 & M2.1 BASELINE)
**Milestone:** 2.2 – Combat & Skill Foundation  
**Cơ sở đối chiếu:** `pom.xml`, `MILESTONE_2_1_BASELINE_FREEZE.md`, `MILESTONE_2_2_HANDOVER_NOTES.md`, và toàn bộ `src/main/java/com/ashenrealms/rpg/` (Read-Only)

---

## 1. Tương thích với Baseline Đóng băng M2.1

| Thành phần M2.1 | Tác động của Thiết kế M2.2 | Kết luận Khả thi |
|---|---|---|
| **SQLite Schema v2** (`6` bảng) | **Giữ nguyên 100% Schema v2** — KHÔNG tạo migration v3, KHÔNG sửa bảng/cột. Cooldowns, Passives, Shields, CC DR lưu trong RAM (`ConcurrentHashMap` theo `UUID`); `players.xp` dùng `CharacterRepository.update` sẵn có. | **PASS (Zero Schema Change)** |
| **Option A Resource Persistence** (`ResourceManager`, `30s` flush, `CLAMP_CURRENT`) | Không tăng tần suất flush (`dirty-save-interval-seconds: 30`); vòng lặp regen bỏ qua no-op khi `current >= max`; thay thế `+maxPoise` tạm bằng `%` Poise DR để không đụng `CLAMP_CURRENT`; gọi `consume(uuid, POISE, Math.min(...))` để tránh lỗi `INSUFFICIENT_RESOURCE`. | **PASS** |
| **Lock Ordering DAG** (`connectionLock` → `deadLetterExportLock` → `pathLock` → `FileLock`) | Mọi xử lý `DamageCalculator`, `SkillExecutor`, `DodgeListener` chạy hoàn toàn in-memory trên Paper Main Thread, **không bao giờ** lồng khóa ngoài vào bên trong tầng persistence. | **PASS** |
| **Tách biệt thuần Java (`database/`, `resources/`)** | `DamageCalculator` đặt thuần Java (`stats/`); toàn bộ Bukkit Event/Particle/Sound/HUD nằm trong `combat/` & `listeners/`. | **PASS** |

---

## 2. Các Sửa đổi Nhỏ Cần Thiết Trên Hạ tầng M2.1 (Khi Bắt Đầu Code M2.2)

1. **Khắc phục Lỗi Tiềm ẩn `G1` (`StatChangeListener` & `statsCache`):**
   - `PlayerConnectionListener.completeJoinAsync` (`L148–L149`) và `AshenCommand.handleAdminInfo` (`L265`) đang gọi `StatManager` trên `ashen-db-worker`.
   - Giải pháp: Đảm bảo mọi callback HUD/Attribute (`ActionBar`, Normalized 20-Heart `Attribute.MAX_HEALTH` / `Player#setHealth`, MoveSpeed) **dispatch về Main Thread qua `BukkitScheduler.runTask`**, và bổ sung `StatManager.calculateTransient(CharacterData)` không ghi vào `statsCache` cho tra cứu offline.
2. **Tách `per-level-crit-growth` trong `StatConfig.java`:**
   - Thêm trường `perLevelCritGrowth` (mặc định `0.0` nếu key vắng để giữ nguyên `110/110` test cũ; thiết kế khuyến nghị `0.10` trong `stats.yml` M2.2).
3. **API XP Nguyên tử trong `CharacterManager.java`:**
   - Vì `CharacterManager.getCached()` trả về `data.copy()`, cần bổ sung `applyDeathXpPenalty(UUID)` và `addXp(UUID, long)` thao tác trực tiếp trên bản cache và đẩy xuống SQLite bất đồng bộ qua `CharacterRepository.update`.
4. **Hợp đồng `UseCooldownComponent` (Paper 1.21.4 API):**
   - Đã có sẵn trên Paper API `1.21.4-R0.1-SNAPSHOT` trong `pom.xml`, cho phép gắn `setCooldownGroup` riêng cho từng kỹ năng mà không bị trùng hiệu ứng xoay cooldown khi cùng `Material`.

---

## 3. Lộ trình Triển khai Đề xuất (M2.2a → M2.2b → M2.2c)

| Chặng | Phạm vi Mã nguồn & Config | Kiểm chứng Cổng |
|---|---|---|
| **M2.2a – Combat Foundation** | `StatConfig` CRIT split; `DamageCalculator` (thuần Java); `CombatClock`; `DodgeListener` (`F`/Double-`Shift`, `0.40s` i-frames); `PoiseManager` + CC DR + Shield Pool; `CharacterManager` XP API + `DeathPenaltyListener` (M3/M5 hooks); Vanilla isolation. | Giữ `110/110` tests M2.1 + Unit test `DamageCalculator`, `Dodge`, `CC DR`, `DeathPenalty`, `0 HP` recovery. |
| **M2.2b – Skill System & Kits** | `config/skills.yml` + `config/classes.yml` + `config/races.yml` updates (sau khi Owner duyệt); `Skill`, `SkillManager` (sơ tán & khóa PDC Hotbar 1–7), `SkillExecutor`, `CooldownManager` (lưu RAM qua relog); 4 Slot 1 + 20 Class + 7 Racial Skills + 4 Class Passives + Solo Fallbacks. | Unit test `CooldownManager`, `Elven Focus`, `Guardian Bond` anti-cycle, 27 skills parsing & scaling. |
| **M2.2c – HUD, Lifecycle & Paper Runtime** | ActionBar HUD (`HP/MP/STA/POISE`), Normalized 20-heart Vanilla bridge, fix `G1` Main-Thread dispatch + `calculateTransient`, cleanup `onPlayerQuit`/`onDisable`, **10 QA security tests**, **Paper 1.21.4 runtime test** (multiplayer PvE/combat/death/reconnect/restart) trên `test_runtime_server`. | Toàn bộ JUnit pass + Paper runtime pass trước khi deploy `server/`. |
