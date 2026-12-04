# PHASE 0 – PROJECT BASELINE AUDIT
**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone mục tiêu:** M2.2 – Combat & Skill Foundation  
**Người lập:** Agent 00 – Game Design Director  
**Nguồn thẩm định (Read-Only):**
1. `MASTER_BLUEPRINT.md`
2. `docs/DEVELOPMENT_ROADMAP.md`
3. `docs/MILESTONE_2_1_BASELINE_FREEZE.md`
4. `docs/MILESTONE_2_1_STAT_FOUNDATION.md`
5. `docs/MILESTONE_2_2_HANDOVER_NOTES.md`
6. `src/main/resources/config.yml`, `config/stats.yml`, `config/races.yml`, `config/classes.yml`
7. Mã nguồn M2.1 (`StatType.java`, `StatConfig.java`, `CharacterStats.java`, `RaceModifierRegistry.java`, `ClassModifierRegistry.java`, `ResourceType.java`, `ProgressionRuleConfig.java`, `DatabaseManager.java`, `ResourceManager.java`)

---

## 1. Hệ thống Phân loại Trạng thái (Baseline Classification)
- **CONFIRMED:** Đã đóng băng trong M2.1 (`MILESTONE_2_1_BASELINE_FREEZE.md`) hoặc quy định dứt khoát trong mã nguồn / `MASTER_BLUEPRINT.md`.
- **PLACEHOLDER:** Đã có khóa cấu hình trong YAML/Java nhưng là giá trị tạm hoặc `0.0` chờ cân bằng (`TODO/UNCONFIGURED`).
- **PROPOSED:** Ý tưởng/cơ chế đã nêu ở mức khung trong Blueprint/Handover nhưng chưa có thông số chi tiết.
- **CONFLICTING:** Có mâu thuẫn giữa các tài liệu (ví dụ Blueprint/Roadmap cũ vs M2.1 Freeze thực tế).
- **MISSING:** Chưa được định nghĩa trong bất kỳ tài liệu nào hiện có.
- **PENDING_OWNER:** Cần quyết định chính thức từ Project Owner trước khi triển khai M2.2.

---

## 2. Bảng Phân loại Toàn diện Dữ liệu Baseline

