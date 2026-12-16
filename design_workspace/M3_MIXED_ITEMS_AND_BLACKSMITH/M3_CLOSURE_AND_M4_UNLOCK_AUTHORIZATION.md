# ASHEN REALMS — M3 CLOSURE & M4 UNLOCK AUTHORIZATION

**Ngày đóng mốc:** 17/12/2026  
**Nhánh Git:** `codex/scale-04b-review`  
**Trạng thái Milestone 3:** **CLOSED · OWNER APPROVED**  
**Trạng thái Milestone 4 (World 01 Vertical Slice):** **AUTHORIZED TO START**

---

## 1. Quyết định Owner đã phê duyệt (Sign-Off ngày 17/12/2026)

Owner đã phê duyệt toàn bộ gói chốt M3 (`M3_CLOSURE_OWNER_SIGN_OFF_PACK.md`) gồm 4 hạng mục:

1. **P05–P07 Final M3 Balance & Canonical Material IDs — APPROVED:**
   - Chốt nguyên bảng thông số hiện hành trong `src/main/resources/config/enhancement.yml`, `items.yml`, `runes.yml`, `recipes.yml` (T1→T7 stone/gold/rate/pity, ghép đá 5:1 phí 100 Gold, sửa chữa `10 + 2/durability`, khảm Rune 75% / hỏng ô khi trượt, 6 loại Rune, Set Bonus 2/4/6 món `Ashen Sentinel`, 18 công thức T1).
   - **Chốt 14 ID nguyên liệu chuẩn của M3 Core (`mat_floor_01` → `mat_floor_14`):** `Ashen Iron Shard`, `Mossy Stone Core`, `Crypt Bone Fragment`, `Sunken Copper Ingot`, `Blighted Resin`, `Ember Cinder`, `Frostbitten Crystal`, `Obsidian Plate`, `Stormforged Coil`, `Abyssal Pearl`, `Solar Brass`, `Voidtouched Silk`, `Starsteel Alloy`, `Eternal Aether Heart`. Các bảng drop M4 sẽ ánh xạ vào đúng 14 ID chuẩn này.
2. **Mỹ thuật Trang bị & Vật liệu M3 — APPROVED:**
   - **588 Vũ khí Atelier** (`7 tộc × 4 class × 3 dòng × 7 Tier`) — duyệt giữ nguyên tỷ lệ (phương án `2A-1`).
   - **1,176 Giáp & Phụ kiện Sentinel** (`28 bộ × 7 Tier × 6 món`) — duyệt mỹ thuật.
   - **21 Vật liệu & Đá nâng cấp Foundry** (14 nguyên liệu + 7 đá) — duyệt mỹ thuật.
3. **Multiplayer Ngoại hình Nhân vật — LOCKED (`R4 Split01`):**
   - Chốt hướng **R4 Split01** (per-viewer pack tránh xung đột slot-14, giữ nguyên Vanilla-first và UUID nhân vật).
4. **Nghiệm thu Client Minecraft 1.21.4 cuối cho M3 (`RC-19B`) — PASS:**
   - Đã hoàn tất phiên kiểm chứng thực tế trên Paper `1.21.4-232` + Client Minecraft Java `1.21.4` offline localhost với pack `AshenRoyalFoundry.zip`.

---

## 2. Biên bản Nghiệm thu Client `RC-19B` (Paper 1.21.4 + Minecraft 1.21.4)

- **Môi trường:** Sandbox localhost cô lập (`127.0.0.1:25739`), `online-mode=false`, nhân vật thử nghiệm `RC19BTester` (Human Vanguard).
- **JAR kiểm thử (`AshenRPG.jar`):** SHA-256 `8E9A6BA796065FFE6CCA27257D250A44C3D52AB6D5264CEBAF5669A054F86D21`.
- **Resource Pack (`ui/royal/AshenRoyalFoundry.zip`):** SHA-1 `96ddbcc27c53323862be476318cc2402d3f41e7b` (chứa đủ Foundry + Sentinel + Atelier + Compact), truyền qua `http://127.0.0.1:28739/AshenRoyalFoundry.zip` trả `HTTP 200`.
- **Bằng chứng chụp F2 gốc trong `design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/rc19b_evidence/`:**
  - `rc19b_f2_1.png`: HUD tài nguyên (`HP/MP/STA/POISE`) + Royal UI Skill Hotbar 7 ô Vanguard hiển thị sạch.
  - `rc19b_f2_2.png` / `rc19b_f2_6.png`: Tab **Rèn (T1)** trong **Lò Rèn Ashen** — hiển thị sạch 12 vũ khí Atelier + 6 giáp/phụ kiện Sentinel + 6 thẻ Lò Rèn, 0 lỗi texture tím đen.
  - `rc19b_f2_4.png`: Tab **Ghép đá (Stone Fusion)** — hiển thị sạch 6 biểu tượng đá nâng cấp Foundry (`T1`→`T6`).
  - `rc19b_f2_5.png`: Tab **Rune** — hiển thị sạch 6 biểu tượng Rune (Ruby, Sapphire, Emerald, Topaz, Amethyst, Diamond).
  - `rc19b_f2_8.png`: **Túi đồ Survival** + Skill Hotbar sạch, không tràn chữ hay vỡ lưới.
- **Tắt sạch & Toàn vẹn dữ liệu:**
  - Client Minecraft `1.21.4` đóng sạch; Paper `1.21.4` dừng bằng lệnh `stop` thoát mã `0` (`AshenRPG v1.0.0-SNAPSHOT disabled cleanly. Resources released.`).
  - `SQLite PRAGMA quick_check` trả `[('ok',)]`, `schema_migrations = 4`.

---

## 3. Lệnh mở khóa Milestone 4 (World 01 Vertical Slice) cho Codex

Milestone 3 chính thức **ĐÓNG**. Codex được cấp phép triển khai **Milestone 4 (World 01 — Valthera Vertical Slice)** sử dụng các tài nguyên đã Owner-LOCK trên nhánh `codex/scale-04b-review`:
- **161/161 model quái vật 3D (.bbmodel + texture + 1,463 animation clips)** đã compile sạch BetterModel 2.2.0 (`0` lỗi): `asset_workspace/m4_mobs/M4_MOBS_161_OWNER_LOCK_AND_CODEX_HANDOVER.md`.
- **Cấu hình M4 đã kiểm định YAML/JSON:**
  - `asset_workspace/m4_mobs/config/m4_mobs_registry.yml`
  - `asset_workspace/m4_mobs/config/m4_spawn_rules.yml`
  - `asset_workspace/m4_mobs/config/m4_loot_tables.yml` (lưu ý ánh xạ nguyên liệu theo 14 ID chuẩn `mat_floor_01..14` của M3 Core)
  - `asset_workspace/m4_mobs/config/m4_mobs_master_bundle.json`
- **Ưu tiên M4 đầu tiên:** Đấu nối World 01 (`Valthera`: 23 quái gồm 12 Normal, 6 Elite, 4 Mini Boss, 1 World Guardian), Dynamic Spawn (`95.5% / 4% / 0.5%`), Loot Drop rơi nguyên liệu `mat_floor_01` / `mat_floor_02` + `stone_t1` vào ví M3, và chuỗi nhiệm vụ mở cổng Tầng 2.
