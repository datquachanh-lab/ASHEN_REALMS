# M3_OWNER_PARAMETER_APPROVAL_PACKAGE.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06
> **Status:** `PENDING_OWNER` (Không tự phê duyệt tham số; mọi giá trị kinh tế/tuning là `PROPOSED / PENDING_OWNER`)
> **Code Alignment:** Đối chiếu 100% với mã `P05..P08` trong `M3_06_OWNER_DECISION_REGISTER.md` (Rev 1.3)
> **Sources:** `src/main/resources/config/{items,runes,recipes,enhancement}.yml`, `Tier.java`, `Rarity.java`

---

## 1. Phạm vi `P05..P08` (Đã chuẩn hóa theo `M3_06_OWNER_DECISION_REGISTER.md`)

| Code | Phạm vi chính xác theo `M3_06` | Status | Ghi chú |
|---|---|---|---|
| `P05` | Tier multipliers, balance thresholds, toàn bộ equipment/rune/set values (`config/items.yml`, `config/runes.yml`) | `PENDING_OWNER` | 12 weapon lines (tên & stats), 4 armor, 2 accessories, `ashen_sentinel_set` (`2/4/6`), 6 runes |
| `P06` | Sáu rows stone tier/cost/success, failure consequence, Pity threshold/reset, Gold (`config/enhancement.yml`) | `PENDING_OWNER` | `T1->T7` transitions, `85/70/55/40/25/15`, Pity `3..10`, đề xuất sử dụng `stone_t7` |
| `P07` | T1 recipes `A+B`, 14 material concepts (7 worlds × 2), craft rarity/Mythic restriction, repair/rune/socket rules, fusion unlock (`config/recipes.yml`, `config/enhancement.yml`) | `PENDING_OWNER` | 7 worlds (`Valthera..Aurelion`), 18 recipes, Repair, Rune Infusion, `5:1` Fusion |
| `P08` | Mob drop rates/quantity và anti-farm production integration | `DEFERRED_M4` | Thuộc Milestone 4; chưa có drop rate thực tế nên chưa kết luận cân bằng kinh tế toàn cục |

---

## 2. `P05` — Equipment, Runes, Sets & Balance Thresholds (`PENDING_OWNER`)

### 2.1 12 Weapon Lines (`config/items.yml`) — Tên & Chỉ số chưa được coi là khóa

> [!NOTE]
> Owner chọn `M3-Q06 = B` (chọn số lượng **3 dòng vũ khí mỗi class = 12 dòng tổng**), **không** đồng nghĩa các tên/chỉ số mẫu dưới đây đã được Owner ký duyệt. Toàn bộ bảng dưới đây là `PROPOSED / PENDING_OWNER` và cần đối chiếu với asset thực tế của Owner (`M3_ASSET_INTEGRATION_CONTRACT.md`).

| Class | Template ID | Display Name (`PROPOSED`) | Weapon Type | `base-weapon-power` | `base-stats` | `base-max-durability` | `max-sockets` |
|---|---|---|---|---:|---|---:|---:|
| `vanguard` | `wpn_vanguard_greatsword` | Ashen Greatsword | `GREATSWORD` | `18.0` | `str: 6.0, vit: 3.0` | `140` | `3` |
| `vanguard` | `wpn_vanguard_longsword` | Ashen Longsword | `LONGSWORD` | `14.0` | `str: 4.0, def: 3.0` | `130` | `3` |
| `vanguard` | `wpn_vanguard_warhammer` | Ashen Warhammer | `WARHAMMER` | `20.0` | `str: 5.0, vit: 4.0` | `150` | `3` |
| `arcanist` | `wpn_arcanist_staff` | Ashen Staff | `STAFF` | `16.0` | `int: 7.0, wis: 3.0` | `110` | `3` |
| `arcanist` | `wpn_arcanist_grimoire` | Ashen Grimoire | `GRIMOIRE` | `14.0` | `int: 5.0, wis: 5.0` | `100` | `3` |
| `arcanist` | `wpn_arcanist_wand` | Ashen Wand | `WAND` | `13.0` | `int: 6.0, crit: 2.0` | `105` | `3` |
| `ranger` | `wpn_ranger_longbow` | Ashen Longbow | `LONGBOW` | `16.0` | `dex: 6.0, crit: 3.0` | `120` | `3` |
| `ranger` | `wpn_ranger_crossbow` | Ashen Crossbow | `CROSSBOW` | `17.5` | `dex: 5.0, agi: 3.0` | `125` | `3` |
| `ranger` | `wpn_ranger_twin_daggers` | Ashen Twin Daggers | `TWIN_DAGGERS` | `14.5` | `agi: 6.0, crit: 4.0` | `115` | `3` |
| `warden` | `wpn_warden_tower_mace` | Ashen Tower Mace | `TOWER_MACE` | `15.0` | `wis: 5.0, vit: 4.0` | `135` | `3` |
| `warden` | `wpn_warden_halberd` | Ashen Halberd | `HALBERD` | `16.5` | `vit: 5.0, res: 4.0` | `140` | `3` |
| `warden` | `wpn_warden_runic_blade` | Ashen Runic Blade | `RUNIC_BLADE` | `15.5` | `wis: 4.0, res: 5.0` | `130` | `3` |

