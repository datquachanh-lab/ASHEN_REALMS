# M3_UX_70_R3_ASSET_COVERAGE_AND_PILOT_SCOPE.md

> **Work Package:** M3-UX-S0 (Revision 3)  
> **Purpose:** Honest accounting of R3 pilot scope vs full-pack coverage and remaining unremediated R2 assets.

## R3 Coverage Breakdown
- **Full-Pack Remediated in R3:**
  - `14/14` Characters (`STATIC_DISPLAY_ONLY` 1.21.4 exports)
  - `31/31` Skill Icons (`64x64` RGBA) + `7` Visual State Overlays
  - `16/16` Worn Armor `humanoid/` `64x32` `alpha=0` face cutouts
  - `30` Native `1.21.4` `ashen:bronze` Tooltip Specs + `18` sprite files
- **Pilot-Scope Remediated in R3 (Awaiting Owner Sign-Off Before Batch Rollout):**
  - `9` Representative Weapons (`128x128` textures + calibrated transforms + `fp_preview`)
  - `2` Armor Sets / `8` Pieces (`human_vanguard_t1`, `human_vanguard_t7` + hand-painted `64x32` worn textures)
- **Not Remediated in R3 (Flagged in `R3_GALLERY` Failed Assets):**
  - Remaining non-pilot R2 weapons still carry `R3-DEF-001`, `R3-DEF-002`, `R3-DEF-011`.
  - Remaining 14 non-pilot armor sets have `alpha=0` face cutouts fixed, but retain R2 2D styling until batch rollout.
- **Blocked:** `VREF-HUD-BRONZE`, `VREF-BLACKSMITH-BRONZE`.