### 2.1. Hạ tầng Kỹ thuật & Baseline M2.1
| Hạng mục | Giá trị / Trạng thái hiện tại | Phân loại | Nguồn tham chiếu |
|---|---|---|---|
| Platform & Runtime | Minecraft 1.21.4, Paper `1.21.4-232-12d8fe0`, Java 21 (Temurin `21.0.13.1+2-LTS`), Maven `3.10.2` | `CONFIRMED` | `MILESTONE_2_1_BASELINE_FREEZE.md` (F1) |
| Build & Test M2.1 | `110/110 PASS` (13 test classes), Paper runtime 3/3 PASS, Client TEST D & E PASS | `CONFIRMED` | `MILESTONE_2_1_BASELINE_FREEZE.md` (F4) |
| SQLite Schema | Schema v2 (`schema_migrations`, `players`, `player_floors`, `character_resources`, `item_instances`, `auction_listings`) | `CONFIRMED` | `MILESTONE_2_1_BASELINE_FREEZE.md` (F5) |
| Persistence Tài nguyên | Option A: lưu async dirty-state mỗi `30s` (`dirty-save-interval-seconds`), retry + CRC32 `ResourceRecoveryLog`, `CLAMP_CURRENT` khi đổi max | `CONFIRMED` | `MILESTONE_2_1_STAT_FOUNDATION.md` (§3), `stats.yml` |
| Thứ tự tính Stat/Resource | Stat: `clamp((base + sumFlat) * max(0.0, 1.0 + sumPercent))`; Resource Max: `clamp((baseRes + statScaling + sumFlat) * max(0.0, 1.0 + sumPercent))`; khử trùng theo modifier `id` | `CONFIRMED` | `CharacterStats.java` L44–L160 |
| Biên giá trị `StatType` | `STR/INT/VIT/AGI/DEX/WIS/DEF/RES` ∈ `[0.0, 1_000_000.0]`; **`CRIT` ∈ `[0.0, 100.0]`** | `CONFIRMED` | `StatType.java` L12–L20 |
| Biên giá trị `ResourceType` | `HP` ∈ `[1.0, 10_000_000.0]`; `MP/STA/POISE` ∈ `[0.0, 10_000_000.0]` | `CONFIRMED` | `ResourceType.java` L12–L15 |
| Khóa Thread & Main Thread Safety | Không gọi SQLite nặng trên Main Thread; không import Bukkit/Paper vào `database/` & `resources/`; tuân thủ Lock Ordering DAG | `CONFIRMED` | `MILESTONE_2_2_HANDOVER_NOTES.md` (§6) |
| Mốc kiểm thử M2.1 (Tài liệu cũ vs Mới) | `DEVELOPMENT_ROADMAP.md` ghi `38/38 unit tests`, Schema `v1`, và "Giai đoạn 0 (Hiện tại)"; thực tế là `110/110`, Schema `v2`, M2.1 đã đóng băng | `CONFLICTING` | `DEVELOPMENT_ROADMAP.md` L5, L35–L40 vs `MILESTONE_2_1_BASELINE_FREEZE.md` |
| Cấu trúc Package & Output JAR | Blueprint ghi `storage/Database.java`, `character/Race.java`, `stats/Stat.java`, 4 bảng DB, output `D:/ASHEN_REALMS/plugins`; thực tế là `database/DatabaseManager.java`, `race/Race.java`, `classes/PlayerClass.java`, `stats/StatType.java`, `resources/`, 6 bảng DB, `target/AshenRPG.jar` | `CONFLICTING` | `MASTER_BLUEPRINT.md` (VI.4, VII, VIII) vs `MILESTONE_2_1_BASELINE_FREEZE.md` (F2–F3) |
| **Rủi ro kỹ thuật `StatConfig.baseStatsForLevel`** | `StatConfig.java` L169–181 cộng `bonus = (level - 1) * perLevelStatGrowth` vào **tất cả 9 StatType kể cả `CRIT`**. Nếu `perLevelStatGrowth >= 2.0`, nhân vật Lv 50 tự động đạt `CRIT = 100.0%`! | `CONFLICTING` / `MISSING` (Cơ chế growth riêng theo Stat/Class) | `StatConfig.java` L169–181, `StatType.java` L19 |

### 2.2. Chỉ số, Tài nguyên & Progression
| Hạng mục | Giá trị / Trạng thái hiện tại | Phân loại | Nguồn tham chiếu |
|---|---|---|---|
| 9 Chỉ số nhân vật | `STR, INT, VIT, AGI, DEX, WIS, DEF, CRIT, RES` | `CONFIRMED` | `MASTER_BLUEPRINT.md` (II.1), `StatType.java` |
| 4 Tài nguyên chiến đấu | `HP, MP, STA, POISE` | `CONFIRMED` | `MASTER_BLUEPRINT.md` (II.1), `ResourceType.java` |
| Giá trị nền cấp 1 (`stats.yml` & `config.yml`) | `STR/INT/VIT/AGI/DEX/WIS/DEF/RES = 10.0`, `CRIT = 5.0`, `HP = 100.0`, `MP = 50.0`, `STA = 100.0`, `POISE = 50.0` | `PLACEHOLDER` (`TODO/UNCONFIGURED`) | `config/stats.yml` L7–L25, `config.yml` L13–L26 |
| Hệ số scale `scaling.*` trong `stats.yml` | `per-level-stat-growth`, `vit-to-hp`, `wis-to-mp`, `agi-to-sta`, `def-to-poise` hiện đều là `0.0` | `PLACEHOLDER` (`PENDING_OWNER`) | `config/stats.yml` L26–L33 |
| Quy mô Level & Tầng Tháp | 7 tầng (`Lv 1–8`, `9–16`, `17–23`, `24–30`, `31–37`, `38–45`, `46–50+`) + Endgame `50+` | `CONFIRMED` (Mốc tầng) / `MISSING` (XP curve & Hard cap chính thức) | `MASTER_BLUEPRINT.md` (I.5) |
| Chọn Class sau Tutorial Tầng 1 | `require-tutorial-for-class: true`, `min-level-for-class: 1`, `starting-floor: 1` | `CONFIRMED` | `config.yml` L7–L11, `ProgressionRuleConfig.java` |
| Hồi phục tài nguyên thụ động (Regen) | Chưa triển khai task regen `HP/MP/STA/POISE` trong M2.1 | `MISSING` | `MILESTONE_2_2_HANDOVER_NOTES.md` (§4) |