### 2.2 4 Armor + 2 Accessories + `ashen_sentinel_set` + 6 Runes (`PENDING_OWNER`)

- **Armor (`UNIVERSAL`):**
  - `armor_ashen_helmet`: `{ def: 5.0, vit: 3.0 }`, durability `120`, sockets `2`
  - `armor_ashen_chestplate`: `{ def: 9.0, vit: 5.0 }`, durability `160`, sockets `3`
  - `armor_ashen_leggings`: `{ def: 7.0, agi: 2.0 }`, durability `140`, sockets `2`
  - `armor_ashen_boots`: `{ def: 4.0, agi: 4.0 }`, durability `110`, sockets `2`
- **Accessories (`UNIVERSAL`):**
  - `acc_ashen_ring`: `{ crit: 2.5, str: 3.0 }`, durability `100`, sockets `1`
  - `acc_ashen_amulet`: `{ res: 4.0, wis: 3.0 }`, durability `100`, sockets `1`
- **Set `ashen_sentinel_set`:** `2 pieces = { def: 8.0, vit: 4.0 }`, `4 pieces = { str: 6.0, res: 6.0 }`, `6 pieces = { vit: 12.0, crit: 5.0 }`
- **6 Runes (`config/runes.yml`):** `rune_ruby` (`str: 4.0`), `rune_sapphire` (`int: 4.0`), `rune_emerald` (`vit: 4.0`), `rune_topaz` (`agi: 4.0, dex: 2.0`), `rune_amethyst` (`wis: 4.0, res: 2.0`), `rune_diamond` (`def: 4.0, crit: 1.5`).

---

## 3. `P06` — Enhancement Transitions `T1->T7`, Pity & `stone_t7` (`PENDING_OWNER`)

### 3.1 Thông số hiện tại (`config/enhancement.yml`) & Toán học Pity (`Calculated`)

| Transition | Stone | `stone-cost` | `gold-cost` | `success-rate` | `pity-threshold` | `E[Attempts]` | `E[Stones]` | `E[Gold]` | `Max Stones (Pity)` | `Max Gold (Pity)` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `T1 -> T2` | `stone_t1` | `2` | `200` | `0.85` | `3` | `1.1725` | `2.35` | `234.50` | `6` | `600` |
| `T2 -> T3` | `stone_t2` | `3` | `400` | `0.70` | `4` | `1.4170` | `4.25` | `566.80` | `12` | `1,600` |
| `T3 -> T4` | `stone_t3` | `4` | `800` | `0.55` | `5` | `1.7846` | `7.14` | `1,427.70` | `20` | `4,000` |
| `T4 -> T5` | `stone_t4` | `5` | `1,500` | `0.40` | `6` | `2.3834` | `11.92` | `3,575.04` | `30` | `9,000` |
| `T5 -> T6` | `stone_t5` | `6` | `3,000` | `0.25` | `8` | `3.5995` | `21.60` | `10,798.65` | `48` | `24,000` |
| `T6 -> T7` | `stone_t6` | `8` | `6,000` | `0.15` | `10` | `5.3542` | `42.83` | `32,125.02` | `80` | `60,000` |
| **1 Item (`T1->T7`)** | — | — | — | — | — | **`15.7112`** | **`90.08`** | **`48,727.71`** | **`196`** | **`99,200`** |
| **Full 7-Slot Loadout** | — | — | — | — | — | **`109.98`** | **`630.57`** | **`341,094.00`** | **`1,372`** | **`694,400`** |

