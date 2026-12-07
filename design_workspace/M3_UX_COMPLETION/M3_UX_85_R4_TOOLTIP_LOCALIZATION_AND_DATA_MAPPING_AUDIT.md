# M3_UX_85_R4_TOOLTIP_LOCALIZATION_AND_DATA_MAPPING_AUDIT.md

**Milestone:** M3-UX-S0 (Revision R4)  
**Source Evidence:** `board:#171`, `board:#173`, `asset_workspace/m3_ux/r4/manifests/R4_TOOLTIP_DATA_CONTRACT_AUDIT.json`, `asset_workspace/m3_ux/r4/manifests/R4_NATIVE_TOOLTIPS.json`

---

## 1. RPG Data Contract Audit (`DISC-01` through `DISC-12`)

All 30 R3 tooltip specs were audited against `config/{items,runes,enhancement,skills,races,classes,stats}.yml` and Java contracts (`ItemTemplate`, `ItemBuilder`, `EquipmentManager`, `WeaponPowerBridge`, `TierUpgradeEngine`, `EquipmentStatProvider`, `Tier`, `Rarity`, `SkillDefinition`). **12 discrepancies** were documented and resolved (`ALL_12_DISCREPANCIES_FIXED_IN_R4_NATIVE_TOOLTIPS`):

- `DISC-01`, `DISC-11`: Omitted `Rarity` multipliers on `cat_WEAPON` & `variant_*`, plus raw Java method name (`scaledWeaponPower`) leak.
- `DISC-02`, `DISC-06`, `DISC-07`: `scaledStats` & durability mismatches on `cat_HELMET`, `cat_RING`, `cat_AMULET`.
- `DISC-03`: Fabricated `RES` stat on `cat_CHESTPLATE`.
- `DISC-04`, `DISC-05`: Wrong `base-max-durability` on `cat_LEGGINGS` (135 vs. 140) and `cat_BOOTS` (115 vs. 110).
- `DISC-08`, `DISC-09`: Rune scaling formula & omitted skill level growth on `arcane_bolt`, plus raw English labels.
- `DISC-10`: 4-socket-state violation on 3-socket `sockets_3_weapon_all_states` & Ruby rarity mismatch.
- `DISC-12`: Raw English enum names (`COMMON..MYTHIC`, `T1..T7`) in player-facing text.

## 2. Native Vietnamese `ashen:bronze` Tooltips (31 Specs)

- **Localization:** Replaced all raw English enums/states with natural Vietnamese (`Sức mạnh vũ khí`, `Đại kiếm`, `Hiếm`, `Sử Thi`, `Huyền Thoại`, `Thần Thoại`, `Đã khảm`, `Có thể khảm`, `Chưa mở khóa`, `Ô Rune bị hỏng`), while preserving stat abbreviations (`STR`, `VIT`, `DEF`, `RES`, `AGI`, `WIS`, `CRIT`).
- **Structure:** 8-section hierarchy, concise material tooltip (`cat_MATERIAL`), max 3 socket states on 3-socket items, `[DỮ LIỆU MÔ PHỎNG]` footer, and isolated `attribute_modifiers` hiding on mock datapack items (`ItemBuilder.java` untouched).
- **Sprites & Previews:** 18 `ashen:bronze` tooltip sprites copied to `prototype_pack_r4/assets/ashen/textures/gui/sprites/tooltip/`, plus 31 PNGs & 3 contact sheets in `r4/textures/tooltips/`.
- **Visual QA (`board:#173`):** Gate 1 `95/100`, Gate 2 `94/100`, Gate 4 `95/100`, Gate 5 `PENDING`, Gate 6 `PENDING_OWNER`.
