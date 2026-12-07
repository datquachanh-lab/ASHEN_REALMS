# M3_UX_71_R3_COMPARISON_GALLERY_GUIDE.md

> **Work Package:** M3-UX-S0 (Revision 3)  
> **Purpose:** Guide to the self-contained R3_GALLERY/index.html comparison viewer and its 10 interactive filters.

## Self-Contained Packaging
- **Entry Point:** `R3_GALLERY/index.html`
- **Asset Directory:** `R3_GALLERY/assets/` (`141` unique files copied, `208` image slots, `0` broken or absolute paths; all `src` attributes use `./assets/...`).
- **Comparison Columns:** Original Ref, R2 Render/Texture, R3 Render, R3 Texture, 1st-Person / Vanilla Biped Worn Preview, Defect List, and 6-Axis QA Status.
- **10 Required Interactive Filters:**
  1. `Game Items`
  2. `Armor`
  3. `Characters`
  4. `Character Profiles`
  5. `Skill Icons`
  6. `Tooltips`
  7. `HUD`
  8. `Blacksmith`
  9. `Failed Assets` (unremediated R2 weapons, R2 opaque worn armor, R2 32x32 skill icon)
  10. `Blocked Assets` (`VREF-HUD-BRONZE`, `VREF-BLACKSMITH-BRONZE`, Vanilla 3D worn armor `CLIENT_LIMITATION`)