### 3.2 So sánh `85/70/55/40/25/15` (hiện tại) vs `90/80/70/60/45/30` (đề xuất trước)

| Metric | Current (`85/70/55/40/25/15`) | Earlier Proposal (`90/80/70/60/45/30`) | Chênh lệch |
|---|---:|---:|---:|
| Expected Attempts (`1 item`, `T1->T7`) | `15.7112` | `10.8857` | `+44.3%` lượt thử |
| Expected Stones (`1 item`, `T1->T7`) | `90.08` | `59.10` | `+52.4%` đá |
| Expected Gold (`1 item`, `T1->T7`) | `48,727.71` | `30,396.93` | `+60.3%` Gold |
| Expected Gold (`7-slot loadout`) | `341,094.00` | `212,778.53` | `+128,315.47` Gold |

### 3.3 Giải thích `stone_t7` trong Registry & Đề xuất sử dụng (KHÔNG mở tier sau `T7`)

- **Hiện trạng:** `tier-upgrades` có 6 bước (`T1->T2`..`T6->T7`) dùng `stone_t1..stone_t6`, trong khi `config/items.yml` có `stone_t1..stone_t7` và `stone-fusion` cho phép ghép 5 `stone_t6` -> 1 `stone_t7` (`max-tier: T7`). Do đó `stone_t7` hiện chưa có điểm tiêu thụ trực tiếp.
- **Đề xuất (`PROPOSED / PENDING_OWNER`):**
  1. Giữ nguyên `T7` là giới hạn tối đa (`M3-Q04=B`, tuyệt đối không tạo `T7->T8`).
  2. Gắn `stone_t7` làm **catalyst tùy chọn cho `T6->T7` (tăng tỷ lệ hoặc giảm Gold)** hoặc **Rune Infusion Guarantee / Broken Socket Repair catalyst** cho trang bị `T7`.

---

## 4. `P07` — Seven-World Materials (14), 18 T1 Recipes, Repair, Rune & Fusion (`PENDING_OWNER`)

### 4.1 14 Nguyên liệu theo 7 Thế giới (7 Worlds × 2 Materials/World)

| World (`floor`) | World Name | Race | Material 1 | Material 2 |
|---:|---|---|---|---|
| `1` | `Valthera` | Human | `mat_floor_01` (Ashen Iron Shard) | `mat_floor_02` (Mossy Stone Core) |
| `2` | `Sylvaris` | High Elf | `mat_floor_03` (Crypt Bone Fragment) | `mat_floor_04` (Sunken Copper Ingot) |
| `3` | `Khaz Drumm` | Dwarf | `mat_floor_05` (Blighted Resin) | `mat_floor_06` (Ember Cinder) |
| `4` | `Drak'Thar` | Drakari | `mat_floor_07` (Frostbitten Crystal) | `mat_floor_08` (Obsidian Plate) |
| `5` | `Fenrir` | Beastfolk | `mat_floor_09` (Stormforged Coil) | `mat_floor_10` (Abyssal Pearl) |
| `6` | `Noctharis` | Umbrakin | `mat_floor_11` (Solar Brass) | `mat_floor_12` (Voidtouched Silk) |
| `7` | `Aurelion` | Seraphim | `mat_floor_13` (Starsteel Alloy) | `mat_floor_14` (Eternal Aether Heart) |

