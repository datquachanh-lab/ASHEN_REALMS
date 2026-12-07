# M3_UX_78_R3_1_FINAL_REAL_CLIENT_DEFECT_REGISTER.md

**Milestone:** M3-UX-S0 (Revision R4)  
**Source Evidence:** `board:#170`, `board:#171`, `board:#174`, `board:#178`, `board:#182`, `asset_workspace/m3_ux/r4/manifests/R4_PIPELINE_ROOT_CAUSE_AUDIT.json`, `asset_workspace/m3_ux/r4/manifests/R4_TOOLTIP_DATA_CONTRACT_AUDIT.json`  
**Status:** ALL_R3_1_DEFECTS_ADDRESSED_IN_R4 (Static & Sandbox Verified; `CLIENT_TEST_PENDING`; `PENDING_OWNER`)

---

## 1. Summary of R3 / R3.1 Real-Client & Artistic Defects Resolved in R4

R4 was initiated to eliminate the systemic procedural pattern defects, reference-fidelity drifts, and RPG data-contract mismatches observed in R3 / R3.1 before live client retesting.

| Defect ID | Category | R3 / R3.1 Symptom | R4 Resolution | R4 Status |
| :--- | :--- | :--- | :--- | :--- |
| `DEF-R31-ART-01` | Waffle Grids (`ashen_r3_kit.py`) | Modulo-8 grid dividers + `2x2` centered dots created 4x4 waffle grids on `UV128_GUARD` and 16-box repeating strips on `UV128_T7_ACCENT` / `UV128_STRING_TRIM`. | Replaced with `ashen_r4_art_kit.py` directional top-left metallic shading gradients, beveled chamfers, and asymmetric scrollwork/runes. | `FIXED_IN_R4` |
| `DEF-R31-ART-02` | Barcode Stripes (`ashen_r3_kit.py`, `build_r3_1_characters.py`) | Modulo-6 axial striping (`lx % 6`) and 1D `math.sin(lx * 0.55)` painted uniform parallel barcode lines on secondary surfaces, capes, and hair. | Replaced with multi-octave seeded grain, vertical fold tapers, hem wear, and organic strand clusters. | `FIXED_IN_R4` |
| `DEF-R31-ART-03` | `(x+y)%2` Checkerboards (`build_r3_worn_armor.py`, `build_r3_1_characters.py`) | Direct parity checks created harsh 1px checkerboards on 64x32 armor sleeves/thighs, Umbrakin visor, Beastfolk medallion, Drakari harness, Human/Dwarf crest, and cape borders. | Replaced with shaded layered plate/scale sleeves and deliberate pixel-art shading across all 16 equipment sets and 14 characters. | `FIXED_IN_R4` |
| `DEF-R31-CHR-01` | Uniform Filigree Stamps (`build_r3_1_characters.py`) | `_paint_armor_tile` stamped a 4-corner-rivet box onto up to 9/16 atlas tiles and `capturing_build_voxel_batch` squashed full `[0..1]` UVs onto thin cuboids. | Decoupled `build_r4_characters.py`; painted bespoke 32x32 material tiles per race/slot (cloth, plate lames, leather, scales, fur, feathers). | `FIXED_IN_R4` |
| `DEF-R31-CHR-02` | Seraphim & Drakari Palette Drift | `seraphim_male` had dark charcoal skin bleed + amber robes instead of ivory-white hood/robes; Seraphim halos were dark brown; `drakari_male` had bright yellow chest cross. | `seraphim_male` given ivory-white draped hood, warm-shadowed face, glowing golden eyes; luminous pale-gold halos on M/F; dark obsidian-gold dragon rib plates on Drakari. | `FIXED_IN_R4` |
| `DEF-R31-CHR-03` | Missing Silhouettes & Gallery Overlap | Missing capes on Human/High Elf/Dwarf/Umbrakin; flat Umbrakin horns; flat Beastfolk ears/tails; overlapping gallery text labels. | Added flowing/tattered capes, 5-segment curved Umbrakin horns, fluffy Beastfolk ears/tails; non-overlapping 6.0m/2.2m gallery (`tag=ashen_r4_gallery`). | `FIXED_IN_R4` |
| `DEF-R31-TTP-01` | Data Contract & Localization (`DISC-01..12`) | 12 discrepancies across `items.yml`/`runes.yml`/`skills.yml` (omitted Rarity multipliers, fabricated `RES` on chestplate, wrong leggings/boots durability, 4 states on 3-socket item, raw English enums). | Audited all 30 R3 specs against configs & Java contracts; produced 31 native Vietnamese `ashen:bronze` tooltips (`R4_NATIVE_TOOLTIPS.json`) with `DISC-01..12` fixed. | `FIXED_IN_R4` |
| `DEF-R31-ARM-01` | 3D Worn Armor Geometry | Vanilla Minecraft 1.21.4 `equipment/` renders flat `64x32` biped textures only (cannot render 3D chest/legs/boots). | Separated `NATIVE_EQUIPMENT_TEXTURE_QA` (`PASS`, 93/100) from `CUSTOM_WORN_GEOMETRY_QA` (`CLIENT_LIMITATION`); documented in `M3_UX_83`. | `CLIENT_LIMITATION` |
| `DEF-R31-UI-01` | Full Bronze HUD & Blacksmith | `VREF-HUD-BRONZE` and `VREF-BLACKSMITH-BRONZE` full layouts deferred out of M3-UX-S0 scope. | Preserved `staging/VREF-UI-MAIN/` (29 files) and 6 Blacksmith tabs (`CRAFT_T1..STAT_PREVIEW`) untouched. | `BLOCKED` |
