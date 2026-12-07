# M3_UX_77_R3_CHARACTER_ARTISTIC_AUDIT_AND_UPGRADE.md

> **Work Package:** M3-UX-S0 (Revision 3 — Hotfix 01 / R3.1)  
> **Scope:** 14-Race Character Artistic Upgrade (`64x64` -> `128x128`), Reference Comparison vs `VREF-UI-MAIN/*.webp` + Owner Screenshot, and 7-Axis QA Scorecard  
> **Overall Verdict:** `CONDITIONAL_PASS` (Static Prototype Hotfix Ready for Owner Retest; Not Final Hero-Craft / Not Playable Rig)

## 1. Trigger & R3.1 Upgrade Scope
The Owner's live-client R3 screenshot (`media_1796579935125_cb1fe1a8.jpg`) revealed that `seraphim_male` rendered with a flat black box face and two yellow dots, alongside R3's coarse `64x64` character textures. In Hotfix 01 (R3.1), all **14 character models** (`7` races × `Male`/`Female`) were upgraded into `asset_workspace/m3_ux/r3/blender/characters/*_r3_1.blend` with:
- **`128x128` `Closest` `sRGB` pixel-art textures** (`asset_workspace/m3_ux/r3/textures/characters_r3_1/*.png`): ornate armor filigree, layered belts/sashes, expressive eyes/brows and facial shading, braided Dwarf hair/beards, Drakari overlapping scales, Beastfolk fur shading + draped fur collar, Seraphim feathered wings + radiant halo corners, and **`seraphim_male` fixed** from a flat black box face to a warm-shadowed hooded face with glowing golden eyes.
- **Refined voxel geometry** (ears, horns, tails, feathered wings, halos, draped hoods) strictly within Minecraft `[-16, 32]` bounds and valid `{-45, -22.5, 0, 22.5, 45}` rotations.
- **Evidence & Pack**: `asset_workspace/m3_ux/r3/renders/characters_r3_1/character_14_reference_comparison_sheet.png` (Original `VREF-UI-MAIN` vs R2 vs R3 vs R3.1), `R3_1_CHARACTER_EXPORTS.json`, and `ASHEN_REALMS_M3_UX_S0_R3_PROTOTYPE_PACK_HOTFIX_01.zip` (`254` entries, `743,562` bytes, `testzip() == None`, SHA-256: `146024E54A2B84DF782741854AAD9073AEDB27D179289B8E4CB563D40032FEF7`).

## 2. 14-Race Export & Reference Comparison Summary (`R3_1_CHARACTER_EXPORTS.json`)
All 14 exports are `STATIC_DISPLAY_ONLY` (`pack_format: 46`, `128x128` `Closest` `sRGB`, `within_mc_16_32_bounds: true`, `rotations_valid: true`):

| Character ID | Arm Type | Elements | Tris | MC Bounds (`min` .. `max`) | Status vs `VREF-UI-MAIN/*.webp` |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `human_male` | Classic (4px) | 17 | 204 | `[-0.75, -8.0, 3.5]` .. `[16.75, 25.0, 12.5]` | 128px filigree plate; missing cloak/cape |
| `human_female` | Slim (3px) | 18 | 216 | `[0.25, -8.0, 3.5]` .. `[15.75, 24.5, 14.5]` | 128px layered hair/tunic; reduced cloak |
| `high_elf_male` | Classic (4px) | 28 | 336 | `[-0.75, -8.0, 3.0]` .. `[16.75, 24.75, 12.75]` | Pointed ears + 128px trim; missing cape |
| `high_elf_female` | Slim (3px) | 29 | 348 | `[-0.5, -8.0, 3.0]` .. `[16.5, 24.75, 12.75]` | Pointed ears + 128px trim; missing cape |
| `dwarf_male` | Classic (4px) | 19 | 228 | `[-0.75, -8.0, 2.75]` .. `[16.75, 20.5, 12.5]` | Braided beard/hair; missing cloak |
| `dwarf_female` | Classic (4px) | 29 | 348 | `[-0.75, -8.0, 3.25]` .. `[16.75, 20.75, 12.75]` | Braided hair + 128px armor; missing cloak |
| `drakari_male` | Classic (4px) | 40 | 480 | `[-0.75, -8.0, 3.25]` .. `[16.75, 30.5, 22.0]` | Overlapping scales; bright yellow chest cross diverges from obsidian-gold rib plates |
| `drakari_female` | Slim (3px) | 39 | 468 | `[0.25, -8.0, 3.5]` .. `[15.75, 30.5, 22.0]` | Overlapping scales + horns/tail |
| `beastfolk_male` | Classic (4px) | 37 | 444 | `[-2.0, -8.0, 3.0]` .. `[18.0, 28.25, 20.0]` | Wolf-pelt fur shading + collar; smaller ears/tail than fluffy ref |
| `beastfolk_female` | Slim (3px) | 35 | 420 | `[-1.0, -8.0, 3.5]` .. `[17.0, 28.75, 20.0]` | Fur shading + collar; smaller ears/tail than ref |
| `umbrakin_male` | Classic (4px) | 29 | 348 | `[-0.75, -8.0, 3.25]` .. `[16.75, 31.0, 12.5]` | Straight peg horns vs curved ref horns; missing cloak |
| `umbrakin_female` | Slim (3px) | 33 | 396 | `[0.25, -8.0, 2.75]` .. `[15.75, 27.25, 13.0]` | 128px tiled filigree; peg horns; missing cloak |
| `seraphim_male` | Classic (4px) | 51 | 612 | `[-8.5, -8.0, 3.0]` .. `[24.5, 27.5, 13.0]` | **Black-box face FIXED**; golden-bronze hood diverges from ivory-white `Seraphim-Male.webp`; dark brown halo |
| `seraphim_female` | Slim (3px) | 53 | 636 | `[-8.5, -8.0, 3.0]` .. `[24.5, 27.5, 13.0]` | Feathered wings + halo; dark brown halo vs glowing pale gold ref |

