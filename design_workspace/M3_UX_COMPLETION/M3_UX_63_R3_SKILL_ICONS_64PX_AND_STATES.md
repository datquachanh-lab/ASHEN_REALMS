# M3_UX_63_R3_SKILL_ICONS_64PX_AND_STATES.md

> **Work Package:** M3-UX-S0 (Revision 3)  
> **Purpose:** R3 upgrade of all 31 registered skills.yml icons to canonical 64x64 painterly RGBA + 7 visual state overlays.

## Pilot Decision (`board:#133`)
Visual QA compared `64x64/` vs `32x32/` downscales across 6 pilot icons and mandated **64x64** as canonical (32x32 softened outlines and blurred teeth/bowstring/fissure details).

## Full Suite (`board:#135`, `board:#140`)
- **31/31 `skills.yml` Icons:** Exported at canonical `64x64` RGBA in `prototype_pack_r3/assets/ashen/textures/item/skill/`, with painterly shading, 75-85% focal fill, dark outlines, elemental backgrounds, and ornate class/race/ultimate frames (resolving `R3-DEF-008`). Refined `dragon_roar` jaw/neck shading per `#133`.
- **7 Visual State Overlays:** `READY`, `SELECTED`, `CASTING`, `COOLDOWN`, `INSUFFICIENT_RESOURCE`, `DISABLED`, `ULTIMATE_READY` exported as `64x64` RGBA overlays in `textures/item/skill/overlays/`.
- **Visual QA (`board:#140`):** `PASS_WITH_EVIDENCE (95/100)`, `0 Critical/High` defects.