### 2.3. Hệ thống Chiến đấu (Combat, Dodge, Death Penalty)
| Hạng mục | Giá trị / Trạng thái hiện tại | Phân loại | Nguồn tham chiếu |
|---|---|---|---|
| Khung Hotbar 1–7 | Slot 1: Vũ khí chính (chuột trái); Slots 2–5: Skill 1–4; Slot 6: Kỹ năng chủng tộc; Slot 7: Ultimate (Slots 2–7 kích hoạt chuột phải hoặc tương đương) | `PROPOSED` / `CONFIRMED` (Khung giao diện) | `MASTER_BLUEPRINT.md` (II.2) |
| Công thức sát thương tổng quát | `Damage = B × (1 + S × R) × M × C` (độc lập sát thương Vanilla) | `CONFIRMED` (Dạng khung) / `MISSING` (Tham số `B, R, M, C`, CRIT DMG, Elemental, Basic Attack) | `MASTER_BLUEPRINT.md` (II.2), `MILESTONE_2_2_HANDOVER_NOTES.md` (§7) |
| Soulslike Dodge | Kích hoạt `Shift` (ngồi) hoặc `F` (đổi tay); lướt theo hướng nhìn; tốn `STA`; **`0.4s` i-frames**; có cooldown chống spam | `CONFIRMED` (Khung & `0.4s` i-frames) / `MISSING` (`STA` cost, cooldown, velocity, xử lý xung đột `Shift`/`F`) | `MASTER_BLUEPRINT.md` (II.3), `MILESTONE_2_2_HANDOVER_NOTES.md` (§7) |
| Death Penalty | Mất **`10%` XP cấp hiện tại**, không tụt cấp, giảm độ bền trang bị, hồi sinh tại Sanctuary tầng hiện tại | `CONFIRMED` (Quy tắc XP) / `PENDING_OWNER` (Hook độ bền M3, Sanctuary M5, trạng thái HP/MP/STA/Poise sau hồi sinh) | `MASTER_BLUEPRINT.md` (II.4), `MILESTONE_2_2_HANDOVER_NOTES.md` (§7) |
| Tương tác HP RPG ↔ Vanilla Hearts | Chưa chốt cơ chế cầu nối hiển thị tim Vanilla / ActionBar / BossBar | `MISSING` / `PENDING_OWNER` | `MILESTONE_2_2_HANDOVER_NOTES.md` (§7.2) |
| Poise, Stagger, CC & DoT | `POISE` được định nghĩa là "Khả năng chống bị ngắt chiêu"; chưa có quy tắc trừ Poise, stagger duration, Diminishing Returns hay DoT | `MISSING` | `MASTER_BLUEPRINT.md` (II.1) |
| Phạm vi PvP (Open-world / Duel / Arena) | Không được đề cập trong `MASTER_BLUEPRINT.md` hay `MILESTONE_2_2_HANDOVER_NOTES.md` | `MISSING` / `PENDING_OWNER` | `MASTER_BLUEPRINT.md` |

### 2.4. Bốn Class & Danh sách Kỹ năng (20 Class Skills)
| Class | Primary Stats (`CONFIRMED`) | `classes.yml` Modifiers | Kỹ năng Slots 2–5 & Slot 7 (`CONFIRMED` tên) | Chi tiết Cost/CD/B/M/Range/Hiệu ứng |
|---|---|---|---|---|
| **Vanguard** | `STR, VIT, DEF` | `{}` (`PLACEHOLDER`) | 1. `Shield Bash`, 2. `Heavy Strike`, 3. `Iron Wall`, 4. `Counter Stance`, Ult: `Unbreakable` | `MISSING` |
| **Arcanist** | `INT, WIS` | `{}` (`PLACEHOLDER`) | 1. `Arcane Bolt`, 2. `Flame Burst`, 3. `Frost Nova`, 4. `Arcane Shield`, Ult: `Meteor Fall` | `MISSING` |
| **Ranger** | `DEX, AGI, CRIT` | `{}` (`PLACEHOLDER`) | 1. `Precise Shot`, 2. `Rapid Volley`, 3. `Hunter Trap`, 4. `Shadow Step`, Ult: `Rain of Arrows` | `MISSING` |
| **Warden** | `WIS, VIT, RES` | `{}` (`PLACEHOLDER`) | 1. `Healing Light`, 2. `Sacred Shield`, 3. `Purifying Wave`, 4. `Guardian Bond`, Ult: `Divine Sanctuary` | `MISSING` |