## 3. 7-Axis QA Scorecard (Strictly Separated, Board #162)
1. **`FUNCTION_LOADING_QA`: `100/100` (`PASS`)** — `ASHEN_REALMS_M3_UX_S0_R3_TEST_DATAPACK_HOTFIX_01.zip` (`pack_format: 61`) verified in isolated Paper 1.21.4 headless sandbox (`R3_HOTFIX01_PARSER_LOG.txt`): **8/8 functions loaded, 0 parse errors**.
2. **`FUNCTION_EXECUTION_QA`: `85/100` (`PASS_HEADLESS / PENDING_CLIENT_RETEST`)** — All 8/8 `ashen_r3:*` functions executed in Paper 1.21.4 headless server without errors; live-client execution of `spawn_character_gallery` and fixed `/give` tooltips awaits Owner retest.
3. **`CHARACTER_EXPORT_QA`: `95/100` (`PASS`)** — 14/14 `STATIC_DISPLAY_ONLY` (`pack_format: 46`), `128x128` `Closest` `sRGB` textures, within MC `[-16, 32]` bounds and valid rotations; `PROTOTYPE_PACK_HOTFIX_01.zip` (`254` entries, `testzip() == None`).
4. **`CHARACTER_STATIC_RENDER_QA`: `92/100` (`PASS`)** — Crisp pixel filtering, zero z-fighting, clear Classic (4px) vs Slim (3px) differentiation, and `seraphim_male`'s flat-black-box face from `media_1796579935125_cb1fe1a8.jpg` is fixed into a warm-shadowed face with glowing golden eyes.
5. **`CHARACTER_ARTISTIC_QA`: `72/100` (`CONDITIONAL_PASS` — Prototype Acceptable, Below `VREF-UI-MAIN` Hero-Craft)** — Clear step up from R3 (`64x64`), with three honest remaining gaps:
   - **Repeated square-panel filigree stamp** on `128x128` armor tiles (`seraphim_male.png`, `drakari_male.png`, `human_male.png`, `umbrakin_female.png`) reads as uniform/tiled rather than bespoke layered armor plates.
   - **Missing capes/cloaks** on Human, High Elf, Dwarf, and Umbrakin, plus **reduced 3D armor/ear/horn/tail relief** (Umbrakin peg horns vs curved horns; Beastfolk smaller ears/tail vs fluffy reference).
   - **Color/motif divergences**: `seraphim_male` hood is golden-bronze instead of `Seraphim-Male.webp`'s ivory-white hood; Seraphim halos render dark brown instead of glowing pale gold; `drakari_male` chest has a bright yellow cross instead of dark obsidian-gold rib plates.
6. **`PLAYABLE_CHARACTER_QA`: `0/100` (`NOT_APPLICABLE / NOT_PLAYABLE`)** — All 14 assets are `STATIC_DISPLAY_ONLY` item displays with no `.bbmodel` rig, no skeletal joints, and no animations.
7. **`OWNER_ACCEPTANCE`: `PENDING_OWNER_RETEST` (`0%` verified on Hotfix 01)** — Owner's R3 screenshot (`media_1796579935125_cb1fe1a8.jpg`) predates Hotfix 01; Hotfix 01 awaits Owner live-client verification.