- **Progression Eligibility (đã sửa trong `config/recipes.yml`):** 4 vũ khí khởi đầu (`wpn_vanguard_greatsword`, `wpn_arcanist_staff`, `wpn_ranger_longbow`, `wpn_warden_tower_mace`) và 4 mảnh giáp `armor_ashen_*` đều chỉ dùng `mat_floor_01` + `mat_floor_02` (World 1: `Valthera`), đảm bảo người chơi mới không bị kẹt trang bị cơ sở bởi thế giới chưa mở khóa.
- **Repair, Rune Infusion & 5:1 Fusion (`config/enhancement.yml`, `PENDING_OWNER`):**
  - `stone-fusion`: `ratio = 5` (`LOCKED M3-Q02=A`), `gold-cost = 100`, `max-tier = T7`. (Với tỷ lệ `5:1`, ép 1 viên `stone_t6` từ `stone_t1` tốn `5^5 = 3,125` `stone_t1` + `78,100g` phí fusion — do đó `stone-fusion` chỉ thực tế để dồn dư thừa giữa 1–2 tier liền kề, không thay thế việc farm đá đúng tầng).
  - `repair`: `base-gold-cost = 10`, `gold-per-durability = 2` (sửa 10% durability mất `~10–16` điểm = `30–42g`).
  - `rune-infusion`: `unlock-socket-gold-cost = 250`, `infusion-gold-cost = 300`, `infusion-success-rate = 0.75`, `repair-broken-socket-gold-cost = 500`, `broken-socket-on-fail = true`.

---

## 5. Bảng tổng hợp `P05–P07` (Hiện tại vs Đề xuất điều chỉnh)

| Mã | Tham số | Giá trị hiện tại (`YAML`) | Đề xuất điều chỉnh (`PROPOSED`) | Lý do & Tác động | Status |
|---|---|---|---|---|---|
| `P05` | `acc_ashen_ring`, `ashen_sentinel_set` (4pc) | Ring `str: 3.0`, 4pc `str: 6.0` | Thêm nhánh phụ kiện/set `DEX` & `INT` hoặc đổi 4pc thành adaptive primary stat | Tránh thiên lệch `STR` cho Vanguard; giải quyết thiếu hụt `DEX` của Ranger ở loadout chung | `PENDING_OWNER` |
| `P05` | 12 tên vũ khí (`Ashen *`) | Tên mẫu `Ashen *` | Đối chiếu asset thực tế trong Drive `1yuLx29y...` | Chốt tên hiển thị khớp model 3D trước khi mở pack | `PENDING_OWNER` |
| `P06` | `tier-upgrades` `success-rate` | `0.85 / 0.70 / 0.55 / 0.40 / 0.25 / 0.15` | Giữ `85..15` (hardcore) hoặc dùng `90 / 80 / 70 / 60 / 45 / 30` | `85..15` tốn `48,728g`/item (`341,094g`/7-slot) vs `30,397g`/item (`212,779g`/7-slot); chờ drop rate M4 (`P08`) để chốt | `PENDING_OWNER` |
| `P06` | `stone_t7` usage | Chưa có công thức tiêu thụ | Dùng `stone_t7` làm catalyst sửa Broken Socket / T7 Rune Guarantee | Tận dụng toàn bộ 7 tier đá mà không thêm nâng cấp sau `T7` | `PENDING_OWNER` |
| `P07` | 14 Materials `floor` mapping | Đã sửa thành `7` worlds × `2` (`floor: 1..7`) | Giữ `7` worlds × `2`, gắn `world-id` rõ trong M4 loot tables | Khớp 100% `MASTER_BLUEPRINT.md` (7 thế giới) | `PENDING_OWNER` |
| `P07` | 18 T1 Recipes `material-a/b` | 4 starter weapons + 4 armor dùng World 1 | Xem xét hạ yêu cầu World 4–6 của 10 recipe phụ nếu muốn mở sớm hơn | Không chặn người chơi mới ở World 1; giữ progression cho vũ khí biến thể | `PENDING_OWNER` |
| `P08` | Mob Drop Tables & Anti-Farm | `DEFERRED_M4` | Thiết kế tại M4 dựa trên chi phí `90.08` đá/item (`630.57` đá/7-slot) | Chưa có drop rate M4 nên chưa tuyên bố kinh tế đã cân bằng | `DEFERRED_M4` |
