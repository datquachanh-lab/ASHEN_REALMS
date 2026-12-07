# R5.3 Sculpted 3D Hairstyle & Ear Reconstruction Report — `human_male_r53`

**Project:** ASHEN REALMS: THE ETERNAL TOWER — Milestone M3-UX-S0 (Revision R5.3 — Post-Verifier Stage 1 & Stage 2 Revision)  
**Author:** `r53-char-artisan`  
**Primary Reference:** [Human-Male.webp](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/originals/VREF-UI-MAIN/Human-Male.webp) & [04_hairstyle_voxel_clusters.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/reference_board/04_hairstyle_voxel_clusters.png)  
**Visual Comparison Sheets:**
- [R5_3_HUMAN_MALE_HAIR_COMPARISON.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_HAIR_COMPARISON.png) (`2732 × 2354` px)
- [R5_3_HUMAN_MALE_FULLBODY_COMPARISON.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_FULLBODY_COMPARISON.png) (`2888 × 1656` px)

---

## 1. Elimination of R4–R5.2 & Stage 1 Draft Hair/Ear Defects

| Defect Category | R5.3 Final Architectural Solution |
| :--- | :--- |
| **Bare bald flesh head sides (`045841.png`) & Back corner skin slivers (`#242`)** | Full 3D temple sideburns, over-ear hair arches, post-auricular masses (`y = +0.10 .. +4.38`), full-width occipital/nape tiers (`x = -4.34 .. +4.34`), and edge-to-edge espresso `UV_HEAD_BACK` ensure **0.0% bald skin or rear skin slivers** across Front, 3/4, Side, and Back views. |
| **Concentric "Pillow/Cobblestone" Hair Outlines & High Crown Pyramid (`#242`)** | Lowered peak crown silhouette to a sleek, cohesive **`max z = 33.15`**, merged top locks into **4 continuous front-to-back shingled swept ridges**, and replaced 4-sided dark cuboid outlines with **edge-to-edge planar directional lock shading** (`#6E4326`/`#58341D` lit ridge tops, `#442715` mid-planes, `#311B0E`/`#211108` recessed undersides). |
| **Left Temple Drop Over-Hanging Left Eye (`#242`)** | Tucked `fringe_temple_drop_l` (`z = 29.55 .. 31.60`, `y = -4.24 .. -2.68`, `x = -4.32 .. -3.48`) so bangs step cleanly across the forehead (`2` skin rows visible over R-brow `C1..C3`, stepping to `1` skin row over L-brow `C5..C6`, meeting the `C7` temple hairline without hanging over the eye row). |
| **Oversized Side Ear & Heavy Sideburn (`#242`)** | Compacted 3D sculpted ears (`ear_l`, `ear_r`) to `1.55 × 2.15 × 0.26 MC-px` (`z = 26.85 .. 29.00`) and slimmed `sideburn_l/r` to `1.18 MC-px` (`y = -2.68 .. -1.48`, `z = 27.65 .. 31.38`) inside a clean inverted-U hair pocket. |
| **East/West UV & Blender-to-MC X-Chirality Flip** | Fixed per-face UV loop mapping in [build_r53_character.py](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/scripts/build_r53_character.py) so asymmetric bangs, sideburns, and ears align identically in Blender and Minecraft 1.21.4 via `export_r5_bbmodel.py`. |

---

## 2. Final Bone & Voxel-Cluster Hierarchy (`24` Hair Clusters on `cand_1`/`cand_2`; `26` on `cand_3`)

1. **`hair_crown` (10 Continuous Shingled Clusters, `z = 31.30 .. 33.15`):**
   - `crown_bed_inner` (`z = 31.30 .. 32.22`)
   - **Ridge 1 (`+X` right outer):** `crown_ridge1_main` (`z = 31.55 .. 32.58`) + `crown_ridge1_front` (`z = 31.35 .. 32.38`)
   - **Ridge 2 (right-of-part):** `crown_ridge2_main` (`z = 31.80 .. 32.88`) + `crown_ridge2_front` (`z = 31.50 .. 32.62`)
   - **Ridge 3 (central-left hero crest):** `crown_ridge3_main` (`z = 31.95 .. 33.15`) + `crown_ridge3_front` (`z = 31.65 .. 32.85`)
   - **Ridge 4 (`-X` left 3/4 stair):** `crown_ridge4_upper` (`z = 31.75 .. 32.86`) + `crown_ridge4_outer` (`z = 31.38 .. 32.46`)
   - `crown_rear_terrace` (`y = +3.40 .. +4.42`, `z = 31.30 .. 32.55`)
2. **`hair_fringe` (6 Asymmetric Forehead Clusters; +2 Micro-Fringe Tips on `cand_3`):**
   - `fringe_high_r` (`z = 31.05 .. 32.15`), `fringe_corner_r` (`z = 30.25 .. 31.65`), `fringe_sweep_mid` (`z = 30.75 .. 32.12`), `fringe_sweep_l1` (`z = 30.38 .. 32.02`), `fringe_sweep_l2` (`z = 29.98 .. 31.82`), and tucked `fringe_temple_drop_l` (`z = 29.55 .. 31.60`).
3. **`hair_lower` & Sculpted 3D Ears (8 Hair Clusters + 2 Compact `head` Ears):**
   - `sideburn_l/r`, `ear_arch_l/r`, `behind_ear_l/r`, `back_hair_upper`, and `back_hair_nape`, framing `ear_l` and `ear_r` (`1.55 × 2.15 × 0.26 MC-px`).
