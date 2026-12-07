# M3_UX_42 — Domain A: Weapons 3D & 2D Fallback Report

> **Owner:** `AGENT-02` (`weapon-artist`, `#51`, `#57`, `#64`)  
> **QA:** `AGENT-07` (`#55`, `#62`, `#66`) · `AGENT-08` (`#54`, `#61`)  
> **Status:** `ACTUAL_COMPLETED` · `INTERNAL_QA_PASSED` · `AWAITING_OWNER_ACCEPTANCE` · `CLIENT_TEST_PENDING`

## 1. Deliverables & Counts
- **40 3D Voxel Weapons** (`blender/weapons/*_r1.blend`, `textures/weapons/*.png` `64x64` sRGB Closest):
  - **4 Seraphim Pilot T1** (`#51`): `seraphim_vanguard_broadsword_t1` (24 cuboids, 288 tris), `seraphim_arcanist_focus_t1` (30 cuboids, 360 tris), `seraphim_ranger_bow_t1` (29 cuboids, 348 tris), `seraphim_warden_mace_t1` (26 cuboids, 312 tris).
  - **24 Remaining Racial T1** (`#57`): `{human, high_elf, dwarf, drakari, beastfolk, umbrakin} x {vanguard, arcanist, ranger, warden}_t1` via `build_domain_a_weapons.py`.
  - **12 T2–T7 Tier Evolution Showcase Models** (`#57`): `seraphim_vanguard_broadsword_t2..t7` and `human_vanguard_t2..t7` (incl. `ART-D01` T6/T7 extensions) + `tier_atlas_matrix.json` & 7 `tiers/tier_t{1..7}_trim.png`.
- **320 Renders & 40 Stats JSONs**: 8 views per model (`front, back, left, right, three_quarter, transparent, icon, uv`) in `renders/weapons/<id>/`.
- **Geometry Totals**: Min `192` tris, Max `396` tris, Total `11,940` tris; 0 `ngons`, 0 `non_manifold_edges`, 0 `zero_area_faces`, 40/40 `transforms_applied=true`.
- **28 `256x256` 2D Fallback Icons (`OPEN-UX-S0-03`)**: `textures/weapons/fallback_256/<race>_<class>.png` and `prototype_pack/assets/ashen/textures/item/weapon/<race>_<class>.png`.
- **Minecraft `1.21.4` Pack**: 68 `items/weapon/*.json` (40 3D + 28 2D fallback) + 68 `models/item/weapon/*.json` (`0` syntax/rotation/bounds/UV errors).

## 2. QA & Defect Resolution
- **Visual QA (`93–95/100`)**: Pilot 4 scored `95, 95, 93, 95`; sampled racial T1 & T6/T7 scored `93–95/100`.
- **Defect `DEF-UX-S0-WPN-FALLBACK-01` (MEDIUM, `#62`)**: Initial `fallback_256` crops retained dark boxes/text from concept sheets. Fixed in `#64` from clean transparent `*_icon.png` renders (`NEAREST` resampling, `alpha=0`); verified `PASS` in `#66`.
