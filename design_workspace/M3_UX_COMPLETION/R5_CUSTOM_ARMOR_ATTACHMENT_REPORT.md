# R5_CUSTOM_ARMOR_ATTACHMENT_REPORT.md

**Milestone:** M3-UX-S0 (Revision R5)  
**Source Evidence:** `board:#200`, `board:#203`, `asset_workspace/m3_ux/r5/scripts/build_r5_armor_pilot.py`, `asset_workspace/m3_ux/r5/renders/armor/armor_t1_t7_rigged_comparison.png`  
**QA Status (`WORN_ARMOR_GEOMETRY_QA`):** `PASS (95/100)` (0 Critical, 0 High defects)

---

## 1. Custom Worn 3D Armor Pilot Scope

Built in Blender 5.3.0 (`human_vanguard_t1_r5_rigged.blend`, `human_vanguard_t7_r5_rigged.blend`) against `staging/VREF-ARM-3D/Bảng thiết kế giáp Vanguard Human.png` and exported to `.bbmodel` 4.10 (`model_format: "bedrock"`, `box_uv: false`, all 12 character animations):

| Model File | Variant | Arm Fit | Bone Groups |
| :--- | :--- | :--- | :--- |
| `human_vanguard_t1_armor.bbmodel` | Standalone T1 Armor | Classic-4px | `armor_helmet`, `armor_chest`, `armor_leggings`, `armor_boots` |
| `human_vanguard_t7_armor.bbmodel` | Standalone T7 Armor | Classic-4px | `armor_helmet`, `armor_chest`, `armor_leggings`, `armor_boots` |
| `human_male_vanguard_t1.bbmodel` | Equipped Human Male + T1 | Classic-4px | 20 character bones + `armor_*` |
| `human_male_vanguard_t7.bbmodel` | Equipped Human Male + T7 | Classic-4px | 20 character bones + `armor_*` |
| `umbrakin_female_vanguard_t1.bbmodel` | Equipped Umbrakin Female + T1 | Slim-3px | 20 character bones + `armor_*` |

---

## 2. Independent Visual QA Findings (`#203`)

- **Score:** `WORN_ARMOR_GEOMETRY_QA: 95/100 (PASS)`
- **Open Helmet Face Visibility:** 100% clear on `human_male` (T1 & T7) and `umbrakin_female` (T1); full face, eyes, brows, and hair fringe remain unobstructed.
- **Pose & Fit Integrity:** Zero clipping, tearing, or z-fighting across `rest`, `walk`, and `rpg_skill` poses; Classic-4px (`human_male`) and Slim-3px (`umbrakin_female`) arm armor fit snugly around limb pivots.
- **T1 vs T7 Contrast:** Faithful tier progression — T1 features matte steel, bronze-gold trim, and compact pauldrons/helm; T7 upgrades to bright silver-white steel, vibrant gold trim, glowing cyan crystal accents, multi-crested crown helm, flared wing-pauldrons, and full royal blue/gold cape.
