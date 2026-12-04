# DEVELOPMENT ROADMAP – ASHEN REALMS: THE ETERNAL TOWER

Lộ trình phát triển được đồng bộ theo [MASTER_BLUEPRINT.md](../MASTER_BLUEPRINT.md) (Phần VIII – Development Roadmap).

## Giai đoạn 0 – Initial Setup From Zero (Hiện tại)

**Mục tiêu:** Thiết lập môi trường, cấu trúc thư mục, Maven project và plugin `AshenRPG` tối thiểu có thể build và khởi động trên Paper 1.21.4.

- [x] Kiểm tra môi trường (JDK 21, Maven 3.10.2, kiểm tra Git & quyền workspace).
- [x] Xác minh `MASTER_BLUEPRINT.md` nguyên vẹn.
- [x] Khởi tạo cấu trúc thư mục chuẩn (`docs/`, `plugins/`, `server/`, `backups/`, `build/`, `src/`).
- [x] Thiết lập `pom.xml` (Paper API `provided`, SQLite JDBC shaded, JUnit 5, Java 21, UTF-8).
- [x] Xây dựng `AshenRPG.java` tối thiểu (`onEnable`, `onDisable`, log tên/phiên bản, giải phóng tài nguyên) và `plugin.yml`.
- [x] Viết tài liệu dự án (`README.md`, `docs/PROJECT_SETUP.md`, `docs/DEVELOPMENT_ROADMAP.md`, `.gitignore`).
- [ ] Cài đặt Git trên máy phát triển (người dùng thực hiện nếu cần).
- [ ] Cài đặt Paper 1.21.4 server kiểm thử trong `server/` và chạy kiểm thử thực tế trên server.

---

## Milestone 1 – Foundation

**Mục tiêu:** Xây dựng nền móng dữ liệu và nhân vật cho `AshenRPG`.

- [x] Kết nối SQLite, khởi tạo `ashen_realms.db`, `MigrationRunner` (`schema_migrations` v1) và `DatabaseManager` bất đồng bộ (`ashen-db-worker`).
- [x] Lưu và tải `CharacterData` theo `UUID` qua `CharacterRepository` (`PreparedStatement`, chống trùng UUID, lưu bảng `players`, `player_floors`, `item_instances`, `auction_listings`).
- [x] Hệ thống chọn 7 chủng tộc (`Human`, `High Elf`, `Dwarf`, `Drakari`, `Beastfolk`, `Umbrakin`, `Seraphim`) qua GUI.
- [x] Hệ thống chọn 4 Class (`Vanguard`, `Arcanist`, `Ranger`, `Warden`) qua GUI kèm kiểm tra progression Tầng 1.
- [x] Lệnh `/ashen profile`, `/ashen race`, `/ashen class` và `/ashen admin` (kiểm tra quyền `ashenrpg.admin`).
- [x] Kiểm thử nghiệm thu 16 test cases trên server Paper 1.21.4 & Minecraft Client 1.21.4 thực tế (xem [MILESTONE_1_TESTING.md](MILESTONE_1_TESTING.md) và [MILESTONE_1_PAPER_ACCEPTANCE_REPORT.md](MILESTONE_1_PAPER_ACCEPTANCE_REPORT.md)).

## Milestone 2 – Stats, Combat & Dodge

**Mục tiêu:** Hoàn thiện hệ thống chiến đấu RPG độc lập với Minecraft Vanilla.

- **Milestone 2.1 – Stat Foundation (Đã triển khai mã nguồn & 38/38 unit tests PASS; chờ nghiệm thu runtime trên Paper 1.21.4):**
  - [x] `StatManager`, `StatType` (9 chỉ số), `BaseStats`, `CharacterStats`, `StatModifier` (flat → percent, khử trùng theo ID).
  - [x] `RaceModifierRegistry` (`config/races.yml`) & `ClassModifierRegistry` (`config/classes.yml`).
  - [x] `ResourceManager`, `ResourceType` (`HP`, `MP`, `STA`, `POISE`), `CharacterResources`, `ResourceMaxChangePolicy` (`CLAMP_CURRENT` / `PRESERVE_RATIO`).
  - [x] Tích hợp vào `AshenRPG`, `PlayerConnectionListener`, `GuiManager`, `AshenCommand`, `MessageUtils`, giữ nguyên SQLite `schema v1`.
  - [ ] Phê duyệt các giá trị `TODO/UNCONFIGURED` và kiểm thử runtime bản M2.1 trên Paper 1.21.4 (xem [MILESTONE_2_1_ACCEPTANCE_REPORT.md](MILESTONE_2_1_ACCEPTANCE_REPORT.md)).
- **Milestone 2.2+ – Combat, Skills, Dodge & Death Penalty (Chưa triển khai):**
  - `DamageCalculator` theo công thức `Damage = B × (1 + S × R) × M × C`.
  - Hotbar kỹ năng 1–7, `SkillManager`, `SkillExecutor`, `CooldownManager`.
  - Kỹ năng 4 Class, 7 kỹ năng chủng tộc và Ultimate.
  - `DodgeListener` (Shift / F, tiêu hao STA, 0.4s i-frames, cooldown) và `DeathPenaltyListener` (mất 10% XP cấp hiện tại, không tụt cấp).

## Milestone 3 – Mixed Items & Blacksmith

**Mục tiêu:** Xây dựng hệ thống trang bị, cường hóa và khảm đá.

- `RPGItem`, `ItemManager`, `PersistentDataContainer` (`item_instance_id`).
- 6 cấp độ hiếm (`Common` đến `Mythic`), trang bị `Universal`, `Class-bound`, `Hybrid` và `SetBonusManager` (2/4/6 món).
- Cường hóa `+0` đến `+10`, `Protection Stone`, `Blessed Stone`, `Ancient Protection`.
- `RuneManager` (6 loại đá), rủi ro vỡ ô khảm (`Broken Socket`), và `BlacksmithGUI`.

## Milestone 4 – Dynamic Boss & Loot

**Mục tiêu:** Xây dựng hệ thống Boss Solo/Party (1–5 người) và cân bằng phần thưởng.

- Tích hợp `MythicMobs` API, phòng Boss riêng qua Challenge Key.
- `BossScalingListener` (Dynamic HP, Dynamic Damage, AoE & Adds khi `N >= 3`).
- `LootManager`, điều kiện `Floor Seal` theo nhiệm vụ chính tuyến, và `AntiFarmCalculator`.

## Milestone 5 – Eternal Tower Progression

**Mục tiêu:** Hoàn thiện hành trình chinh phục 7 tầng tháp và Endgame.

- `FloorManager` quản lý `world_nexus` và `floor_01_valthera` đến `floor_07_aurelion` (cùng `world_eternal_nexus`).
- GUI Cổng Tháp Thất Giới, kiểm tra đủ điều kiện `Level + Quest + Boss + Seal`.
- Tích hợp `Multiverse-Core` và hệ thống Sanctuary từng tầng.

## Milestone 6 – Social & Economy

**Mục tiêu:** Hoàn thiện hệ thống xã hội, kinh tế và tích hợp hiển thị.

- `PartyManager` (tối đa 5 người, chia sẻ XP, HUD Party).
- `GuildManager` (tạo Guild, Guild Chat, Guild Storage, Faction Reputation).
- `TradeManager` (`/trade`) và `AuctionManager` (`/ah` tại The Nexus).
- Tích hợp `PlaceholderAPI` và `TAB`.
