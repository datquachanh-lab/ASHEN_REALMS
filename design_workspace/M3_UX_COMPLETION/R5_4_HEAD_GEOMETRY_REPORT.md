# ASHEN REALMS — R5.4 Head Geometry Report (Phase 2 & Phase 6)

- **Scope:** `human_male_r54` only (13 other characters untouched).
- **Source:** `asset_workspace/m3_ux/r5_4/blender/human_male_r54_head_clay.blend` & `human_male_r54.blend`.
- **Head Base Elements (`4` cuboids):**
  1. `head_skull`: `8×8×8` MC-px (`x ∈ [-4,+4], y ∈ [-4,+4], z ∈ [24,32]`) — flat Minecraft-compatible facial plane, zero realistic rounded mesh.
  2. `ear_r` & `ear_l`: `0.60 × 1.80 × 2.40 MC-px` (`x = ±4.0..±4.60, y = -0.75..1.05, z = 25.55..27.95`) integrated into inverted-U side hair pockets.
  3. `neck_base`: `3.90 × 3.30 × 1.80 MC-px` (`z = 22.4..24.2`) seated cleanly into the preserved R5.3 royal-blue open V-collar.
- **Phase 6 Clay QA Verdict:** `HEAD_PROPORTION_FIDELITY: PASS`, `GEOMETRY_COHERENCE: PASS`, `MINECRAFT_EXPORT_FEASIBILITY: PASS` (verified across all 6 clay views in `R5_4_CLAY_GEOMETRY_COMPARISON.png`).
