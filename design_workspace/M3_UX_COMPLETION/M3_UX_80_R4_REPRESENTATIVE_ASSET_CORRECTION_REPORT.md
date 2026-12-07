# M3_UX_80_R4_REPRESENTATIVE_ASSET_CORRECTION_REPORT.md

**Milestone:** M3-UX-S0 (Revision R4)  
**Source Evidence:** `board:#174`, `board:#177`, `asset_workspace/m3_ux/r4/manifests/R4_PILOT_WEAPONS_BUILD.json`  
**Scripts:** `asset_workspace/m3_ux/r4/scripts/ashen_r4_art_kit.py`, `build_r4_pilot_weapons.py`, `build_r4_weapon_comparison.py`

---

## 1. Reformed 9 Pilot Weapons

All 9 representative pilot weapons were re-authored in Blender 5.3.0 (`asset_workspace/m3_ux/r4/blender/weapons/*_r4.blend`), textured with `128x128` `sRGB` `Closest` atlases (`r4/textures/weapons/*_128.png`), and exported to `prototype_pack_r4/assets/ashen/`:

1. `human_vanguard_t1` (Steel broadsword, royal blue grip, single focal emblem)
2. `human_vanguard_t7` (Gilded arcane-vein filigree, royal sapphire/gold)
3. `seraphim_vanguard_broadsword_t1` (Ivory & gold angelic broadsword)
4. `seraphim_vanguard_broadsword_t7` (Radiant sun-gold & amber filigree broadsword)
5. `dwarf_vanguard_t1` (Forged copper & slate bearded axe)
6. `drakari_arcanist_t1` (Obsidian & molten copper dragon-crest staff)
7. `umbrakin_warden_t1` (Shadow indigo & amethyst twinblade)
8. `high_elf_ranger_t1` (Ivory wood-leaf & emerald recurve bow)
9. `human_vanguard_warhammer_t1` (Heavy chamfered steel warhammer)

## 2. Artistic & Technical Verification

- **Artistic Reforms:** Zero waffle grids, zero `(x+y)%2` checkerboards, zero modulo-6 barcode stripes, zero flat black faces. Replaced with directional top-left metallic shading gradients, beveled steel chamfers, single focal race emblems, hand-painted glowing runes, faceted gems, and diagonal leather wraps.
- **Display Transforms:** Preserved R3's calibrated `firstperson_righthand` transforms (`scale` `0.36`–`0.40`), verified via `1280x720` `*_fp_preview.png` renders and `weapon_9_r2_r3_r4_comparison.png` (`1424x2492`).
- **MC 1.21.4 Bounds:** 9/9 models pass `oob=[]` within `[-16, 32]` and valid `{ -45, -22.5, 0, 22.5, 45 }` rotations.
- **Visual QA (`board:#177`):** Gate 1 `93/100`, Gate 2 `94/100`, Gate 3 `94/100`, Gate 4 `95/100`, Gate 5 `PENDING` (Live Client), Gate 6 `PENDING_OWNER`.
