# R5.3 Facial Artwork Candidates Report — `human_male_r53`

**Project:** ASHEN REALMS: THE ETERNAL TOWER — Milestone M3-UX-S0 (Revision R5.3 — Post-Verifier Stage 1 & Stage 2 Revision)  
**Author:** `r53-char-artisan`  
**Scope:** Strictly ONE character (`human_male_r53`) anchored to [Human-Male.webp](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/originals/VREF-UI-MAIN/Human-Male.webp)  
**Visual Comparison Sheets:**
- [R5_3_HUMAN_MALE_FACE_COMPARISON.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_FACE_COMPARISON.png) (`3210 × 1938` px)
- [R5_3_HUMAN_MALE_HEAD_CANDIDATES.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_HEAD_CANDIDATES.png) (`3020 × 2488` px)
- [R5_3_HUMAN_MALE_FULLBODY_COMPARISON.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_FULLBODY_COMPARISON.png) (`2888 × 1656` px)

---

## 1. Root-Cause & Independent Verifier Gate Corrections

1. **Zero Brow-to-Eye Startled Gap:** All three R5.3 candidates place thick dark-espresso brows (`A:#382113` / `#4A2C1A`) **immediately touching the top edge of the eyes (`0`-row blank skin gap)**, seated naturally at `y_16 = 5..6` (brows) and `y_16 = 7..8` (`4×2` eyes) to expose `2` warm sunlit forehead rows above the right brow and `1` row above the left brow under the stepped 3D bangs.
2. **Zero Floating Anime Glare Dots:** Outer columns use grounded warm-ivory sclera (`A:#F2ECE6` lower, `#DDD3CA` upper-lid tint) and inner columns use deep chestnut-espresso iris/pupil (`A:#24160E` pupil core, `A:#462C1D` lower-outer chestnut iris), preserving `Human-Male.webp`'s `2:1` focused voxel-knight gaze.
3. **Stage 1 Verifier Revision Fixes Applied (`#242`):**
   - **`cand_1` Lower-Face Balance:** Seated brows/eyes `1` sub-px lower (`y_16 = 5..8`), added an ultra-subtle `2px` warm nose bridge/tip hint (`#A66D50` at `y_16 = 10, x = 7..8`), and anchored the `4×2` warm-terracotta composed mouth/shadow bar (`#844E36`) at `y_16 = 11..12` above `3` chin/jaw contour rows (`y_16 = 13..15`), eliminating any high central snout read.
   - **`cand_2` Outer Cheek Cleanliness:** Removed all dark hair sideburn pixels from outer cheek/jaw columns (`x = 0..1, 22..23` from `y_24 = 4..23`), ensuring zero vertical dark streak bleed on front or 3/4 views.
   - **`cand_3` Rimless 3D Micro-Brows:** Replaced concentric border shading on `UV_BROW_3D` with solid directional `#4A2C1A` (top) / `#382113` (front/base) so the `0.16 MC-px` 3D micro-brows read as clean sculptural brows rather than dark-rimmed goggles, and removed the lone top crown spike.

---

## 2. Candidate Matrix (`cand_1`, `cand_2`, `cand_3`)

| Candidate ID | Pixel Grid & UV Mapping | Structural & Artistic Characteristics | Saved Artifacts |
| :--- | :--- | :--- | :--- |
| **`cand_1`**<br>*(16×16 Authentic Voxel-Knight — Verifier Confirmed Primary)* | `16 × 16` native grid mapped at exact `3 × 3` integer texels onto `UV_FACE (0,0,48,48)` on `256 × 256` atlas | **1:1 structural match to `Human-Male.webp` (`C0..C7`):** `4×2` dark-espresso brows (`y=5..6`) touching `4×2` eyes (`y=7..8`), subtle `2px` warm nose hint (`y=10`), and grounded `4×2` terracotta mouth/shadow bar (`y=11..12`) above `3` warm chin/jaw rows (`y=13..15`). | [human_male_r53.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/textures/human_male_r53.png)<br>[human_male_r53.blend](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/blender/human_male_r53.blend)<br>[human_male_r53.bbmodel](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/bbmodel/human_male_r53.bbmodel) |
| **`cand_2`**<br>*(24×24 High-Craft Fantasy RPG)* | `24 × 24` coherent grid mapped at exact `2 × 2` integer texels onto `UV_FACE (0,0,48,48)` on `256 × 256` atlas | Coherent `3`-sub-px/macro-col clusters: `6×3` dark-espresso brows (`y=7..9`) touching `6×3` eyes (`y=10..12`), clean warm cheek margins, subtle `1`-step warm nose contour (`y=15–16`), and composed `6×2` knight mouth (`y=18..19`). | [human_male_r53_cand_2.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/textures/human_male_r53_cand_2.png)<br>[human_male_r53_cand_2.blend](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/blender/human_male_r53_cand_2.blend)<br>[human_male_r53_cand_2.bbmodel](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/bbmodel/human_male_r53_cand_2.bbmodel) |
| **`cand_3`**<br>*(16×16 + 3D Micro-Voxel Relief)* | `16 × 16` native grid (`3 × 3` texels) + `0.16 MC-px` rimless 3D micro-voxel angled brows & micro-fringe tips | Crisp `16×16` voxel-knight face (`4×2` eyes at `y=7..8`, subtle nose contour at `y=10`, crisp `4×1` mouth at `y=12`) paired with `4` rimless physical micro-voxel angled eyebrow cuboids and `2` low-profile foreground micro-fringe tips. | [human_male_r53_cand_3.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/textures/human_male_r53_cand_3.png)<br>[human_male_r53_cand_3.blend](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/blender/human_male_r53_cand_3.blend)<br>[human_male_r53_cand_3.bbmodel](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/bbmodel/human_male_r53_cand_3.bbmodel) |

---

## 3. Governance & Owner Selection Status

- **Verifier-Confirmed Internal Recommendation:** **`cand_1` (`16×16 Authentic Voxel-Knight`)** is promoted onto canonical `human_male_r53.bbmodel` for Stage 2 full-body and Minecraft 1.21.4 real-client prototype verification, while `cand_1`, `cand_2`, and `cand_3` all remain saved as full-body `.png`, `.blend`, and `.bbmodel` variants.
- **Owner Authority:** Final artistic approval remains **`PENDING` (`AWAITING OWNER ART DIRECTION APPROVAL`)**.
