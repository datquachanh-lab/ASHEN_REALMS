# M3_UX_61_R3_ARMOR_PILOT_AND_WORN_PREVIEW.md

> **Work Package:** M3-UX-S0 (Revision 3)  
> **Purpose:** R3 Human Vanguard T1 & T7 armor pilot (8 pieces), 16/16 64x32 alpha=0 face-cutout fix, and 1:1 Vanilla Biped worn previews.

## Scope & Deliverables
- **3D Armor Pilot (8 pieces):** `human_vanguard_t1_{helmet,chestplate,leggings,boots}` and `human_vanguard_t7_{helmet,chestplate,leggings,boots}` with bespoke `128x128` atlases, zero floating cubes, and calibrated transforms.
- **64x32 Worn Armor Fix (`R3-DEF-003..005`):**
  - Hand-painted UV-accurate `64x32` `humanoid/` & `humanoid_leggings/` PNGs for `human_vanguard_t1` (steel/navy/bronze) and `human_vanguard_t7` (sovereign gold/azure runes/crowned hat-layer).
  - Fixed `alpha=0` face cutout `(8,8)-(16,16)` across **all `16/16`** `humanoid/` equipment sets in `prototype_pack_r3/`.
- **Vanilla Biped Worn Previews:** Rendered `human_vanguard_t{1,7}_vanilla_worn_preview.png` in Blender on a 1:1 MC biped inner+outer mesh.
- **Visual QA (`board:#145`):** `PASS_WITH_EVIDENCE (94/100)`, `0 Critical/High` defects.