### 2.5. Bảy Chủng tộc & Kỹ năng Chủng tộc (7 Racial Skills)
| Race | Passive Blueprint & `races.yml` | Phân loại Passive | Kỹ năng Slot 6 (Blueprint) | Phân loại Skill |
|---|---|---|---|---|
| **Human** | `+3% chỉ số phụ` (tạm cấu hình `DEF, CRIT, RES +3%` trong `races.yml`) | `TODO/CONFIRM` (`PENDING_OWNER`) | `Human Resolve` (`+8% DMG` trong `5s`) | `CONFIRMED` khung / `MISSING` cost & CD |
| **High Elf** | `+5% Max MP, -2% Max HP` | `CONFIRMED` | `Elven Focus` (`-15%` hồi chiêu kỹ năng kế tiếp) | `CONFIRMED` khung / `MISSING` cost & CD & quy tắc áp dụng |
| **Dwarf** | `+5% DEF`, `giảm nhẹ tốc chạy` (`deferred-combat-notes`) | `CONFIRMED` (`DEF`) / `PROPOSED` (tốc chạy) | `Mountain Stance` (`-20%` sát thương nhận vào trong `4s`) | `CONFIRMED` khung / `MISSING` cost & CD |
| **Drakari** | `+4% DMG Lửa, -3% Kháng băng` (`deferred-combat-notes`) | `PROPOSED` (áp dụng ở `DamageCalculator`) | `Dragon Roar` (`Gây sát thương diện rộng và làm chậm`) | `CONFIRMED` khung / `MISSING` số liệu |
| **Beastfolk** | `-2% DEF` (`races.yml`), `+4% Tốc chạy` (`deferred-combat-notes`) | `CONFIRMED` (`DEF`) / `PROPOSED` (tốc chạy) | `Predator Instinct` (`+12% CRIT` trong `6s`) | `CONFIRMED` khung / `MISSING` cost & CD |
| **Umbrakin** | `+4% Né tránh, -3% Hồi máu nhận vào` (`deferred-combat-notes`) | `PROPOSED` (cần định nghĩa rõ Né tránh là passive evade hay dodge CD/i-frame) | `Veil of Shadow` (`Tàng hình trong thời gian ngắn`) | `CONFIRMED` khung / `MISSING` duration, break-on-hit, counterplay |
| **Seraphim** | `+4% Kháng phép` (`RES`), `-3% CRIT DMG` (`deferred-combat-notes`) | `CONFIRMED` (`RES`) / `PROPOSED` (`CRIT DMG`) | `Celestial Blessing` (`Tạo khiên cho nhóm`) | `CONFIRMED` khung / `MISSING` lượng khiên, phạm vi, CD |

---

