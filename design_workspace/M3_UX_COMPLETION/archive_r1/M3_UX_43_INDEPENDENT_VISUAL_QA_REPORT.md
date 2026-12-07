# M3_UX_43 — Domain B: Race/Gender Character Models Report

> **Owner:** `AGENT-03` (`character-artist`, `#67`)  
> **QA:** `AGENT-07` (`#73`) · `AGENT-08` (`#72`)  
> **Status:** `ACTUAL_COMPLETED` · `INTERNAL_QA_PASSED` · `AWAITING_OWNER_ACCEPTANCE` · `CLIENT_TEST_PENDING`

## 1. Deliverables & Counts
- **14/14 Race×Gender 3D Voxel Models** (`{human, high_elf, dwarf, drakari, beastfolk, umbrakin, seraphim} x {male, female}`):
  - Script: `asset_workspace/m3_ux/scripts/build_domain_b_characters.py`
  - `.blend`: 14 files in `asset_workspace/m3_ux/blender/characters/<id>_r1.blend`
  - Atlases: 14 `64x64` RGBA `sRGB` `Closest` PNGs in `asset_workspace/m3_ux/textures/characters/`
  - Renders & Stats: 98 PNGs (7 views/model: `front, back, left, right, three_quarter, transparent, uv`) + 14 `*_stats.json` in `renders/characters/<id>/`.
- **Geometry Totals**: Min `180` tris, Max `372` tris, Total `3,852` tris; 0 `ngons`, 0 `non_manifold_edges`, 0 `zero_area_faces`, 14/14 `transforms_applied=true`.
- **Design Notes**: `asset_workspace/m3_ux/renders/characters/CHARACTER_DESIGN_NOTES.md` documents inferred back/side geometry where `VREF-UI-MAIN` only provided 2D front/3/4 references.

## 2. QA Summary
- **Visual QA (`#73`)**: `INTERNAL_QA_PASSED` (**94/100 avg**, 0 critical/high defects). Verified Classic 4px vs Slim 3px arms, pointed ears (`high_elf`), stout 28px proportions (`dwarf`), asymmetric dragon-scale arm & tail (`drakari`), wolf/fox ears & tail (`beastfolk`), obsidian horns & silver-white bob (`umbrakin`), and floating halo + 4-tier wings (`seraphim`).
- **Tech QA (`#72`)**: `BLENDER_RENDER_VALIDATED`; `EXPORT_STATIC_VALIDATED` is N/A (showcase/Domain C+D basis; entity rig export is out of S0 scope); `CLIENT_TEST_PENDING` for future BetterModel integration.
