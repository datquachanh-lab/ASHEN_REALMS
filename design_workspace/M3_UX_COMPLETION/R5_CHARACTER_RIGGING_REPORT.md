# R5_CHARACTER_RIGGING_REPORT.md

**Milestone:** M3-UX-S0 (Revision R5)  
**Source Evidence:** `board:#196`, `board:#199`, `R5_PILOT3_BUILD_MANIFEST.json`, `R5_BETTERMODEL_INSTALLATION_MANIFEST.json`  
**QA Statuses:** `CHARACTER_FACE_QA: PASS (95/100)` | `REFERENCE_FIDELITY_QA: PASS (93/100)` | `GEOMETRY_QA: PASS (95/100)` | `RIGGING_QA: PASS (94/100)`

---

## 1. Pilot 3 Rigged Character Scope

Three Pilot characters were authored in Blender 5.3.0 (`asset_workspace/m3_ux/r5/blender/characters/*_r5_rigged.blend`) and exported to `.bbmodel` 4.10:
- `human_male` (Classic 4px arms, 14 mesh elements, 20 bones/locators)
- `umbrakin_female` (Slim 3px arms, 23 mesh elements, 20 bones/locators)
- `seraphim_male` (Classic 4px arms, 26 mesh elements, 20 bones/locators, 3D ivory hood, halo, and wings)

---

## 2. Rig Hierarchy & BetterModel BoneTags (15 Bones + 5 Locators = 20)

All 3 Pilot characters share a unified 20-node rig compatible with BetterModel 2.2.0 `BoneTagRegistry`:
- **Structural & Tracking Bones:** `root`, `b_hitbox`, `h_head`, `torso`, `arm_r`, `forearm_r`, `arm_l`, `forearm_l`, `leg_r`, `shin_r`, `leg_l`, `shin_l`, `cape_back` / wing bones.
- **Attachment Locators:** `p_seat`, `pri_weapon` (right-hand item), `pli_offhand` (left-hand item), `tag_name` (nameplate), `glow_fx`.
- **BoneTag Compliance:** Uses verified BetterModel 2.2.0 prefixes (`h_`, `b_`, `p_`, `pri_`, `pli_`, `tag_`, `cape_`, `glow_`), avoiding invalid guesses such as `hitbox_` or `item_r_`.

---

## 3. Priority Facial Artwork & Independent Visual QA (`#199`)

Inspected via `pilot3_face_and_rig_comparison.png` and `128x128` Closest sRGB textures against `VREF-UI-MAIN/{Human-Male,Umbrakin-Female,Seraphim-Male}.webp`:
- **`CHARACTER_FACE_QA` (95/100, PASS):** Bespoke 32x32 pixel-art faces with expressive eyes, speculars, brows, noses, mouths, cheek shading, hair fringe (`human_male`), luminous amethyst eyes & sleek silver-white bob (`umbrakin_female`), and warm-shadowed face under 3D ivory hood with glowing gold eyes (`seraphim_male`).
- **`REFERENCE_FIDELITY_QA` (93/100, PASS):** Faithful silhouettes, palettes, tunics/armor, pauldrons, crown, halo, capes, and wings (minor note: Seraphim wings are slightly more compact than the sweeping reference wings, appropriate for blocky geometry).
- **`GEOMETRY_QA` (95/100, PASS):** Clean block-first geometry, zero z-fighting, crisp Closest-filtered pixel textures.
- **`RIGGING_QA` (94/100, PASS):** Clean joint/limb pivots with zero mesh tearing or detached parts across Front/Side/Back/3-4 views.
