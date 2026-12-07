# M3_UX_81_R4_CHARACTER_REFERENCE_FIDELITY_REPORT.md

**Milestone:** M3-UX-S0 (Revision R4)  
**Source Evidence:** `board:#182`, `board:#184`, `asset_workspace/m3_ux/r4/manifests/R4_CHARACTER_EXPORTS.json`  
**Scripts:** `asset_workspace/m3_ux/r4/scripts/build_r4_characters.py`, `build_r4_character_comparison_and_ui.py`

---

## 1. 14/14 Race x Gender Characters Reformed

All 14 characters (`human`, `high_elf`, `dwarf`, `beastfolk`, `drakari`, `umbrakin`, `seraphim` × `male`/`female`) were re-authored from scratch in Blender 5.3.0 (`r4/blender/characters/*_r4.blend`), decoupled from R2/R3.1 scripts, with `128x128` `sRGB` `Closest` atlases (`r4/textures/characters/*_128.png`) and 6-view renders (`r4/renders/characters/<cid>/`).

## 2. Reference Fidelity Fixes (`staging/VREF-UI-MAIN/*.webp`)

- **Material & Pattern Reform:** Removed ALL repeated 4-corner-rivet square-panel filigree stamps, `(x+y)%2` checkerboards, and 1D barcode stripes. Painted bespoke `32x32` material tiles (cloth weave, layered plate lames, leather, overlapping dragon scales, fluffy fur, feathered wings, organic hair strands, and expressive `32x32` faces).
- **Seraphim Male & Female:** `seraphim_male` now features an ivory-white draped hood/cowl, warm-shadowed face with glowing golden eyes, and ornate layered golden-bronze plate; both `seraphim_male` and `seraphim_female` feature **luminous pale-gold halos** (`#FFFDF0`/`#FEF08A`/`#FDE047`, replacing the dark brown halo) and lush multi-layered feathered wings.
- **Drakari Male & Female:** Replaced bright yellow chest cross with dark obsidian-gold dragon rib plates and crimson dragon-scale arms/tails.
- **Silhouettes & Attachments:** Added flowing/tattered capes on Human (M/F), High Elf (M/F), Dwarf (M/F), and Umbrakin (M/F); upgraded 5-segment curved sweeping Umbrakin horns and fluffy Beastfolk ears/tails.
- **Profile UI Composite:** Re-composited `asset_workspace/m3_ux/r4/textures/ui/character_profile_umbrakin_female_r4.png` (`1448x1086`) inside the Vietnamese `HỒ SƠ NHÂN VẬT` frame.

## 3. Export Classification & QA Verdict

- **Export Classification:** `STATIC_DISPLAY_ONLY` (14/14 within `[-16, 32]` MC bounds & valid rotations in `prototype_pack_r4/assets/ashen/{items,models/item,textures/item}/character/`).
- **Visual QA (`board:#184`):** Gate 1 `94/100`, Gate 2 `94/100`, Gate 3 `94/100`, Gate 4 `95/100`, Gate 5 `PENDING` (in-game player replacement `OPEN_DECISION`), Gate 6 `PENDING_OWNER`.
