# M3_UX_60_R3_WEAPON_PILOT_AND_128PX_TEXTURES.md

> **Work Package:** M3-UX-S0 (Revision 3)  
> **Purpose:** R3 9-weapon pilot overhaul with 128x128 painted pixel-art atlases, calibrated 1.21.4 display transforms, and 1280x720 fp_preview renders.

## Pilot Scope (9 Representative Weapons)
1. `human_vanguard_t1`
2. `human_vanguard_t7`
3. `seraphim_vanguard_broadsword_t1`
4. `seraphim_vanguard_broadsword_t7`
5. `dwarf_vanguard_t1`
6. `drakari_arcanist_t1`
7. `umbrakin_warden_t1`
8. `high_elf_ranger_t1`
9. `human_vanguard_warhammer_t1`

## Technical Improvements Over R2
- Replaced 64x64 8-swatch diagonal boxes (`R3-DEF-002`) with bespoke `128x128` painted pixel-art atlases featuring hammered steel bevels, central fuller grooves, runes, wrapped leather grips, gold filigree, and faceted gem cores.
- Calibrated `firstperson_righthand` scale to `[0.36..0.40]` (`R3-DEF-001`, `R3-DEF-011`) and verified `1280x720` `*_fp_preview.png` renders: center crosshair (`+`) is 100% unobstructed across all `9/9` pilot weapons.
- **Visual QA (`board:#141`):** `PASS_WITH_EVIDENCE (93/100)`, `0 Critical/High` defects.