## 3. Danh sách Mâu thuẫn & Cảnh báo Thiết kế Bắt buộc Xử lý ở Phase 1–3
1. **Lỗi tiềm ẩn `StatConfig.baseStatsForLevel` (CRITICAL):** M2.1 cộng đều `per-level-stat-growth` vào cả 9 chỉ số, khiến `CRIT` (vốn là % `[0..100]`) sẽ phình to phi tuyến tính nếu đặt growth cao. Phải thiết kế giải pháp tương thích ngược cho M2.2 (tách `CRIT` khỏi flat level growth hoặc dùng bảng growth riêng).
2. **Định nghĩa "Né tránh +4%" của Umbrakin:** Cần phân biệt rõ: (a) Xác suất né đòn bị động 4% (RNG), hay (b) Tăng i-frames / giảm STA / giảm CD của Dodge, hay (c) Tránh xung đột với Soulslike Dodge dựa trên kỹ năng người chơi.
3. **Định nghĩa `Human` "+3% chỉ số phụ":** `races.yml` tạm gán `DEF, CRIT, RES`. Với `CRIT = 5.0`, `+3%` theo công thức `CharacterStats` (`5.0 * 1.03 = 5.15`, chỉ `+0.15%` crit chance!) rất nhỏ so với `+5% DEF` của Dwarf hay `+4% RES` của Seraphim. Cần cân nhắc xem đây có phải ý đồ cân bằng hay cần điều chỉnh/báo cáo Owner.
4. **Cơ chế kích hoạt Hotbar 1–7 và Dodge (`Shift` / `F`):** Người chơi Minecraft bấm `Shift` để ngồi/bảo vệ và `F` để đổi tay. Nếu Slot 1 là vũ khí (hoặc khiên tay phụ) và Slots 2–7 kích hoạt bằng chuột phải, phải quy định rõ cách ngăn xung đột `F` (swap offhand), `Shift` (sneak/block), và rơi/vứt item kỹ năng.
5. **Tương thích `CLAMP_CURRENT` & Regen:** M2.1 khẳng định không auto-heal khi login/reload/tăng max resource, và chưa có vòng lặp regen. M2.2 cần xác định tốc độ regen ngoài/trong giao tranh mà vẫn tiết kiệm CPU/SQLite (option A dirty flush mỗi 30s).
6. **Phạm vi PvP & Solo vs Party:** `MASTER_BLUEPRINT.md` thiết kế Boss Solo và Party 1–5 người (`Warden` hỗ trợ đồng đội, `Seraphim` tạo khiên nhóm), nhưng chưa nói rõ PvP có tồn tại hay bị tắt trong các tầng Tháp. Hội đồng cần thiết kế cơ chế an toàn cho PvE và đánh dấu cân nhắc PvP là `PENDING_OWNER`.


---

## 4. Addendum – Verified M2.2 Technical Handover Constraints

Bổ sung từ quá trình rà soát bàn giao kỹ thuật M2.1 → M2.2 (Read-Only):
1. **Rủi ro Thread-Safety `G1` (`StatManager.recalculate` trên `ashen-db-worker`):** `PlayerConnectionListener.completeJoinAsync` (`L148-L149`) và `AshenCommand.handleAdminInfo` (`L265`) hiện gọi `StatManager` trên luồng worker SQLite. M2.2c (HUD / `StatChangeListener` / `StatModifierProvider`) bắt buộc phải dispatch cập nhật Bukkit/HUD về Paper Main Thread hoặc tách rõ hợp đồng async-safe.
2. **Thiếu API cập nhật & lưu XP trong `CharacterManager`:** `CharacterRepository.update(...)` đã hỗ trợ cột `xp` và `level`, nhưng `CharacterManager` hiện chưa có `addXp` / `removeXp` / `applyDeathXpPenalty` hay công thức XP lên cấp cho Death Penalty (`-10%` XP cấp hiện tại).
3. **Chồng lấn cấu hình nền `config.yml` vs `config/stats.yml`:** Hai file đang khai báo song song `base-stats` (`ProgressionRuleConfig` vs `StatConfig`). M2.2 cần xác định một nguồn chuẩn duy nhất.
4. **Phụ thuộc chéo Milestone (`M3`/`M5`/`M6`):**
   - `RPGItem` & độ bền trang bị thuộc Milestone 3 → Death Penalty M2.2 cần hook/fallback rõ ràng.
   - `FloorManager` & `Sanctuary` thuộc Milestone 5 → Hồi sinh M2.2 cần điểm spawn fallback cấu hình được.
   - `PartyManager` thuộc Milestone 6 → Kỹ năng nhóm (`Warden`, `Seraphim Celestial Blessing`) cần fallback hành vi khi solo/ngoài party.
5. **Backlog mức thấp M2.1 (`B2`, `E1`, `E2`, `A3`, `G1`, `G2`):** Còn tồn tại trong code; mặc định giữ nguyên baseline M2.1 cho `B2/E1/E2/A3/G2` và xử lý `G1` ở phạm vi tích hợp M2.2c (chờ Owner xác nhận nếu muốn mở maintenance patch riêng).
