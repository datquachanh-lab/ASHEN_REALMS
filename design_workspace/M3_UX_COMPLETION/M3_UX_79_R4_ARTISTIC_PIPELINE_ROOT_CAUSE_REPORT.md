# M3_UX_79_R4_ARTISTIC_PIPELINE_ROOT_CAUSE_REPORT.md

**Milestone:** M3-UX-S0 (Revision R4)  
**Source Evidence:** `board:#170`, `asset_workspace/m3_ux/r4/manifests/R4_PIPELINE_ROOT_CAUSE_AUDIT.json`  
**Audited Scripts:** `ashen_r3_kit.py`, `build_r3_worn_armor.py`, `build_r3_1_characters.py`, `build_domain_b_characters_r2.py`

---

## 1. Executive Summary

Static source inspection of the R3 / R3.1 Python generation scripts identified **5 structural defect categories** (`HIGH` severity) that caused mechanical, repetitive, or palette-drifted textures across weapons, armor, and characters.

## 2. Five Root-Cause Categories

1. **Waffle Grids & 16-Box Accent Strips (`ashen_r3_kit.py`)**
   - `PixelCanvas.paint_guard_filigree` (lines 291–320, specifically 314–317) on `UV128_GUARD = (48, 0, 80, 32)`: `(lx % 8 == 0 or ly % 8 == 0)` partitioned the 32x32 tile into a 4x4 grid of 8x8 cells, and `(lx % 8 in (3, 4) and ly % 8 in (3, 4))` stamped a 2x2 bright dot in every cell center.
   - `PixelCanvas.paint_accent_strip` (lines 499–526, specifically 520–523) on `UV128_T7_ACCENT` and `UV128_STRING_TRIM`: `lx % 8 in (0, 7)` divided the 128px strip into 16 identical boxes with 2x4 dots inside each cell.
2. **Barcode Stripes (`ashen_r3_kit.py`, `build_r3_1_characters.py`)**
   - `PixelCanvas.paint_secondary_surface` (lines 469–497, specifically 494–496) on `UV128_SECONDARY`: `stripe = (lx if grain_dir == 'vertical' else ly) % 6` created uniform 1px dark/light bands every 6px.
   - `_paint_cape_tile` (lines 510–520) used 1D `math.sin(lx * 0.55)` with zero `ly` variation; `_paint_hair_tile` (lines 186–217) used `sx = (lx + wave) % 8`.
3. **`(x + y) % 2` Checkerboards (`build_r3_worn_armor.py`, `build_r3_1_characters.py`)**
   - `paint_vanguard_humanoid_64x32` (lines 180–183) and `paint_vanguard_leggings_64x32` (lines 234–236) used `(x + y) % 2 == 0` for chainmail sleeves `(40,24)-(56,28)` and inner thighs `(8,20)-(12,25)`.
   - `build_r3_1_characters.py` had 6 separate `(lx + ly) % 2 == 0` parity branches (lines 262, 401, 427, 433, 446, 513).
4. **Uniform Character Filigree Stamps (`build_r3_1_characters.py`)**
   - `_paint_armor_tile` (lines 347–368) hardcoded a framed box with 4 corner rivets at `(4, 27) x (4, 27)` and fixed diagonal sheen, called for up to 9 of 16 atlas tiles in `create_character_atlas_r3_1` (lines 523–586).
   - `capturing_build_voxel_batch` (lines 744–776) mapped full `[0..1]` tile UVs onto every cuboid face regardless of dimensions.
5. **Seraphim & Drakari Palette Drift (`build_r3_1_characters.py` inheriting `build_domain_b_characters_r2.py`)**
   - `seraphim_male` inherited `skin: ('#524844', '#383230', '#221E1C')` (charcoal hack) causing dark patches on neck/hands, amber-gold robes instead of ivory-white, and `Hood_Cowl` referencing `UV_CAPE` when `cape: False`.
   - `seraphim_female` hair and trim shared nearly identical yellow-gold hues, washing out contrast.
   - `drakari_male` & `drakari_female` used bright neon orange/yellow chest cross accents instead of dark obsidian-gold dragon rib plates.

## 3. R4 Architectural Fix

R4 decoupled all generators from R2/R3.1 (`ashen_r4_art_kit.py`, `build_r4_pilot_weapons.py`, `build_r4_armor_pilot.py`, `build_r4_characters.py`), banning modulo-8 grids, modulo-6 stripes, `(x+y)%2` parity, and generic 4-corner-rivet stamps.
