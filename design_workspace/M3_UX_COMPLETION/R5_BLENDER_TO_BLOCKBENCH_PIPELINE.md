# R5_BLENDER_TO_BLOCKBENCH_PIPELINE.md

**Milestone:** M3-UX-S0 (Revision R5)  
**Source Evidence:** `board:#196`, `board:#200`, `board:#204`, `R5_PILOT3_BUILD_MANIFEST.json`, `asset_workspace/m3_ux/r5/scripts/export_r5_bbmodel.py`  
**QA Status (`BLENDER_TO_BBMODEL_PIPELINE_QA`):** `PASS` (8/8 R5 `.bbmodel` files exported and loaded by BetterModel 2.2.0 with 0 errors)

---

## 1. Pipeline Overview

R5 establishes a deterministic Blender 5.3.0 → Blockbench `.bbmodel` (`4.10`, `bedrock`) → BetterModel `2.2.0` pipeline:

1. **Source Authoring (Blender 5.3.0):**
   - Character builder: `asset_workspace/m3_ux/r5/scripts/build_r5_pilot_characters.py`
   - Armor builder: `asset_workspace/m3_ux/r5/scripts/build_r5_armor_pilot.py`
   - Pixel-art textures authored in sRGB with `Closest` (nearest-neighbor) interpolation (`128x128` for standalone characters & armor, `256x128` atlases for equipped character+armor variants).
2. **Exporter (`asset_workspace/m3_ux/r5/scripts/export_r5_bbmodel.py`):**
   - `format_version`: `"4.10"`
   - `model_format`: `"bedrock"`
   - `box_uv`: `false` (per-face pixel-accurate UV mapping)
   - Embedded base64 PNG texture directly inside the `.bbmodel` `textures` array.
   - Blender 5.3 channelbag animation extraction for all 12 actions (`idle`, `walk`, `run`, `jump`, `fall`, `landing`, `sneak`, `turn`, `equip_interact`, `rpg_skill`, `dash`, `defeat`).
   - Preserves BetterModel `BoneTag` naming (`h_head`, `b_hitbox`, `p_seat`, `pri_weapon`, `pli_offhand`, `cape_back`, and `armor_helmet`/`armor_chest`/`armor_leggings`/`armor_boots`).
3. **BetterModel Ingestion & Pack Build:**
   - Copied all 8 R5 `.bbmodel` files into `.runtime_sandbox/m3_ux_r5_bettermodel/plugins/BetterModel/models/`.
   - `bm reload` completed in `403ms` (`134ms` assets + `270ms` packing), producing `build.zip` (`3,039,947` bytes, `6,287` entries) with **0 load errors**.

---

## 2. Exported R5 `.bbmodel` Inventory (8/8 Verified)

| Model ID | Category | Elements | Bones/Locators | Animations | Texture |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `human_male.bbmodel` | Character (Classic-4px) | 14 | 20 | 12 | `human_male_128.png` |
| `umbrakin_female.bbmodel` | Character (Slim-3px) | 23 | 20 | 12 | `umbrakin_female_128.png` |
| `seraphim_male.bbmodel` | Character (Classic-4px) | 26 | 20 | 12 | `seraphim_male_128.png` |
| `human_vanguard_t1_armor.bbmodel` | Standalone Armor T1 | — | `armor_*` | 12 | `human_vanguard_t1_armor_128.png` |
| `human_vanguard_t7_armor.bbmodel` | Standalone Armor T7 | — | `armor_*` | 12 | `human_vanguard_t7_armor_128.png` |
| `human_male_vanguard_t1.bbmodel` | Equipped Character + T1 | — | 20 + `armor_*` | 12 | `human_male_vanguard_t1_atlas_256x128.png` |
| `human_male_vanguard_t7.bbmodel` | Equipped Character + T7 | — | 20 + `armor_*` | 12 | `human_male_vanguard_t7_atlas_256x128.png` |
| `umbrakin_female_vanguard_t1.bbmodel` | Equipped Slim + T1 | — | 20 + `armor_*` | 12 | `umbrakin_female_vanguard_t1_atlas_256x128.png` |
