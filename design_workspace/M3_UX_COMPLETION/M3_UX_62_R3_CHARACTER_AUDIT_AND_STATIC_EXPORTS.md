# M3_UX_62_R3_CHARACTER_AUDIT_AND_STATIC_EXPORTS.md

> **Work Package:** M3-UX-S0 (Revision 3)  
> **Purpose:** R3 audit of 14/14 race x gender characters, umbrakin_male void_helm fix, Umbrakin Female profile parity, and STATIC_DISPLAY_ONLY 1.21.4 exports.

## Audit & Export Summary
- **14/14 Characters Audited:** Saved `_r3.blend` in `asset_workspace/m3_ux/r3/blender/characters/` and 3/4 renders in `r3/renders/characters/`.
- **`umbrakin_male` Fix:** Replaced solid 9x9x9 `void_helm` box with open-faced helm exposing glowing `#E879F9` visor eyes.
- **Resolves `R3-DEF-007`:** Exported `14/14` `items/character/<id>.json`, `models/item/character/<id>.json`, and `64x64` Closest sRGB `textures/item/character/<id>.png` into `prototype_pack_r3/`, strictly within `[-16, 32]` bounds and valid `{-45, -22.5, 0, 22.5, 45}` rotations.
- **Classification:** All 14 exports are explicitly labeled `STATIC_DISPLAY_ONLY` in `R3_CHARACTER_EXPORTS.json` (suitable for `item_display` / GUI / head display; cannot replace live player entity geometry without BetterModel).
- **Profile Verification:** `character_profile_umbrakin_female.png` (`1448x1086`) verified against `VREF-UI-MAIN/` (`VERIFIED_PARITY`, 1 low non-blocking label-patch advisory).
- **Visual QA (`board:#149`):** `PASS_WITH_EVIDENCE (94/100)`.
